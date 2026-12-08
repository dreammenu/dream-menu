"""Same season, year on year (8 Dec 2026).

Every early-to-recent move compares pooled quarters: the early pool (2025-Q3 and Q4) is mostly October to December
answers, the recent pool mostly spring and summer. A winter dish can then look like it is falling when only the
season mix changed. This checks each clear mover against the same quarter a year earlier.

compute() -> rows, one per clear mover on a food course with a year-ago quarter to compare:
  l, course, level, move           the headline move (pooled early against pooled recent, in points)
  q0, q1, s0, s1, n0, n1           the like-for-like quarters, their shares and their answer counts
  yoy, p                           the same-season change and its two-proportion test
  verdict                          Holds / Holds, smaller / Mostly season mix / Reverses
Drinks are left out: the drink question changed in August 2026, so no year-ago quarter is like for like.
"""
import json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(fn, var):
    s = open(os.path.join(ROOT, fn), encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def _p(c0, n0, c1, n1):
    pp = (c0 + c1) / (n0 + n1)
    se = math.sqrt(pp * (1 - pp) * (1 / n0 + 1 / n1))
    return 1.0 if se == 0 else math.erfc(abs(c1 / n1 - c0 / n0) / se / math.sqrt(2))


def verdict(move, yoy):
    if move * yoy < 0:
        return 'Reverses'
    r = abs(yoy) / abs(move) if move else 0
    return 'Holds' if r >= 0.6 else 'Holds, smaller' if r >= 0.34 else 'Mostly season mix'


def compute(P=None):
    P = P or _load('partner-data.js', 'DM_PARTNER')
    out, seen = [], set()
    for m in sorted(P['movers'], key=lambda m: m['level'] != 'Group'):
        k = next(k for k in P['order'] if P['trends'][k]['label'] == m['course'])
        if k not in 'smdp':
            continue
        t = P['trends'][k]
        it = next((x for x in (t['groups'] if m['level'] == 'Group' else t['cats']) if x['c'] == m['c']), None)
        key = (m['l'], m['course'], m['move'])
        if not it or key in seen:
            continue
        seen.add(key)
        q, nq = t['q'], t['n_q']
        ss = it.get('ss')
        if ss and ss.get('n0') and ss.get('n1'):
            # 8 Dec 2026: build_weights.py pools the same months in both years (September to December) and weights both
            # to the same respondent mix, so the check controls for season and for who was asked
            W = P.get('weighting', {}).get('season', {})
            out.append(dict(l=m['l'], course=m['course'], level=m['level'], move=m['move'], q0=W.get('a', 'Sep to Dec 2025'),
                            q1=W.get('b', 'Sep to Dec 2026'), s0=ss['s0'], s1=ss['s1'], n0=ss['n0'], n1=ss['n1'], yoy=ss['move'],
                            p=ss['p'], verdict=verdict(m['move'], ss['move']), weighted=True))
            continue
        i1 = max(i for i, n in enumerate(nq) if n)                       # the latest quarter with answers
        y, qn = q[i1].split('-Q')
        i0 = q.index(f'{int(y) - 1}-Q{qn}') if f'{int(y) - 1}-Q{qn}' in q else None
        if i0 is None or not nq[i0]:
            continue
        s0, s1 = it['share'][i0] or 0, it['share'][i1] or 0
        c0, c1 = round(s0 * nq[i0] / 100), round(s1 * nq[i1] / 100)
        yoy = round(s1 - s0, 1)
        out.append(dict(l=m['l'], course=m['course'], level=m['level'], move=m['move'], q0=q[i0], q1=q[i1],
                        s0=s0, s1=s1, n0=nq[i0], n1=nq[i1], yoy=yoy, p=round(_p(c0, nq[i0], c1, nq[i1]), 3),
                        verdict=verdict(m['move'], yoy)))
    out.sort(key=lambda r: r['move'])
    return out


QN = {'1': 'January to March', '2': 'April to June', '3': 'July to September', '4': 'October to December'}


def span(q):
    if '-Q' not in q:
        return q
    y, n = q.split('-Q')
    return f'{QN[n]} {y}'


def _pts(v):
    return f'{v:+.1f}'.replace('-', '\u2212') + ' pts'


def table_html(rows, partial_to=None):
    """A compact table: the verdicts are the finding; the figures are shares of each course's answers."""
    if not rows:
        return ''
    q0, q1 = rows[0]['q0'], rows[0]['q1']
    head = (f'<tr><th>Clear move</th><th>Course</th><th>Headline move</th><th>{span(q0)}</th>'
            f'<th>{span(q1)}{" (to " + partial_to + ")" if partial_to else ""}</th><th>Same season</th><th>Verdict</th></tr>')
    body = []
    for r in rows:
        cls = 'sc-' + r['verdict'].split(',')[0].lower().replace(' ', '-')
        grp = ' (group)' if r['level'] == 'Group' else ''
        star = '*' if r['p'] < 0.05 else ''
        body.append(f'<tr class="{cls}"><td data-label="Clear move"><b>{r["l"]}</b>{grp}</td><td data-label="Course">{r["course"]}</td>'
                    f'<td data-label="Headline move">{_pts(r["move"])}</td><td data-label="{span(q0)}">{r["s0"]:.1f}%</td>'
                    f'<td data-label="{span(q1)}">{r["s1"]:.1f}%</td><td data-label="Same season">{_pts(r["yoy"])}{star}</td>'
                    f'<td data-label="Verdict"><span class="sc-v">{r["verdict"]}</span></td></tr>')
    return (f'<div class="tablewrap sc-wrap"><table class="stack sc-table"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div>' +
            ('<p class="iv-src">The same months a year apart (September to December), both weighted to the same respondent mix. '
             if rows[0].get('weighted') else '<p class="iv-src">Same quarter a year apart, from the same interviews. ') +
            '* The same-season change alone passes a two-proportion test (p &lt; 0.05). '
            'Each season holds about 180 to 300 answers, too few to test most single-season changes on their own, so the verdict reads direction and size: '
            'Holds (60% or more of the headline move), Holds, smaller (a third or more), Mostly season mix (less than a third), Reverses.</p>')


def sentence(rows):
    if not rows:
        return ''
    hold = [r for r in rows if r['verdict'] in ('Holds', 'Holds, smaller')]
    mix = [r for r in rows if r['verdict'] == 'Mostly season mix']
    rev = [r for r in rows if r['verdict'] == 'Reverses']
    t = (f' Because the early quarters are autumn and winter answers and the recent ones mostly spring and summer, every clear move is also checked '
         f'season for season, {span(rows[0]["q0"])} against {span(rows[0]["q1"])}' + (' with the same respondent mix' if rows[0].get('weighted') else '') +
         f': {len(hold)} of {len(rows)} hold their direction')
    if mix:
        t += ', while ' + ' and '.join(f'{r["l"].lower()} ({r["move"]:+.1f} pts headline, {r["yoy"]:+.1f} same season)' for r in mix[:2]) + (' is' if len(mix) == 1 else ' are') + ' mostly season mix'
    if rev:
        t += ', and ' + ' and '.join(r['l'].lower() for r in rev[:2]) + (' reverses' if len(rev) == 1 else ' reverse')
    return (t + '.').replace(' -', ' −').replace('(-', '(−')
