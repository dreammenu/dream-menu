#!/usr/bin/env python3
"""What is on the menu? (/analysis/menus), 8 Dec 2026.

Gordon: make the analysis the core of the website. This page is the supply side of Dream Menu: every menu read from a
named venue's own site (tools/data/menu-audit.json), set against what guests name (menu-audit-public.js, pick-data.js).
Public: menus are public and so are demand shares. Run after build_menu_audit.py.
"""
import collections, datetime as dt, html, json, os, re, statistics as st, sys
sys.path.insert(0, os.path.dirname(__file__))
from cs_kit import Ex, hbar, sowhat, esc, table, heat

def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]

AU = load('menu-audit-public.js', 'DM_AUDIT')
MA = json.load(open('tools/data/menu-audit.json', encoding='utf-8'))
P = load('partner-data.js', 'DM_PARTNER')
_t = open('dm-data.js', encoding='utf-8').read()
_NA = {v['i']: v.get('na') for v in json.JSONDecoder().raw_decode(_t[_t.index('{'):])[0]['venues']}
ALLV = [v for v in MA['venues'] if v.get('dishes')]
V = [v for v in ALLV if _NA.get(v['id']) == 'Scotland']                 # the main read: Scottish menus (8 Dec 2026)
VL = [v for v in ALLV if v['city'] == 'London']
N = len(V)
COURSES = [('s', 'Starter', 'starters'), ('m', 'Main', 'mains'), ('d', 'Side', 'sides'), ('p', 'Dessert', 'desserts')]
CN = {c: n for c, n in AU['cn'].items()}
fmt = lambda n: f'{n:,}'
ex = Ex()
SRC = f'Dream Menu menu audit: {N} menus read from named venues’ own websites, set against {fmt(P["n_all"])} Dream Menu interviews'
TODAY = dt.date.today().strftime('%-d %B %Y')
LAST = dt.date.fromisoformat(max(v['date'] for v in V)).strftime('%-d %B %Y')
rows = AU['rows']
by = lambda course, read: sorted([r for r in rows if r['course'] == course and r['read'] == read], key=lambda r: -r['demand'])
cities = collections.Counter(v['city'] for v in V)
n_dish = sum(len(v['dishes']) for v in V)
n_map = sum(1 for v in V for d in v['dishes'] if d.get('dish'))


def vlink(v):
    slug = re.sub(r'-x$', '', v['id'])
    return f'<a href="/venue/{slug}">{esc(v["name"])}</a>' if os.path.exists(f'venue/{slug}.html') else esc(v['name'])


