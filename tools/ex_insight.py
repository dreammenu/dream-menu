"""Exhibit insight engine (7 Dec 2026).

For every Insight Series and State of the Menu exhibit (tools/cs_kit.Ex), read the exhibit's own data table and
title and return:
  reads: two to four plain-English readings computed from the numbers (who leads and by how much, how concentrated
         the answers are, the spread, the biggest move between two periods);
  recs:  recommendations tagged by audience (Operators, Sales teams, Category buyers, Marketing), drawn from the shape
         of the data, from the dish or drink the exhibit is about (matched to a Dunns range and the rep sheet), and
         from the hospitality playbooks lesson it reads through (tools/pb_lens.py).
The block sits inside the figure, so the open copies (tools/build_gate.py) gate it with the chart: partner-only.
Rules only; no numbers are invented. Values are quoted as the table prints them.
"""
import re

try:
    import pb_lens
except ImportError:  # pragma: no cover
    pb_lens = None


def _e(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


NUM = re.compile(r'[−-]?\d[\d,]*\.?\d*')


def parse(cell):
    """'23.3%' -> (23.3, '%'); '£41.20' -> (41.2, '£'); '−18.3' -> (-18.3, ''); else None."""
    t = str(cell).strip()
    m = NUM.search(t)
    if not m or (m.start() > 2 and not t.startswith('£')):
        return None
    try:
        v = float(m.group(0).replace(',', '').replace('−', '-'))
    except ValueError:
        return None
    unit = '%' if '%' in t else '£' if '£' in t else 'pts' if 'pt' in t else ''
    return v, unit


PERIOD = re.compile(r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|20\d\d|before|after|early|recent|then|now|q[1-4])', re.I)
SKIP_H = re.compile(r'^(p\b|p against|clear|rank|#|n$)', re.I)

# dish and drink topics -> the Dunns range (as the rep sheet names it), the account-playbook play, the lesson
TOPICS = [
    (r'dessert|pudding|tiramisu|cheesecake|toffee|ice cream|gelato|sweet', 'Bakery, desserts and puddings', 'dessert', 'last'),
    (r'drink|cocktail|wine|beer|cider|spirit|whisky|gin|lager|alcohol-free|soft drink|irn|fizz|bar\b', 'Beer, wine and spirits', 'bar', 'dots'),
    (r'seafood|scallop|oyster|fish|langoustine|prawn|crab|mussel|shellfish|cullen', 'Fish and seafood', 'seafood', 'remembered'),
    (r'steak|grill|burger|beef|meat|chicken|lamb|pork', 'Meat and poultry', 'grill', 'value'),
    (r'\bside|chips|fries|potato|greens|vegetable|salad|mac and cheese', 'Potatoes, vegetables and salad', 'sides', 'people'),
    (r'pasta|italian|pizza|curry|indian|asian|ramen|noodle|world|thai|japanese|sushi|mediterranean|mexican', 'World foods, pasta and rice', 'world', 'essential'),
]
THEMES = [
    (r'price|cost|£|supplier|energy|labour|staff|rates|margin|pressure', 'discipline',
     ('Operators', 'Protect the dishes guests remember first when costs bite; cut what they do not notice.')),
    (r'trade|chef|critic|industry|guests and', 'people',
     ('Marketing', 'Test menus on guests, not on the trade: the two dream of different dishes.')),
    (r'neighbourhood|district|street|postcode', None,
     ('Sales teams', 'Plan the route from the rep sheet map: start where the named venues cluster.')),
    (r'trend|rise|rising|fall|falling|forecast|2030|fatigue|watch|move', None,
     ('Category buyers', 'Add this to the quarterly watch list and recheck it when the next quarter lands.')),
    (r'owner|owns|recommend|favourite|signature', 'recommend',
     ('Operators', 'Pick one dish to be known for and make it the one guests would send a friend for.')),
]


ITEM_H = re.compile(r'dish|drink|dessert|side|main|starter|group|type|category|item|cuisine|product|spirit|wine|beer|cocktail|sauce', re.I)
TIME_H = re.compile(r'^(quarter|period|year|month|wave|date)', re.I)
NEG = re.compile(r'gone|fatigue|hype|tired|overdone|less of|stop|ban|worst|hate|divisive', re.I)
COUNT_H = re.compile(r'answers|mentions|venues|operators|count|^guests$|^n$|respondents', re.I)


def _col(rows, j):
    """Parsed values of column j if it is a clean numeric column (one unit, no years, no prose)."""
    vals = []
    for r in rows:
        if j >= len(r):
            vals.append(None); continue
        t = str(r[j]).strip()
        p = parse(t)
        if p and (len(NUM.findall(t)) > 1 or len(t) > 14 or (p[1] == '' and 1900 <= p[0] <= 2100 and float(p[0]).is_integer())):
            p = None
        vals.append(p)
    ok = [v for v in vals if v]
    if len(ok) < max(2, 0.7 * len(rows)) or len({v[1] for v in ok}) > 1:
        return None
    return vals


def _metric(head, rows):
    if not head or not rows or len(head) < 2:
        return None
    cols = {}
    for j in range(1, len(head)):
        if SKIP_H.search(str(head[j]).strip()) or re.search(r'change', str(head[j]), re.I):
            continue
        v = _col(rows, j)
        if v:
            cols[j] = v
    hl = [str(h).lower() for h in head]
    dem = next((j for j in cols if re.search(r'^(demand|share of answers|share)$', hl[j])), None)
    sup = next((j for j in cols if re.search(r'on menus|menu share|listed', hl[j])), None)
    if dem is not None and sup is not None:
        return ('gap', dem, sup, cols)
    dj = next((j for j in range(1, len(head)) if re.search(r'change', hl[j])), None)
    if dj is not None and not [j for j in cols if PERIOD.search(str(head[j]))]:
        v = _col(rows, dj)
        if v:
            return ('delta', dj, None, {dj: v})
    if not cols:
        return None
    periods = [j for j in cols if PERIOD.search(str(head[j]))]
    if len(periods) >= 2:
        return ('change', periods[0], periods[-1], cols)
    pref = [j for j in cols if re.search(r'share|%|per cent|rate|index|per venue', str(head[j]), re.I)]
    def pairable(a, b):
        va, vb = [v for v in cols[a] if v], [v for v in cols[b] if v]
        if va[0][1] != vb[0][1]:
            return False
        ma, mb = max(abs(v[0]) for v in va) or 1, max(abs(v[0]) for v in vb) or 1
        if max(ma, mb) / min(ma, mb) > 5:
            return False
        ta, tb = set(str(head[a]).lower().split()), set(str(head[b]).lower().split())
        return va[0][1] == '%' or bool(ta & tb) or bool(PERIOD.search(str(head[a])) or PERIOD.search(str(head[b])))
    pair = [j for j in cols if not COUNT_H.search(str(head[j]))]
    if len(pair) == 2 and not pref[1:2] and pairable(*pair):
        return ('pair', pair[0], pair[1], cols)
    if len(pref) >= 2 and pairable(pref[0], pref[1]):
        return ('pair', pref[0], pref[1], cols)
    return ('level', (pref or list(cols))[0], None, cols)


def analyse(title, sub, head, rows):
    reads, recs = [], []
    rows = [r for r in (rows or []) if r]
    text = f'{title} {sub}'
    neg = bool(NEG.search(text))
    m = _metric(head, rows) if head else None
    labels = [str(r[0]) for r in rows] if rows else []
    items = (bool(head) and bool(ITEM_H.search(str(head[0]))) and len(set(labels)) == len(labels)
             and not any(re.search(r'^(industry|creators|enthusiasts|trade|other guests|guests)$', l, re.I) for l in labels))
    demand = bool(m) and m[0] == 'level' and bool(re.search(r'^(share|mentions|answers|share of (answers|starters|mains|sides|desserts|drinks|dream \w+))$', str(head[m[1]]).strip(), re.I))
    topic = next((t for t in TOPICS if re.search(t[0], text.lower())), None)
    timeish = bool(head) and (bool(TIME_H.search(str(head[0]))) or (labels and all(PERIOD.search(l) for l in labels)))
    if m and m[0] == 'level' and len(set(labels)) == len(labels):
        j, vals = m[1], m[3][m[1]]
        pts = [(labels[i], vals[i], str(rows[i][j])) for i in range(len(rows)) if vals[i] and not re.match(r'(total|all\b|overall|average|uk average)', labels[i], re.I)]
        if timeish and len(pts) >= 2:
            (la, (va, u), ca), (lb, (vb, _), cb) = pts[0], pts[-1]
            d = vb - va
            unit = ' pts' if u == '%' else ''
            dd = f'{abs(d):.0f}' if float(d).is_integer() and u == '' else f'{abs(d):.1f}'
            reads.append(f'From {_e(la)} to {_e(lb)}: {_e(ca)} to {_e(cb)} ({"+" if d >= 0 else "−"}{dd}{unit}'
                         + (f', {vb / va:.1f}×' if va > 0 and vb / va >= 1.5 else '') + ').')
            peak = max(pts, key=lambda p: p[1][0])
            if len(pts) >= 4 and peak not in (pts[0], pts[-1]):
                reads.append(f'It peaked at {_e(peak[2])} in {_e(peak[0])}.')
            if d > 0 and not neg and topic:
                recs.append(('Sales teams', 'The line is rising: bring it into conversations now, while it is still a talking point.'))
            elif d < 0 and topic:
                recs.append(('Category buyers', 'The line is falling: hold range depth, do not add to it, and recheck next quarter.'))
        elif len(pts) >= 2 and not all(re.fullmatch(r'\d+', p[0]) for p in pts):
            srt = sorted(pts, key=lambda p: -p[1][0])
            (l1, (v1, u), c1), (l2, (v2, _), c2) = srt[0], srt[1]
            ratio = v1 / v2 if v2 > 0 else 0
            mixed = len({p[0].rsplit(', ', 1)[-1] for p in pts if ', ' in p[0]}) > 1   # rows from different courses or bases
            if mixed:
                pass
            elif v1 > 0 and ratio >= 1.15:
                reads.append(f'<b>{_e(l1)}</b> leads with {_e(c1)}, {ratio:.1f}× {_e(l2)} ({_e(c2)}), the next.')
            elif v1 > 0:
                reads.append(f'<b>{_e(l1)}</b> and <b>{_e(l2)}</b> are close: {_e(c1)} against {_e(c2)}.')
            tot = sum(p[1][0] for p in pts)
            share_like = u == '%' and 95 <= tot <= 105
            if len(pts) >= 5 and share_like:
                t3 = sum(p[1][0] for p in srt[:3])
                reads.append(f'The top three take {100 * t3 / tot:.1f}% of the total; the other {len(pts) - 3} share {100 - 100 * t3 / tot:.1f}%.')
            if len(pts) >= 4 and not mixed:
                ln, (vn, _), cn = srt[-1]
                reads.append(f'Range: from {_e(c1)} ({_e(l1)}) down to {_e(cn)} ({_e(ln)}).')
            if mixed:
                pass
            elif items and demand and neg:
                recs.append(('Operators', f'Handle {_e(l1)} with care: it tops a list guests are tiring of. Keep it as a choice, not the headline.'))
            elif items and demand and v1 > 0 and ratio >= 1.5:
                recs.append(('Category buyers', f'Build depth around {_e(l1)}: it is {ratio:.1f}× the next choice, so range and stock there pay first.'))
                recs.append(('Operators', f'Get {_e(l1)} right every time before adding variety; it is what most guests come for.'))
            elif items and demand and v1 > 0 and ratio < 1.15:
                recs.append(('Operators', f'Offer {_e(l1)} and {_e(l2)} side by side and let sales choose: guests split almost evenly.'))
            if items and demand and share_like and len(pts) >= 8 and sum(p[1][0] for p in srt[:3]) < 50:
                recs.append(('Operators', 'Curate the list: answers are spread thin, so trim the tail and name one signature.'))
    elif m and m[0] in ('change', 'pair'):
        a, b, cols = m[1], m[2], m[3]
        mv = [(labels[i], cols[b][i][0] - cols[a][i][0], rows[i][a], rows[i][b]) for i in range(len(rows)) if cols[a][i] and cols[b][i]]
        unit = cols[a][next(i for i in range(len(rows)) if cols[a][i])][1]
        pu = ' pts' if unit == '%' else ''
        ha, hb = _e(head[a]), _e(head[b])
        if len(mv) >= 2 and m[0] == 'change':
            up, dn = max(mv, key=lambda x: x[1]), min(mv, key=lambda x: x[1])
            # 8 Dec 2026: where the table carries a p-value or "clear" column, only a clear move earns a recommendation
            pj = next((j for j, hd in enumerate(head) if re.match(r'\s*(p$|p against|clear)', str(hd), re.I)), None)
            def _clear(lab):
                if pj is None:
                    return None
                r = next((r for r in rows if str(r[0]) == lab), None)
                t = str(r[pj]).strip() if r is not None and pj < len(r) else ''
                if re.match(r'(yes|clear|true|✓)', t, re.I):
                    return True
                v = parse(t)
                if v and isinstance(v, tuple) and str(head[pj]).strip().lower().startswith('p'):
                    return v[0] < 0.05
                return False if t else None
            if pj is not None:
                cu = [x for x in sorted(mv, key=lambda x: -x[1]) if x[1] > 0 and _clear(x[0])]
                cd = [x for x in sorted(mv, key=lambda x: x[1]) if x[1] < 0 and _clear(x[0])]
                if cu:
                    reads.append(f'Biggest clear gain: <b>{_e(cu[0][0])}</b>, {_e(cu[0][2])} to {_e(cu[0][3])} (+{cu[0][1]:.1f}{pu}).')
                    if not neg:
                        recs.append(('Sales teams', f'Open with {_e(cu[0][0])}: the biggest clear gain, {cu[0][1]:.1f}{pu} from {ha} to {hb}.'))
                elif up[1] > 0:
                    reads.append(f'Nothing here rose clearly. The biggest rise, <b>{_e(up[0])}</b> (+{up[1]:.1f}{pu}), is within the noise.')
                if cd:
                    reads.append(f'Biggest clear fall: <b>{_e(cd[0][0])}</b>, {_e(cd[0][2])} to {_e(cd[0][3])} (−{abs(cd[0][1]):.1f}{pu}).')
                    recs.append(('Category buyers', f'Review stock depth and promotions on {_e(cd[0][0])}: it lost {abs(cd[0][1]):.1f}{pu}.'))
                elif dn[1] < 0:
                    reads.append(f'Nothing here fell clearly. The biggest drop, <b>{_e(dn[0])}</b> (−{abs(dn[1]):.1f}{pu}), is within the noise.')
            else:
              if up[1] > 0:
                reads.append(f'Biggest gain: <b>{_e(up[0])}</b>, {_e(up[2])} to {_e(up[3])} (+{up[1]:.1f}{pu}).')
                if not neg:
                    recs.append(('Sales teams', f'Open with {_e(up[0])}: it gained {up[1]:.1f}{pu} from {ha} to {hb}.'))
              if dn[1] < 0:
                reads.append(f'Biggest fall: <b>{_e(dn[0])}</b>, {_e(dn[2])} to {_e(dn[3])} (−{abs(dn[1]):.1f}{pu}).')
                recs.append(('Category buyers', f'Review stock depth and promotions on {_e(dn[0])}: it lost {abs(dn[1]):.1f}{pu}.'))
            steady = [x for x in mv if abs(x[1]) < 0.5]
            if steady and len(mv) >= 4:
                reads.append(f'{len(steady)} of {len(mv)} barely moved (under half a point).')
        elif len(mv) >= 2:
            hi, lo = max(mv, key=lambda x: x[1]), min(mv, key=lambda x: x[1])
            if lo[1] < 0:
                reads.append(f'<b>{_e(lo[0])}</b> leans most to {ha}: {_e(lo[2])} against {_e(lo[3])}.')
            if hi[1] > 0:
                reads.append(f'<b>{_e(hi[0])}</b> leans most to {hb}: {_e(hi[3])} against {_e(hi[2])}.')
            same = [x for x in mv if abs(x[1]) <= 0.1 * max(abs(cols[a][i][0]) for i in range(len(rows)) if cols[a][i])]
            if len(mv) >= 4 and same:
                reads.append(f'{len(same)} of {len(mv)} read about the same in both columns.')
    if m and m[0] == 'gap':
        a, b, cols = m[1], m[2], m[3]
        g = [(labels[i], cols[a][i][0], cols[b][i][0], rows[i][a], rows[i][b]) for i in range(len(rows)) if cols[a][i] and cols[b][i] and cols[b][i][0] > 0]
        if len(g) >= 3:
            # 8 Dec 2026: a share of answers and a share of menus are different scales, so dividing one by the other
            # crowns rare dishes. Compare ranks instead: high on demand, low on menus is the gap; the reverse is over-supply.
            def _rk(k):
                o = sorted(range(len(g)), key=lambda i: g[i][k]); r = [0.0] * len(g)
                for pos, i in enumerate(o): r[i] = pos / (len(g) - 1)
                return r
            rd, rs = _rk(1), _rk(2)
            top = [i for i in range(len(g)) if rd[i] >= 0.5] or list(range(len(g)))
            bot = [i for i in range(len(g)) if rd[i] < 0.5] or list(range(len(g)))
            ui, oi = max(top, key=lambda i: rd[i] - rs[i]), max(bot, key=lambda i: rs[i] - rd[i])
            under, over = g[ui], g[oi]
            reads.append(f'Biggest gap for its demand: <b>{_e(under[0])}</b>, {_e(under[3])} of answers, among the most named here, but on only {_e(under[4])} of menus.')
            reads.append(f'Most over-listed: <b>{_e(over[0])}</b>, on {_e(over[4])} of menus though only {_e(over[3])} of answers name it.')
            recs.append(('Sales teams', f'Pitch {_e(under[0])} to the venues that do not list it: it ranks high on demand and low on menus.'))
            recs.append(('Operators', f'If {_e(over[0])} is on your menu, check it earns its place; menus list it more than guests ask for it.'))
    elif m and m[0] == 'delta':
        j, vals = m[1], m[3][m[1]]
        mv = [(labels[i], vals[i][0]) for i in range(len(rows)) if vals[i]]
        if len(mv) >= 2:
            up, dn = max(mv, key=lambda x: x[1]), min(mv, key=lambda x: x[1])
            if up[1] > 0:
                reads.append(f'Biggest gain: <b>{_e(up[0])}</b> (+{up[1]:.1f} pts).')
                recs.append(('Sales teams', f'Open with {_e(up[0])}: the clearest gain on this list.'))
            if dn[1] < 0:
                reads.append(f'Biggest fall: <b>{_e(dn[0])}</b> (−{abs(dn[1]):.1f} pts).')
                recs.append(('Category buyers', f'Review range depth on {_e(dn[0])}: the clearest fall on this list.'))
            reads.append(f'{sum(1 for x in mv if x[1] > 0)} items up, {sum(1 for x in mv if x[1] < 0)} down.')
    # topic: a Dunns range, the rep sheet and the account playbook
    text = text.lower()
    if text.startswith('where to start'):
        return [], [('Everyone', 'Start with the points top left: high impact for little effort. Plan the top-right ones as next quarter&rsquo;s bigger bets.')], ''
    lessons = []
    costly = re.search(THEMES[0][0], text)
    for rx, rng, play, lesson in ([] if costly else TOPICS):
        if re.search(rx, text):
            recs.append(('Sales teams', f'Take it to accounts on the <a href="/partner/accounts?range={_e(rng)}">{_e(rng)}</a> range; '
                                        f'the <a href="/partner/playbook#play-{play}">account playbook</a> has the talk track.'))
            lessons.append(lesson)
            break
    for rx, lesson, rec in THEMES:
        if re.search(rx, text):
            if rec not in recs and len(recs) < 5:
                recs.append(rec)
            if lesson:
                lessons.append(lesson)
            break
    lens = ''
    if pb_lens and lessons:
        L = pb_lens.lesson(lessons[0])
        if L:
            lens = (f'<p class="ex-lens"><b>Playbook lens</b> <a href="{L["href"]}">{L["name"]}</a> ({L["who"]}). {L["line"]}'
                    + (f' <span class="ex-tip"><i>Try this:</i> {L["tip"]}</span>' if L.get('tip') else '') + '</p>')
    return reads[:4], recs[:5], lens


def block(title, sub, data, extra=None, seen=None):
    """seen: a set shared across one report, so a recommendation or playbook lens appears once, under its first exhibit (8 Dec 2026)."""
    head, rows = data if data else ([], [])
    reads, recs, lens = analyse(title, sub, head, rows)
    if extra:
        recs = list(extra) + recs[:max(0, 5 - len(extra))]
    if seen is not None:
        recs = [r for r in recs if (r[0], re.sub('<[^>]+>', '', r[1])) not in seen]
        seen.update((r[0], re.sub('<[^>]+>', '', r[1])) for r in recs)
        if lens:
            k = re.sub('<[^>]+>', '', lens)[:80]
            lens = '' if k in seen else lens
            seen.add(k)
    if not (reads or recs):
        return ''
    out = '<div class="ex-act">'
    if reads:
        out += '<div class="ex-reads"><b>Key reads</b><ul>' + ''.join(f'<li>{r}</li>' for r in reads) + '</ul></div>'
    if recs:
        out += ('<div class="ex-recs"><b>Recommendations</b><ul>'
                + ''.join(f'<li data-aud="{_e(a)}"><span class="aud">{_e(a)}</span><span class="ex-rt">{t}</span>'
                          f'<button type="button" class="ex-save" aria-pressed="false" title="Add to my action list">Save</button></li>' for a, t in recs)
                + '</ul></div>')
    return out + lens + '</div>'