# ---------------------------------------------------------------- demand against supply, one chart per course
def scatter(course, phone=False):
    R = [r for r in rows if r['course'] == course and r['read'] != 'Not comparable']
    W, H, L, B, T, RM = (360, 380, 54, 42, 14, 12) if phone else (640, 330, 46, 40, 14, 18)
    xm = max(60, max(r['menus'] for r in R) * 1.05)
    ym = max(r['demand'] for r in R) * 1.12
    X = lambda v: L + (W - L - RM) * v / xm
    Y = lambda v: H - B - (H - B - T) * v / ym
    med = st.median(r['demand'] for r in R)
    col = {'Opportunity': 'var(--c2)', 'Expected': 'var(--c1)', 'Crowded': 'var(--c3)', 'Specialist': 'var(--cm)'}
    g = [f'<line x1="{X(25):.1f}" x2="{X(25):.1f}" y1="{T}" y2="{H - B}" stroke="var(--rule)" stroke-dasharray="4 4"/>',
         f'<line x1="{L}" x2="{W - RM}" y1="{Y(med):.1f}" y2="{Y(med):.1f}" stroke="var(--rule)" stroke-dasharray="4 4"/>',
         f'<line x1="{L}" x2="{W - RM}" y1="{H - B}" y2="{H - B}" stroke="var(--rule-strong,#999)"/>']
    for t in range(0, int(xm) + 1, 20):
        g.append(f'<text x="{X(t):.1f}" y="{H - B + 16}" text-anchor="middle" class="sv-ax">{t}%</text>')
    yt = 2 if ym < 15 else 5
    for t in range(0, int(ym) + 1, yt):
        g.append(f'<text x="{L - 8}" y="{Y(t) + 4:.1f}" text-anchor="end" class="sv-ax">{t}%</text>')
    g.append(f'<text x="{(L + W) / 2:.0f}" y="{H - 6}" text-anchor="middle" class="sv-lab">Share of menus that list it</text>')
    g.append(f'<text transform="translate(12 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle" class="sv-lab">Share of guests who name it</text>')
    g.append(f'<text x="{X(25) + 5:.1f}" y="{T + 10}" class="sv-ax">on a quarter of menus</text>')
    lab = [r['l'] for r in sorted([r for r in R if r['read'] != 'Specialist'], key=lambda r: -r['demand'])]
    placed = []
    for r in sorted(R, key=lambda r: r['read'] == 'Specialist', reverse=True):
        x, y = X(r['menus']), Y(r['demand'])
        tip = f'<b>{esc(r["l"])}</b><br>Named by {r["demand"]:.1f}% of guests<br>On {r["menus"]:.1f}% of menus<br>{r["read"]}'
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if r["read"] != "Specialist" else 4}" fill="{col[r["read"]]}" fill-opacity="{0.9 if r["read"] != "Specialist" else 0.55}" tabindex="0" data-tip="{esc(tip)}"/>')
        ok = False
        for anchor in (('end', 'start') if x > W * 0.6 else ('start', 'end')):
            wl = 7 * len(r['l'])
            x0 = x - 9 - wl if anchor == 'end' else x + 9
            if x0 < L or x0 + wl > W + 4:
                continue
            hit = any(abs(y - py) < 15 and x0 < px1 and px0 < x0 + wl for px0, px1, py in placed)
            hit = hit or any(o is not r and o['read'] != 'Specialist' and abs(Y(o['demand']) - y) < 10 and x0 - 6 < X(o['menus']) < x0 + wl + 6 for o in R)
            if not hit:
                ok = True
                break
        if r['l'] in lab and ok:
            placed.append((x0, x0 + wl, y))
            g.append(f'<text x="{x + (-9 if anchor == "end" else 9):.1f}" y="{y + 4:.1f}" text-anchor="{anchor}" class="sv-pt">{esc(r["l"])}</text>')
    return (f'<svg class="svgc mn-sc {"sv-phone" if phone else "sv-wide"}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(course)}s: share of guests who name each dish against share of menus that list it">'
            + ''.join(g) + '</svg>')

LEG = [('Opportunity: many guests want it, few menus list it', '', 'background:var(--c2)'), ('Expected: many want it, most menus have it', '', 'background:var(--c1)'),
       ('Crowded: on many menus, fewer guests want it', '', 'background:var(--c3)'), ('Specialist: few want it, few list it', '', 'background:var(--cm)')]
course_ex = []
for k, C, pl in COURSES:
    gaps, stakes, over = by(C, 'Opportunity'), by(C, 'Expected'), by(C, 'Crowded')
    sub = (f'{CN.get(C, 0)} menus list {pl}. ' + (f'Opportunities: {", ".join(r["l"].lower() for r in gaps[:4])}. ' if gaps else 'No clear opportunities. ')
           + (f'Expected: {", ".join(r["l"].lower() for r in stakes[:4])}.' if stakes else ''))
    data = (['Dish', 'Share of guests %', 'Share of menus %', 'Grade'],
            [[r['l'], f'{r["demand"]:.1f}', f'{r["menus"]:.1f}', r['read']] for r in sorted([r for r in rows if r['course'] == C], key=lambda r: -r['demand'])])
    course_ex.append(ex(f'{C}s: what guests want against what menus list', sub, scatter(C) + scatter(C, True), SRC, data=data, legend=LEG, act=False))

# ---------------------------------------------------------------- the gap list
gap_rows = sorted([r for r in rows if r['read'] == 'Opportunity'], key=lambda r: -r['demand'])
gap_tbl = table(['Course', 'Dish', 'Guests who name it', 'Menus that list it', 'Guests per listing'],
                [[r['course'], f'<b>{esc(r["l"])}</b>', f'{r["demand"]:.1f}%', f'{r["menus"]:.1f}%', f'{r["demand"] / max(r["menus"], 0.5):.2f}'] for r in gap_rows], num_cols=(2, 3, 4))

# ---------------------------------------------------------------- food groups: share of menus against share of guests
G = [g for g in AU['groups'] if g['menus'] is not None]
grp_ex = []
for k, C, pl in COURSES:
    gs = sorted([g for g in G if g['course'] == C], key=lambda g: -g['demand'])[:8]
    if len(gs) < 3:
        continue
    rws = [(g['l'], g['demand'], f'on {g["menus"]:.0f}% of menus') for g in gs]
    grp_ex.append(ex(f'{C}s by food group: share of guests', f'Each bar is the share of guests whose dream {C.lower()} falls in the group; the note is the share of menus with at least one dish in it.',
                     hbar(rws, on={g['l'] for g in gs if g['menus'] < 2 * g['demand']}, unit='%', dec=1), SRC,
                     data=(['Food group', 'Share of guests %', 'Share of menus %'], [[g['l'], f'{g["demand"]:.1f}', f'{g["menus"]:.1f}'] for g in gs]), act=False))

# ---------------------------------------------------------------- prices
price = collections.defaultdict(list)
for v in V:
    for d in v['dishes']:
        if d.get('dish') and d.get('price') and 1 < d['price'] < 150:
            price[(d['course'], d['dish'])].append(d['price'])
pr_ex = []
for k, C, pl in [('m', 'Main', 'mains'), ('s', 'Starter', 'starters'), ('p', 'Dessert', 'desserts')]:
    pr = sorted([(l, st.median(p), f'{len(p)} priced lines') for (c, l), p in price.items() if c == k and len(p) >= 4], key=lambda r: -r[1])[:12]
    if len(pr) >= 4:
        pr_ex.append(ex(f'What {pl} cost: the median price by dish', f'Median printed price of each tracked dish with at least four priced lines across the {N} menus.',
                        hbar(pr, unit='', dec=2, pre='£'), SRC, data=(['Dish', 'Median £', 'Priced lines'], [[a, f'{b:.2f}', c.split()[0]] for a, b, c in pr]), act=False))
CP = {p['course']: p for p in AU['prices']}

# ---------------------------------------------------------------- menu shape
def per_menu(k):
    xs = [sum(1 for d in v['dishes'] if d['course'] == k) for v in V]
    xs = [x for x in xs if x]
    return (st.median(xs) if xs else 0), len(xs)
shape = [(C, *per_menu(k)) for k, C, _ in COURSES]
veg = sum(1 for v in V if any(d.get('dish') == 'Vegetarian or vegan main' for d in v['dishes']))
no_dess = N - sum(1 for v in V if any(d['course'] == 'p' for d in v['dishes']))

# ---------------------------------------------------------------- Glasgow against Edinburgh (8 Dec 2026, once Edinburgh passed 40 menus)
def city_share(city, pool=None):
    out = {}
    for k, C, _ in COURSES:
        mv = [v for v in (pool if pool is not None else V) if (city is None or v['city'] == city) and any(d['course'] == k for d in v['dishes'])]
        if not mv:
            continue
        cnt = collections.Counter(l for v in mv for l in {d['dish'] for d in v['dishes'] if d['course'] == k and d.get('dish')})
        out[C] = (len(mv), {l: 100 * n / len(mv) for l, n in cnt.items()})
    return out
GS, ES = city_share('Glasgow'), city_share('Edinburgh')
city_rows = []
for k, C, _ in COURSES:
    if C in GS and C in ES and ES[C][0] >= 15:
        for l in set(GS[C][1]) | set(ES[C][1]):
            g, e = GS[C][1].get(l, 0), ES[C][1].get(l, 0)
            if max(g, e) >= 15:
                city_rows.append((C, l, g, e, e - g, GS[C][0], ES[C][0]))
city_rows.sort(key=lambda r: -abs(r[4]))
city_tbl = table(['Course', 'Dish', 'Glasgow menus', 'Edinburgh menus', 'Difference'],
                 [[C, f'<b>{esc(l)}</b>', f'{g:.0f}%', f'{e:.0f}%', ('+' if d > 0 else '\u2212') + f'{abs(d):.0f} pts'] for C, l, g, e, d, ng, ne in city_rows[:14]], num_cols=(2, 3, 4))
n_gla, n_edi = cities.get('Glasgow', 0), cities.get('Edinburgh', 0)

# London against Scotland: what London's menus list that Scottish menus do not, and the reverse
# Across the UK (9 Dec 2026, Gordon: "a rounded perspective of the UK for benchmarking"). Scotland stays the main read
# because the guest panel is Scottish; every other UK region with enough menus is set beside it.
_VI = {v['i']: v for v in json.JSONDecoder().raw_decode(_t[_t.index('{'):])[0]['venues']}
def region(v):
    dv = _VI.get(v['id'], {})
    na = dv.get('na') or ''
    if na == 'Scotland':
        return 'Scotland'
    if v['city'] == 'London':
        return 'London'
    if na in ('Wales', 'Northern Ireland'):
        return 'Wales and NI'
    if na == 'England' or dv.get('co') in ('United Kingdom', 'England'):
        return 'England outside London'
    return None
REG = collections.defaultdict(list)
for v in ALLV:
    r = region(v)
    if r:
        REG[r].append(v)
REGS = [r for r in ('Scotland', 'London', 'England outside London', 'Wales and NI') if len(REG[r]) >= 10]
RS = {r: city_share(None, REG[r]) for r in REGS}
uk_rows = []
if len(REGS) >= 2:
    for k, C, _ in COURSES:
        if all(C in RS[r] and RS[r][C][0] >= 8 for r in REGS):
            labs = set().union(*(RS[r][C][1] for r in REGS))
            for l in labs:
                vals = [RS[r][C][1].get(l, 0) for r in REGS]
                if max(vals) >= 15:
                    uk_rows.append((C, l, vals, max(vals) - min(vals)))
uk_rows.sort(key=lambda r: -r[3])
def _med(vs, k):
    xs = [d['price'] for v in vs for d in v['dishes'] if d['course'] == k and d.get('price') and 2 < d['price'] < 150]
    return st.median(xs) if len(xs) >= 20 else None
uk_kpi = table(['Region', 'Menus read', 'Median starter', 'Median main', 'Median dessert'],
               [[r, str(len(REG[r]))] + [(f'£{m:.2f}' if m else '–') for m in (_med(REG[r], 's'), _med(REG[r], 'm'), _med(REG[r], 'p'))] for r in REGS], num_cols=(1, 2, 3, 4))
uk_tbl = (heat(['Dish (course)'] + REGS, [(f'{l} ({C.lower()})', vals) for C, l, vals, d in uk_rows[:20]], fmt=lambda v: f'{v:.0f}%', key=('Fewer menus', 'More menus'))
          + '<p class="mn-note">Share of menus in each region that list the dish, shaded from light (few) to dark (many). Rows are the dishes whose share differs most between regions, largest spread first.</p>') if uk_rows else ''
lon_price = _med(REG.get('London', []), 'm')

# ---------------------------------------------------------------- the page
kp = lambda b, s: f'<div class=cs-kpi><b>{b}</b><span>{s}</span></div>'
top_gap = gap_rows[0] if gap_rows else None
dess = next((r for r in rows if r['course'] == 'Dessert' and r['l'] == 'Tiramisu'), None)
cover = (f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">Analysis</span><span>Dream Menu &middot; The supply side</span></div>'
         f'<h1>What is on the menu, <em>and what is missing</em></h1>'
         f'<p class="cs-stand">Dream Menu reads the published menus of the venues guests name most and sets every dish against what guests say they want. '
         f'{N} Scottish menus and {fmt(n_dish)} dishes so far, plus {len(ALLV) - N} menus from the rest of the UK for benchmarking, read line by line.</p>'
         f'<dl class="cs-meta"><div><dt>The question</dt><dd>Where do menus give guests what they want, and where do they not?</dd></div>'
         f'<div><dt>Evidence</dt><dd>{N} menus ({", ".join(f"{c} {n}" for c, n in cities.most_common(3))}), {fmt(n_dish)} dishes, {fmt(P["n_all"])} interviews</dd></div>'
         f'<div><dt>Updated</dt><dd>{LAST}</dd></div></dl>'
         f'<div class="cs-kpis">{kp(N, "menus read")}{kp(fmt(n_dish), "dishes recorded")}{kp(len(gap_rows), "opportunities: wanted, on few menus")}'
         + (kp("£" + format(CP["Main"]["median"], ".2f"), "median main") if "Main" in CP else '') + kp(no_dess, "menus with no desserts online") + '</div></div></section>')

secs = [('brief', 'In brief'), ('courses', 'Course by course'), ('gaps', 'The opportunities'), ('groups', 'Food groups'), ('prices', 'Prices'),
        ('shape', 'The shape of a menu'), ('cities', 'Glasgow and Edinburgh'), ('uk', 'Across the UK'), ('venues', 'The menus read'), ('method', 'How it is built')]
toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
sec = lambda i, n, kick, h2, lede, body: f'<section id="{i}"><p class="cs-kicker">{n:02d} · {kick}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>'
stakes_all = [r for r in rows if r['read'] == 'Expected']
brief = ('<ul class="mn-brief">'
         + (f'<li><b>The biggest gap is {esc(top_gap["l"].lower())}.</b> {top_gap["demand"]:.1f}% of guests name it as their dream {top_gap["course"].lower()}, yet only {top_gap["menus"]:.1f}% of menus list it.</li>' if top_gap else '')
         + (f'<li><b>Desserts are where menus fall shortest.</b> {dess["demand"]:.1f}% of guests want tiramisu for dessert; {dess["menus"]:.1f}% of the menus that show desserts list it, and {no_dess} of {N} menus publish no desserts at all.</li>' if dess else '')
         + f'<li><b>{len(stakes_all)} dishes are expected:</b> many guests want them and most menus already list them, led by {", ".join(r["l"].lower() for r in sorted(stakes_all, key=lambda r: -r["demand"])[:3])}. A menu without them is the odd one out.</li>'
         + (f'<li><b>A typical main costs £{CP["Main"]["median"]:.2f}</b> (middle half £{CP["Main"]["lo"]:.2f} to £{CP["Main"]["hi"]:.2f}); a starter £{CP["Starter"]["median"]:.2f} and a dessert £{CP["Dessert"]["median"]:.2f}.</li>' if 'Main' in CP and 'Starter' in CP and 'Dessert' in CP else '')
         + '</ul>')
reads = ('<div class="mn-key"><p class="mn-keyh">How to read the colours. Every dish is graded on two things: how many guests name it, and how many menus list it.</p>'
         '<p><b class="g">Opportunity</b> Many guests want it (top quarter for the course) but fewer than one menu in four lists it. Adding it meets demand few rivals serve.</p>'
         '<p><b class="t">Expected</b> Many guests want it (above the middle for the course) and one menu in four or more already lists it. Guests look for it; leaving it off stands out.</p>'
         '<p><b class="o">Crowded</b> One menu in four or more lists it, but fewer guests want it than most dishes. Plenty of supply for the demand.</p>'
         '<p><b class="n">Specialist</b> Few guests want it and few menus list it. A point of difference rather than a must.</p></div>')
venues_tbl = table(['Venue', 'City', 'Dishes', 'Menu read'], [[vlink(v), esc(v['city']), str(len(v['dishes'])), esc(dt.date.fromisoformat(v['date']).strftime('%b %Y'))]
                                                       for v in sorted(ALLV, key=lambda v: (v['city'] != 'Glasgow', v['city'] == 'London', v['city'], v['name']))])
body = (sec('brief', 1, 'In brief', 'What the menus say', f'From {N} published menus read line by line, set against what {fmt(P["n_all"])} guests name.', brief)
        + sec('courses', 2, 'Course by course', 'Where demand and supply meet, and where they do not',
              'Each dot is a dish. The higher it sits, the more guests name it; the further right, the more menus list it. Top left is where the opportunities are: dishes guests want that few menus offer.', reads + ''.join(course_ex))
        + sec('gaps', 3, 'The opportunities', f'{len(gap_rows)} dishes guests want that few menus list',
              'Ranked by how many guests want each dish. The last column divides the share of guests by the share of menus: above 1 means more demand than supply, so the higher it is, the less competition there is for that demand.',
              gap_tbl + sowhat('venues', 'Add one opportunity dish to the course where it sits and name it on the menu and online. Guests already want it, and few venues nearby list it.')
              + sowhat('suppliers', 'The opportunity dishes are the ones to lead with: a venue can add them without competing with every menu in town.'))
        + sec('groups', 4, 'Food groups', 'Which kinds of dish guests want, course by course', 'Bars show the share of guests; notes show the share of menus with at least one dish in the group. Highlighted groups are listed by fewer than twice as many menus as guests who want them.', ''.join(grp_ex))
        + sec('prices', 5, 'Prices', 'What the dishes guests want cost', 'Printed prices from the menus read; dishes with fewer than four priced lines are left out.', ''.join(pr_ex) + '<p class="mn-note"><a href="/analysis/prices"><b>See the full price analysis</b></a>: the price band of every dish, demand against price, Glasgow against Edinburgh, and a price check for your own menu.</p>')
        + sec('shape', 6, 'The shape of a menu', 'How many dishes a menu offers, course by course',
              'The median number of dishes on menus that list the course.',
              table(['Course', 'Median dishes listed', 'Menus listing the course'], [[C, f'{m:g}', str(n)] for C, m, n in shape], num_cols=(1, 2)))
        + (sec('cities', 7, 'Glasgow and Edinburgh', 'Where the two cities\u2019 menus differ', f'Share of menus listing each dish in each city ({n_gla} Glasgow menus, {n_edi} Edinburgh), largest differences first. Dishes on fewer than 15% of menus in both cities are left out.', city_tbl) if city_rows else '')
        + (sec('uk', 8, 'Across the UK', 'How menus compare across the UK', f'Menus read in each UK region, for benchmarking. The shares above use Scottish menus only, because the guest panel is Scottish; here every region with ten or more menus is set side by side. The second table lists the dishes whose share of menus differs most between regions.', uk_kpi + uk_tbl) if uk_rows else '')
        + sec('venues', 9, 'The menus read', f'{len(ALLV)} venues guests name', 'Each menu was read from the venue’s own website or its own PDF on the date shown. Menus change; Dream Menu reads them again as it grows the audit.', venues_tbl)
        + sec('method', 10, 'How it is built', 'The method',
              '<span>Venues are chosen by how often guests name them. Each dish on a menu is matched to one of the dishes Dream Menu tracks (or left unmatched); a dish counts once per menu. '
              'Shares are worked out per course over the menus where that course was read, so a menu that keeps desserts on a separate card does not count as &ldquo;no tiramisu&rdquo;. '
              f'Guest shares come from {fmt(P["n_all"])} interviews. {n_map:,} of {n_dish:,} dishes matched a tracked dish. Delivery apps, listings and photos of menus are not used.</span>', ''))

CSS = '''<style>
.mn .mn-brief{font-size:17px;line-height:1.5;padding-left:20px;max-width:72ch}.mn .mn-brief li{margin:0 0 12px}
.mn .mn-key{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:8px 22px;margin:6px 0 22px;font-size:14.5px;line-height:1.45}
.mn .mn-key p{margin:0}.mn .mn-key .mn-keyh{grid-column:1/-1;font-weight:600}.mn .mn-key b{display:inline-block;padding:1px 8px;border-radius:999px;color:#fff;font-size:12px;margin-right:6px}
.mn .mn-key .g{background:var(--c2)}.mn .mn-key .t{background:var(--c1)}.mn .mn-key .o{background:var(--c3)}.mn .mn-key .n{background:var(--cm);color:var(--ink)}
.mn .mn-sc{width:100%;height:auto;display:block}.mn .sv-ax{font-size:11px;fill:var(--muted)}.mn .sv-lab{font-size:12px;fill:var(--muted)}
.mn .mn-note{font-size:13.5px;color:var(--muted);margin:8px 0 18px}
.mn .sv-pt{font-size:12px;fill:var(--ink);paint-order:stroke;stroke:var(--card,#fff);stroke-width:3px}
</style>'''
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
TITLE = 'What is on the menu? Demand against supply | Dream Menu'
DESC = f'{N} published menus read line by line and set against what guests want: the opportunities, the expected dishes and what dishes cost.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(TITLE)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/analysis/menus', h)
h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/case.css"><script src="/case.js" defer></script>', 1)
h = h.replace('</head>', CSS + '\n</head>', 1)
os.makedirs('analysis', exist_ok=True)
open('analysis/menus.html', 'w', encoding='utf-8').write(h + '<main class="mn">\n' + cover + f'<div class="wrap cs-body">{toc}<article class="cs-art">{body}</article></div>\n</main>' + FOOT)
json.dump(dict(n=N, dishes=n_dish, gaps=len(gap_rows), top_gap=top_gap and dict(l=top_gap['l'], c=top_gap['course'], d=top_gap['demand'], m=top_gap['menus']),
               main=CP.get('Main', {}).get('median'), no_dessert=no_dess, cities=dict(cities)),
          open('tools/data/menus-summary.json', 'w', encoding='utf-8'), indent=1)
print(f'analysis/menus.html: {N} menus, {n_dish} dishes, {len(gap_rows)} gaps')
