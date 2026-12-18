#!/usr/bin/env python3
"""What does it cost? (/analysis/prices), 18 Dec 2026.

Gordon: "Yes and do all of this" (price intelligence first). The menu audit holds a printed price for most dish lines;
/analysis/menus shows one median per dish. This page reads the same prices as a market: the price band of each tracked
dish, demand set against price, where Glasgow and Edinburgh differ, where prices spread widest, how prices end, and a
price check a venue can run against the prices read.

Reads   tools/data/menu-audit.json, menu-audit-public.js (guest shares), dm-data.js (which venues are Scottish)
Writes  analysis/prices.html            partners only: /analysis/:path+ is behind middleware.js and has no open copy
        partner/price-data.js           the price points behind the price check (partner folder, never served signed out)
        tools/data/prices-summary.json  headline figures for other builders
Run after build_menu_audit.py and build_menus.py:  python3 tools/build_prices.py

Rules kept: Scottish menus only for the main read (the guest panel is Scottish); a band needs MIN_LINES priced lines
from MIN_VENUES menus; places are compared in per cent; printed prices only, nothing estimated.
"""
import collections, datetime as dt, html, json, os, re, statistics as st, sys
sys.path.insert(0, os.path.dirname(__file__))
from cs_kit import Ex, hbar, sowhat, esc, table

MIN_LINES, MIN_VENUES = 8, 5          # a price band for a dish
CITY_LINES, CITY_VENUES = 6, 4        # a city median for a dish


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


AU = load('menu-audit-public.js', 'DM_AUDIT')
MA = json.load(open('tools/data/menu-audit.json', encoding='utf-8'))
P = load('partner-data.js', 'DM_PARTNER')
_t = open('dm-data.js', encoding='utf-8').read()
_NA = {v['i']: v.get('na') for v in json.JSONDecoder().raw_decode(_t[_t.index('{'):])[0]['venues']}
V = [v for v in MA['venues'] if v.get('dishes') and _NA.get(v['id']) == 'Scotland']
N = len(V)
COURSES = [('m', 'Main', 'mains'), ('s', 'Starter', 'starters'), ('d', 'Side', 'sides'), ('p', 'Dessert', 'desserts')]
CNAME = {k: C for k, C, _ in COURSES}
fmt = lambda n: f'{n:,}'
gbp = lambda v: f'£{v:.2f}'
low = lambda t: ' '.join(w if (w.isupper() and len(w) > 1) else w.lower() for w in t.split(' '))   # lower case, keeping BBQ and the like
UNIT_PRICED = {'Oysters'}   # priced singly on some menus and by the half dozen on others: no like-for-like spread
ex = Ex()
LAST = dt.date.fromisoformat(max(v['date'] for v in V)).strftime('%-d %B %Y')
SRC = f'Dream Menu menu audit: printed prices on {N} Scottish menus read from venues’ own websites to {LAST}, set against {fmt(P["n_all"])} Dream Menu interviews'
DEMAND = {(r['course'], r['l']): r for r in AU['rows']}


def pct(xs, q):
    """Percentile by linear interpolation; xs sorted."""
    if len(xs) == 1:
        return xs[0]
    i = (len(xs) - 1) * q
    lo = int(i)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


# ---------------------------------------------------------------- the price points
pts = collections.defaultdict(list)      # (course key, dish) -> [(price, venue id, city)]
allp = []                                # every printed price with its course
for v in V:
    for d in v['dishes']:
        pr = d.get('price')
        if isinstance(pr, (int, float)) and 1 < pr < 150:
            allp.append((d['course'], pr, v['city']))
            if d.get('dish'):
                pts[(d['course'], d['dish'])].append((float(pr), v['id'], v['city']))

BAND = []
for (k, l), ps in pts.items():
    if k not in CNAME:
        continue
    venues = {i for _, i, _ in ps}
    if len(ps) < MIN_LINES or len(venues) < MIN_VENUES:
        continue
    xs = sorted(p for p, _, _ in ps)
    r = DEMAND.get((CNAME[k], l), {})
    BAND.append(dict(k=k, l=l, n=len(xs), v=len(venues), p10=pct(xs, .1), q1=pct(xs, .25), med=st.median(xs), q3=pct(xs, .75), p90=pct(xs, .9),
                     demand=r.get('demand') or 0.0, menus=r.get('menus'), read=r.get('read'), xs=xs,
                     city={c: sorted(p for p, _, cc in ps if cc == c) for c in ('Glasgow', 'Edinburgh')},
                     cityv={c: len({i for _, i, cc in ps if cc == c}) for c in ('Glasgow', 'Edinburgh')}))
for b in BAND:
    b['spread'] = 100 * (b['q3'] / b['q1'] - 1) if b['q1'] else 0
by_course = lambda k: [b for b in BAND if b['k'] == k]
n_lines = sum(b['n'] for b in BAND)
n_priced = len(allp)


# ---------------------------------------------------------------- 1. the price ladder
def ladder(k):
    rows = sorted(by_course(k), key=lambda b: -b['med'])
    top = min(max(b['p90'] for b in rows) * 1.04, max(b['q3'] for b in rows) * 1.35)   # one very long tail must not squash every other row
    step = 2 if top <= 12 else 5 if top <= 30 else 10
    X = lambda v: 100 * v / top
    ticks = ''.join(f'<em style="left:{X(t):.1f}%">£{t}</em>' for t in range(0, int(top) + 1, step))
    out = [f'<li class="pl-ax" aria-hidden="true"><span class="l"></span><span class="t">{ticks}</span><span class="v"></span></li>']
    for b in rows:
        tip = (f'<b>{esc(b["l"])}</b><br>Typical price {gbp(b["med"])}<br>Middle half {gbp(b["q1"])} to {gbp(b["q3"])}<br>Most prices {gbp(b["p10"])} to {gbp(b["p90"])}'
               f'<br>{b["n"]} prices on {b["v"]} menus' + (f'<br>Named by {b["demand"]:.1f}% of guests' if b['demand'] else ''))
        note = f'{b["n"]} prices' + (f' · {b["demand"]:.1f}% of guests' if b['demand'] else '')
        out.append(f'<li tabindex="0" data-p="{b["med"]:.2f}" data-d="{b["demand"]:.2f}" data-s="{b["spread"]:.1f}" data-tip="{esc(tip)}">'
                   f'<span class="l">{esc(b["l"])}<small>{esc(note)}</small></span>'
                   f'<span class="t"><i class="w{" clip" if b["p90"] > top else ""}" style="left:{X(b["p10"]):.1f}%;width:{max(0.4, min(X(b["p90"]), 100) - X(b["p10"])):.1f}%"></i>'
                   f'<i class="q" style="left:{X(b["q1"]):.1f}%;width:{max(0.8, X(b["q3"]) - X(b["q1"])):.1f}%"></i>'
                   f'<b class="m" style="left:{X(b["med"]):.1f}%"></b></span><span class="v">{gbp(b["med"])}</span></li>')
    return f'<ul class="pl" data-course="{k}">' + ''.join(out) + '</ul>'


tabs = ''.join(f'<button type="button" class="pl-tab{" on" if i == 0 else ""}" data-course="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(pl.capitalize())}'
               f'<small>{len(by_course(k))}</small></button>' for i, (k, C, pl) in enumerate(COURSES) if by_course(k))
sorts = ''.join(f'<button type="button" class="pl-sort{" on" if i == 0 else ""}" data-key="{key}" aria-pressed="{"true" if i == 0 else "false"}">{lab}</button>'
                for i, (key, lab) in enumerate((('p', 'Highest price'), ('d', 'Most wanted'), ('s', 'Widest spread'))))
ladder_html = (f'<div class="pl-wrap"><div class="pl-bar"><div class="pl-tabs" role="group" aria-label="Course">{tabs}</div>'
               f'<div class="pl-sorts" role="group" aria-label="Order">{sorts}</div></div>'
               + ''.join(f'<div class="pl-pane" data-course="{k}"><h4 class="pl-h">{esc(pl.capitalize())}</h4>{ladder(k)}</div>' for k, C, pl in COURSES if by_course(k)) + '</div>')
ladder_data = (['Course', 'Dish', 'Typical £', 'Middle half from £', 'to £', 'Prices', 'Menus', 'Guests who name it %'],
               [[CNAME[b['k']], b['l'], f'{b["med"]:.2f}', f'{b["q1"]:.2f}', f'{b["q3"]:.2f}', str(b['n']), str(b['v']), f'{b["demand"]:.1f}' if b['demand'] else '']
                for k, _, _ in COURSES for b in sorted(by_course(k), key=lambda b: -b['med'])])
LEG_L = [('Middle half of prices', '', 'background:var(--c1)'), ('Most prices (tenth to ninetieth in a hundred)', '', 'background:var(--cm)'), ('Typical price (the median)', 'dot', 'background:var(--ink)')]


ladder_ex = ex('What each dish costs: the typical price and the range around it', f'{fmt(n_lines)} printed prices across {len(BAND)} tracked dishes. Hover or tap a row for the full range.', ladder_html, SRC, data=ladder_data, legend=LEG_L, act=False)


# ---------------------------------------------------------------- 2. demand against price
def pscatter(k, phone=False):
    R = [b for b in by_course(k) if b['demand'] > 0]
    W, H, L, B, T, RM = (360, 380, 54, 42, 16, 14) if phone else (640, 340, 46, 40, 16, 20)
    xm = max(b['med'] for b in R) * 1.1
    ym = max(b['demand'] for b in R) * 1.14
    X = lambda v: L + (W - L - RM) * v / xm
    Y = lambda v: H - B - (H - B - T) * v / ym
    mx, my = st.median(b['med'] for b in R), st.median(b['demand'] for b in R)
    g = [f'<line x1="{X(mx):.1f}" x2="{X(mx):.1f}" y1="{T}" y2="{H - B}" stroke="var(--rule)" stroke-dasharray="4 4"/>',
         f'<line x1="{L}" x2="{W - RM}" y1="{Y(my):.1f}" y2="{Y(my):.1f}" stroke="var(--rule)" stroke-dasharray="4 4"/>',
         f'<line x1="{L}" x2="{W - RM}" y1="{H - B}" y2="{H - B}" stroke="var(--rule-strong,#999)"/>']
    xt = 2 if xm <= 14 else 5 if xm <= 34 else 10
    for t in range(0, int(xm) + 1, xt):
        g.append(f'<text x="{X(t):.1f}" y="{H - B + 16}" text-anchor="middle" class="sv-ax">£{t}</text>')
    yt = 1 if ym < 7 else 2 if ym < 15 else 5
    for t in range(0, int(ym) + 1, yt):
        g.append(f'<text x="{L - 8}" y="{Y(t) + 4:.1f}" text-anchor="end" class="sv-ax">{t}%</text>')
    g.append(f'<text x="{(L + W) / 2:.0f}" y="{H - 6}" text-anchor="middle" class="sv-lab">Typical printed price</text>')
    g.append(f'<text transform="translate(12 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle" class="sv-lab">Share of guests who name it</text>')
    g.append(f'<text x="{L + 6}" y="{T + 10}" class="sv-ax">wanted, lower priced</text>')
    g.append(f'<text x="{W - RM - 4}" y="{T + 10}" text-anchor="end" class="sv-ax">wanted, higher priced</text>')
    placed = []
    for b in sorted(R, key=lambda b: b['demand']):
        x, y = X(b['med']), Y(b['demand'])
        hot = b['demand'] >= my
        col = ('var(--c2)' if b['med'] < mx else 'var(--c1)') if hot else 'var(--cm)'
        tip = f'<b>{esc(b["l"])}</b><br>Named by {b["demand"]:.1f}% of guests<br>Typical price {gbp(b["med"])}<br>Middle half {gbp(b["q1"])} to {gbp(b["q3"])}'
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if hot else 4}" fill="{col}" fill-opacity="{0.92 if hot else 0.55}" tabindex="0" data-tip="{esc(tip)}"/>')
    for b in sorted([b for b in R if b['demand'] >= my], key=lambda b: -b['demand']):
        x, y = X(b['med']), Y(b['demand'])
        wl = 6.6 * len(b['l'])
        for anchor in (('end', 'start') if x > W * 0.6 else ('start', 'end')):
            x0 = x - 9 - wl if anchor == 'end' else x + 9
            if x0 < L or x0 + wl > W + 2:
                continue
            if any(abs(y - py) < 14 and x0 < px1 and px0 < x0 + wl for px0, px1, py in placed):
                continue
            placed.append((x0, x0 + wl, y))
            g.append(f'<text x="{x + (-9 if anchor == "end" else 9):.1f}" y="{y + 4:.1f}" text-anchor="{anchor}" class="sv-pt">{esc(b["l"])}</text>')
            break
    return (f'<svg class="svgc mn-sc {"sv-phone" if phone else "sv-wide"}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{esc(CNAME[k])}s: share of guests who name each dish against its typical printed price">' + ''.join(g) + '</svg>')


LEG_S = [('Wanted and priced below the middle', '', 'background:var(--c2)'), ('Wanted and priced above the middle', '', 'background:var(--c1)'),
         ('Named by fewer guests than most', '', 'background:var(--cm)')]
sc_panes, sc_tabs, sc_rows = [], [], []
VALUE = {}
for k, C, pl in COURSES:
    R = [b for b in by_course(k) if b['demand'] > 0]
    if len(R) < 6:
        continue
    mx, my = st.median(b['med'] for b in R), st.median(b['demand'] for b in R)
    lo_ = sorted([b for b in R if b['demand'] >= my and b['med'] < mx], key=lambda b: -b['demand'])
    high = sorted([b for b in R if b['demand'] >= my and b['med'] >= mx], key=lambda b: -b['demand'])
    VALUE[k] = (lo_, high)
    sub = ((f'<b>Wanted and lower priced:</b> {", ".join(low(b["l"]) for b in lo_[:4])}. ' if lo_ else '')
           + (f'<b>Wanted and higher priced:</b> {", ".join(low(b["l"]) for b in high[:4])}.' if high else ''))
    sc_tabs.append(f'<button type="button" class="pl-tab" data-course="{k}">{esc(pl.capitalize())}</button>')
    sc_panes.append(f'<div class="pl-pane" data-course="{k}"><h4 class="pl-h">{esc(pl.capitalize())}</h4><p class="mn-note">{sub}</p>{pscatter(k)}{pscatter(k, True)}</div>')
    sc_rows += [[C, b['l'], f'{b["demand"]:.1f}', f'{b["med"]:.2f}'] for b in sorted(R, key=lambda b: -b['demand'])]
sc_html = (f'<div class="pl-wrap"><div class="pl-bar"><div class="pl-tabs" role="group" aria-label="Course">{"".join(sc_tabs)}</div></div>{"".join(sc_panes)}</div>')
sc_ex = [ex('What guests want against what it costs, course by course', 'Each dot is a dish with a price band. Switch course with the buttons.', sc_html, SRC, legend=LEG_S, act=False,
            data=(['Course', 'Dish', 'Share of guests %', 'Typical £'], sc_rows))]


# ---------------------------------------------------------------- 3. Glasgow and Edinburgh
CITY = []
for b in BAND:
    g, e = b['city']['Glasgow'], b['city']['Edinburgh']
    if len(g) >= CITY_LINES and len(e) >= CITY_LINES and b['cityv']['Glasgow'] >= CITY_VENUES and b['cityv']['Edinburgh'] >= CITY_VENUES:
        mg, me = st.median(g), st.median(e)
        CITY.append(dict(b=b, g=mg, e=me, d=100 * (me / mg - 1), ng=len(g), ne=len(e)))
CITY.sort(key=lambda r: -r['d'])


def city_db(rows):
    top = max(max(r['g'], r['e']) for r in rows) * 1.08
    out = []
    for r in rows:
        cls = 'up' if r['d'] > 3 else 'down' if r['d'] < -3 else 'flat'
        x1, x2 = 100 * min(r['g'], r['e']) / top, 100 * max(r['g'], r['e']) / top
        lab = f'{r["b"]["l"]} ({CNAME[r["b"]["k"]].lower()})'
        tip = (f'<b>{esc(lab)}</b><br>Glasgow: {gbp(r["g"])} ({r["ng"]} prices)<br>Edinburgh: {gbp(r["e"])} ({r["ne"]} prices)'
               f'<br>Edinburgh is {abs(r["d"]):.0f}% {"dearer" if r["d"] > 0 else "cheaper"}')
        out.append(f'<li class="{cls}" tabindex="0" data-tip="{esc(tip)}"><span class="l">{esc(lab)}</span><span class="t">'
                   f'<span class="seg" style="left:{x1:.1f}%;width:{max(0.3, x2 - x1):.1f}%"></span>'
                   f'<span class="a" style="left:{100 * r["g"] / top:.1f}%"></span><span class="b" style="left:{100 * r["e"] / top:.1f}%"></span></span>'
                   f'<span class="v">{"+" if r["d"] > 0 else "−" if r["d"] < 0 else ""}{abs(r["d"]):.0f}%<small>Edinburgh</small></span></li>')
    legend = ('<div class="ex-legend"><span><i class="ring"></i>Glasgow</span><span><i class="dot" style="background:var(--c1)"></i>Edinburgh, dearer</span>'
              '<span><i class="dot" style="background:var(--c2)"></i>Edinburgh, cheaper</span></div>')
    return legend + '<ul class="db">' + ''.join(out) + '</ul>'


def course_med(k, city=None):
    xs = [p for c, p, cc in allp if c == k and (city is None or cc == city)]
    return (st.median(xs), len(xs)) if len(xs) >= 20 else (None, len(xs))


city_ex = ''
if len(CITY) >= 4:
    dear = [r for r in CITY if r['d'] > 3]
    cheap = [r for r in CITY if r['d'] < -3]
    sub = (f'{len(dear)} of {len(CITY)} dishes with enough prices in both cities cost more in Edinburgh; {len(cheap)} cost less. '
           f'A dish is compared when each city has at least {CITY_LINES} prices from {CITY_VENUES} menus.')
    shown = dear[:10] + cheap[-8:]
    sub += f' The chart shows the {len(dear[:10])} widest gaps where Edinburgh is dearer and the {len(cheap[-8:])} where it is cheaper; all {len(CITY)} are in the data table.'
    city_ex = ex('Glasgow against Edinburgh: the typical price of the same dish', sub, city_db(shown), SRC, act=False,
                 data=(['Dish', 'Course', 'Glasgow £', 'Edinburgh £', 'Edinburgh against Glasgow %', 'Glasgow prices', 'Edinburgh prices'],
                       [[r['b']['l'], CNAME[r['b']['k']], f'{r["g"]:.2f}', f'{r["e"]:.2f}', f'{r["d"]:+.0f}', str(r['ng']), str(r['ne'])] for r in CITY]))
cm_rows = []
for k, C, pl in COURSES:
    a, g, e = course_med(k), course_med(k, 'Glasgow'), course_med(k, 'Edinburgh')
    if a[0] and g[0] and e[0]:
        cm_rows.append([f'<b>{C}</b>', gbp(a[0]), gbp(g[0]), gbp(e[0]), f'{100 * (e[0] / g[0] - 1):+.0f}%', fmt(a[1])])
course_tbl = table(['Course', 'Scotland', 'Glasgow', 'Edinburgh', 'Edinburgh against Glasgow', 'Prices read'], cm_rows, num_cols=(1, 2, 3, 4, 5)) if cm_rows else ''

# ---------------------------------------------------------------- 4. where prices spread
SP = sorted([b for b in BAND if b['n'] >= 12 and b['l'] not in UNIT_PRICED], key=lambda b: -b['spread'])
wide, tight = SP[:8], sorted(SP[-8:], key=lambda b: b['spread'])
sp_note = lambda b: f'{gbp(b["q1"])} to {gbp(b["q3"])} · {CNAME[b["k"]].lower()}'
spread_ex = (ex('Where menus disagree most on price', 'How far the dearer end of the middle half sits above the cheaper end. A wide gap means venues charge very different prices for the same dish.',
                hbar([(b['l'], b['spread'], sp_note(b)) for b in wide], unit='%', dec=0), SRC, act=False,
                data=(['Dish', 'Course', 'Gap %', 'Middle half from £', 'to £', 'Prices'], [[b['l'], CNAME[b['k']], f'{b["spread"]:.0f}', f'{b["q1"]:.2f}', f'{b["q3"]:.2f}', str(b['n'])] for b in wide]))
             + ex('Where menus agree on price', 'The same measure for the dishes with the narrowest gap. Here the market has settled on a price, and a venue that charges more has to show why.',
                  hbar([(b['l'], b['spread'], sp_note(b)) for b in tight], unit='%', dec=0, on=set()), SRC, act=False,
                  data=(['Dish', 'Course', 'Gap %', 'Middle half from £', 'to £', 'Prices'], [[b['l'], CNAME[b['k']], f'{b["spread"]:.0f}', f'{b["q1"]:.2f}', f'{b["q3"]:.2f}', str(b['n'])] for b in tight])))

# ---------------------------------------------------------------- 5. how prices end
def ending(p):
    c = round((p - int(p)) * 100)
    return {0: 'Whole pounds (.00)', 50: 'Fifty pence (.50)', 95: 'Ninety-five (.95)', 99: 'Ninety-nine (.99)', 90: 'Ninety (.90)'}.get(c, 'Anything else')


END = collections.Counter(ending(p) for _, p, _ in allp)
END_M = collections.Counter(ending(p) for c, p, _ in allp if c == 'm')
n_m = sum(END_M.values())
end_rows = [(l, 100 * n / n_priced, f'{100 * END_M[l] / n_m:.0f}% of main prices') for l, n in END.most_common()]
end_ex = ex('How printed prices end', f'Share of all {fmt(n_priced)} printed prices by the pence they end on; the note gives the same share for mains alone.',
            hbar(end_rows, unit='%', dec=0, on={end_rows[0][0]}), SRC, act=False,
            data=(['Ending', 'Share of all prices %', 'Share of main prices %'], [[l, f'{v:.1f}', n.split('%')[0]] for l, v, n in end_rows]))

# ---------------------------------------------------------------- 6. the price check (data in the partner folder)
os.makedirs('partner', exist_ok=True)
PD = dict(asof=LAST, menus=N,
          dishes=[dict(c=b['k'], l=b['l'], d=round(b['demand'], 1), g=b['city']['Glasgow'], e=b['city']['Edinburgh'], a=b['xs']) for k, _, _ in COURSES
                  for b in sorted(by_course(k), key=lambda b: b['l'])])
open('partner/price-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_prices.py. Partners only. */\nwindow.DM_PRICE=' + json.dumps(PD, ensure_ascii=False, separators=(',', ':')) + ';\n')
check_html = ('<div class="pc" id="pc"><div class="pc-form"><label>Course<select id="pc-course"></select></label><label>Dish<select id="pc-dish"></select></label>'
              '<label>Where<select id="pc-city"><option value="a">All of Scotland</option><option value="g">Glasgow</option><option value="e">Edinburgh</option></select></label>'
              '<label>Your price<span class="pc-in"><i>£</i><input id="pc-price" type="number" inputmode="decimal" min="1" max="150" step="0.05" placeholder="14.50"></span></label></div>'
              '<div class="pc-out" id="pc-out" aria-live="polite"><p class="pc-wait">Pick a dish and type a price to see where it sits among the prices read.</p></div></div>'
              '<script src="/partner/price-data.js" defer></script><script src="/partner/price-check.js" defer></script>')

# ---------------------------------------------------------------- the page
top_m = sorted([b for b in by_course('m') if b['demand'] > 0], key=lambda b: -b['demand'])
lead = top_m[0] if top_m else None
dearest = max(by_course('m'), key=lambda b: b['med'])
cheapest = min(by_course('m'), key=lambda b: b['med'])
low_m, high_m = VALUE.get('m', ([], []))
med_main = course_med('m')[0]
kp = lambda b, s: f'<div class=cs-kpi><b>{b}</b><span>{s}</span></div>'
cover = (f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">Analysis</span><span>Dream Menu &middot; The price of the dream menu</span></div>'
         f'<h1>What does it cost, <em>and where is there room?</em></h1>'
         f'<p class="cs-stand">Every menu Dream Menu reads comes with printed prices. This page reads them as a market: what each dish guests name typically costs, '
         f'how far menus disagree, and where the two big cities part company.</p>'
         f'<dl class="cs-meta"><div><dt>The question</dt><dd>What do the dishes guests want cost, and where is a price out of line?</dd></div>'
         f'<div><dt>Evidence</dt><dd>{fmt(n_priced)} printed prices on {N} Scottish menus, {fmt(P["n_all"])} interviews</dd></div>'
         f'<div><dt>Updated</dt><dd>{LAST}</dd></div></dl>'
         f'<div class="cs-kpis">{kp(fmt(n_priced), "printed prices read")}{kp(len(BAND), "dishes with a price band")}'
         + (kp(gbp(med_main), "typical main") if med_main else '') + (kp(f'{CITY[0]["d"]:+.0f}%', f'Edinburgh on {esc(low(CITY[0]["b"]["l"]))}') if CITY else '')
         + kp(f'{end_rows[0][1]:.0f}%', 'of prices end ' + end_rows[0][0].split('(')[1].rstrip(')')) + '</div></div></section>')

brief = '<ul class="mn-brief">'
if lead:
    brief += (f'<li><b>The most wanted main, {esc(low(lead["l"]))}, typically costs {gbp(lead["med"])}.</b> {lead["demand"]:.1f}% of guests name it; '
              f'the middle half of the {lead["n"]} prices read run from {gbp(lead["q1"])} to {gbp(lead["q3"])}.</li>')
brief += (f'<li><b>Mains run from {gbp(cheapest["med"])} to {gbp(dearest["med"])}.</b> {esc(cheapest["l"])} is the cheapest typical main with a price band and '
          f'{esc(low(dearest["l"]))} the dearest.</li>')
if low_m:
    brief += (f'<li><b>Wanted and lower priced:</b> {", ".join(f"{esc(low(b["l"]))} ({gbp(b["med"])})" for b in low_m[:3])}. '
              'Guests name these more than most mains, yet they sit below the middle of the price range.</li>')
if CITY:
    a, z = CITY[0], CITY[-1]
    brief += (f'<li><b>Edinburgh charges {a["d"]:.0f}% more for {esc(low(a["b"]["l"]))}</b> ({gbp(a["e"])} across {a["ne"]} prices, against {gbp(a["g"])} across {a["ng"]} in Glasgow)'
              + (f', and {abs(z["d"]):.0f}% less for {esc(low(z["b"]["l"]))}' if z['d'] < -3 else '') + '.</li>')
if wide:
    brief += (f'<li><b>Menus disagree most on {esc(low(wide[0]["l"]))}:</b> the middle half of prices runs from {gbp(wide[0]["q1"])} to {gbp(wide[0]["q3"])}. '
              f'They agree most on {esc(low(tight[0]["l"]))} ({gbp(tight[0]["q1"])} to {gbp(tight[0]["q3"])}).</li>')
brief += '</ul>'

secs = [('brief', 'In brief'), ('check', 'Price check'), ('ladder', 'The price ladder'), ('demand', 'Demand against price'), ('cities', 'Glasgow and Edinburgh'),
        ('spread', 'Where prices spread'), ('endings', 'How prices end'), ('method', 'How it is built')]
toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
sec = lambda i, n, kick, h2, lede, body: f'<section id="{i}"><p class="cs-kicker">{n:02d} · {kick}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>'
body = (sec('brief', 1, 'In brief', 'What the prices say', f'From {fmt(n_priced)} printed prices on {N} Scottish menus, read to {LAST}.', brief)
        + sec('check', 2, 'Price check', 'Where does your price sit?',
              'Pick a dish, choose the market and type a price. The line shows every price read for that dish, the shaded band the middle half, and the marker yours.', check_html)
        + sec('ladder', 3, 'The price ladder', f'{len(BAND)} dishes, each with its price band',
              f'One row per dish with at least {MIN_LINES} printed prices from {MIN_VENUES} menus. The dark bar is the middle half of prices, the pale bar most prices, the dot the typical price. Switch course, or reorder by demand or by how far menus disagree.',
              ladder_ex
              + sowhat('venues', 'Find your dish and read across. A price inside the dark bar is where most of the market sits; a price above the pale bar needs a reason the guest can see on the plate or the menu.')
              + sowhat('suppliers', 'The dark bar is the room a kitchen has to work in. A product that lets a venue move from the cheaper end of the bar to the dearer end pays for itself in the menu price.'))
        + sec('demand', 4, 'Demand against price', 'What guests want, set against what it costs',
              'Each dot is a dish. The higher it sits, the more guests name it; the further right, the more it typically costs. The dashed lines mark the middle dish on each measure.',
              ''.join(sc_ex)
              + sowhat('venues', 'Dishes in the top left are wanted and sit below the middle on price: they bring guests in without a high ticket. Dishes in the top right are wanted and carry a higher price: the ones to get right and to name on the menu.'))
        + (sec('cities', 5, 'Glasgow and Edinburgh', 'Where the two cities price the same dish differently',
               'The ring is Glasgow and the dot is Edinburgh. The figure on the right is how far the Edinburgh price sits above or below the Glasgow one, in per cent.',
               city_ex + '<h3 class="pr-h3">By course</h3><p class="mn-note">The typical printed price of every dish in the course, tracked or not.</p>' + course_tbl) if city_ex else '')
        + sec('spread', 6, 'Where prices spread', 'Where menus disagree on price, and where they agree',
              'For dishes with at least 12 prices. A wide spread usually means the dish comes in very different sizes or cuts, or that some venues have found guests will pay more.', spread_ex
              + sowhat('venues', 'A wide spread is room to move: guests already meet this dish at very different prices. A narrow spread is a price guests know by heart.'))
        + sec('endings', 7, 'How prices end', 'The pence at the end of the price', 'A small thing that says how a menu wants to be read.', end_ex)
        + sec('method', 8, 'How it is built', 'The method',
              f'<span>Prices are the ones printed on each venue’s own menu on the day it was read (the latest on {LAST}); menus change, and Dream Menu reads them again as the audit grows. '
              f'Only Scottish menus are used here, because the guest panel is Scottish. Each menu line is matched to one of the dishes Dream Menu tracks; a dish gets a price band once it has {MIN_LINES} '
              f'printed prices from {MIN_VENUES} menus. One menu can carry several prices for the same dish (three burgers, four steaks), so the counts are prices, not venues. '
              'Portion sizes, cuts and sharing plates are not adjusted for: steak covers every cut, and a small plate counts the same as a full one. '
              f'City comparisons need {CITY_LINES} prices from {CITY_VENUES} menus in each city and are shown in per cent. Prices under £1 or over £150 are left out. '
              'Oysters are left out of the spread ranking, because some menus price them singly and others by the half dozen. Tasting menus and set menus carry no dish prices and are not in the figures.</span>', ''))

CSS = '''<style>
.mn .mn-brief{font-size:17px;line-height:1.5;padding-left:20px;max-width:72ch}.mn .mn-brief li{margin:0 0 12px}
.mn .mn-sc{width:100%;height:auto;display:block}.mn .sv-ax{font-size:11px;fill:var(--muted)}.mn .sv-lab{font-size:12px;fill:var(--muted)}
.mn .mn-note{font-size:13.5px;color:var(--muted);margin:8px 0 18px}.mn .pr-h3{margin:26px 0 4px;font-size:18px}
.mn .sv-pt{font-size:12px;fill:var(--ink);paint-order:stroke;stroke:var(--card,#fff);stroke-width:3px}
.pl-bar{display:flex;flex-wrap:wrap;gap:10px 18px;justify-content:space-between;margin:4px 0 14px}
.pl-tabs,.pl-sorts{display:flex;flex-wrap:wrap;gap:6px}
.pl-tab,.pl-sort{font:inherit;font-size:13.5px;padding:7px 13px;border-radius:999px;border:1px solid var(--rule,#d9d6cf);background:transparent;color:var(--ink);cursor:pointer;min-height:36px}
.pl-tab small{margin-left:6px;color:var(--muted);font-size:11.5px}
.pl-tab.on,.pl-sort.on{background:var(--ink);color:var(--card,#fff);border-color:var(--ink)}.pl-tab.on small{color:inherit;opacity:.7}
.pl-tab:focus-visible,.pl-sort:focus-visible{outline:2px solid var(--c1);outline-offset:2px}
.pl-h{margin:18px 0 8px;font-size:15px}.pl-wrap.js .pl-h{display:none}.pl-wrap.js .pl-pane[hidden]{display:none}
.pl{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.pl li{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(110px,2.4fr) 62px;gap:12px;align-items:center;font-size:14px}
.pl .l{line-height:1.25;font-weight:600;overflow-wrap:anywhere}.pl .l small{display:block;color:var(--muted);font-size:12px;font-weight:400}
.pl .t{position:relative;height:16px}
.pl .t .w{position:absolute;top:6px;height:4px;border-radius:2px;background:var(--cm)}.pl .t .w.clip{border-radius:2px 0 0 2px;-webkit-mask-image:linear-gradient(90deg,#000 70%,transparent);mask-image:linear-gradient(90deg,#000 70%,transparent)}
.pl li[hidden]{display:none}
.pl .t .q{position:absolute;top:2px;height:12px;border-radius:3px;background:var(--c1)}
.pl .t .m{position:absolute;top:1px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:var(--ink);border:2px solid var(--card,#fff);box-sizing:border-box}
.pl .v{text-align:right;font-variant-numeric:tabular-nums;font-weight:600;font-size:13.5px}
.pl .pl-ax .t{height:14px}.pl .pl-ax em{position:absolute;top:0;transform:translateX(-50%);font-style:normal;font-size:11px;color:var(--muted)}
.pl .pl-ax em:first-child{transform:none}
.pl li.pl-more{display:block}.pl-morebtn{font:inherit;font-size:13.5px;font-weight:600;background:none;border:0;color:var(--c1);cursor:pointer;padding:8px 0;min-height:36px}
@media (max-width:520px){.pl li{grid-template-columns:minmax(0,1fr) 62px;row-gap:5px}.pl .t{grid-column:1/-1;grid-row:2}.pl .pl-ax .l,.pl .pl-ax .v{display:none}.pl .pl-ax .t{grid-row:1}}
.pc{border:1px solid var(--rule,#d9d6cf);border-radius:14px;padding:18px;background:var(--card,transparent)}
.pc-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:12px}
.pc-form label{display:grid;gap:5px;font-size:12.5px;color:var(--muted)}
.pc-form select,.pc-form input{font:inherit;font-size:16px;color:var(--ink);background:transparent;border:1px solid var(--rule,#d9d6cf);border-radius:9px;padding:10px 11px;min-height:44px;width:100%;box-sizing:border-box}
.pc-form select option{color:#111}
.pc-in{position:relative;display:block}.pc-in i{position:absolute;left:11px;top:50%;transform:translateY(-50%);font-style:normal;color:var(--muted)}.pc-in input{padding-left:24px}
.pc-out{margin-top:16px}.pc-wait{color:var(--muted);margin:0;font-size:14.5px}
.pc-say{font-size:19px;line-height:1.35;margin:0 0 4px;font-weight:600}.pc-sub{margin:0 0 14px;color:var(--muted);font-size:14px}
.pc-strip{width:100%;height:auto;display:block}.pc-strip text{font-size:11px;fill:var(--muted)}
.pc-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin:14px 0 0}
.pc-facts div{border-top:2px solid var(--rule,#d9d6cf);padding-top:8px}.pc-facts b{display:block;font-size:18px;font-variant-numeric:tabular-nums}.pc-facts span{font-size:12.5px;color:var(--muted)}
</style>
<script>
document.addEventListener('DOMContentLoaded',function(){
  [].forEach.call(document.querySelectorAll('.pl-wrap'),function(w){w.classList.add('js');
  var panes=[].slice.call(w.querySelectorAll('.pl-pane')),tabs=[].slice.call(w.querySelectorAll('.pl-tab')),sorts=[].slice.call(w.querySelectorAll('.pl-sort')),key='p';
  function clip(ul){var rows=[].slice.call(ul.querySelectorAll('li:not(.pl-ax):not(.pl-more)')),more=ul.querySelector('.pl-more');
    if(rows.length<=14){return}
    if(!more){more=document.createElement('li');more.className='pl-more';more.innerHTML='<button type="button" class="pl-morebtn"></button>';ul.appendChild(more);
      more.firstChild.addEventListener('click',function(){ul.dataset.open=ul.dataset.open?'':'1';clip(ul)})}
    rows.forEach(function(li,i){li.hidden=!ul.dataset.open&&i>=10});
    more.firstChild.textContent=ul.dataset.open?'Show the first 10':'Show all '+rows.length+' dishes';ul.appendChild(more)}
  function order(){panes.forEach(function(p){var ul=p.querySelector('.pl');if(!ul)return;var rows=[].slice.call(ul.querySelectorAll('li:not(.pl-ax):not(.pl-more)'));
    rows.sort(function(a,b){return parseFloat(b.dataset[key])-parseFloat(a.dataset[key])}).forEach(function(li){ul.appendChild(li)});clip(ul)})}
  function show(c){panes.forEach(function(p){p.hidden=p.dataset.course!==c});tabs.forEach(function(t){var on=t.dataset.course===c;t.classList.toggle('on',on);t.setAttribute('aria-pressed',on)})}
  tabs.forEach(function(t){t.addEventListener('click',function(){show(t.dataset.course)})});
  sorts.forEach(function(x){x.addEventListener('click',function(){key=x.dataset.key;sorts.forEach(function(y){var on=y===x;y.classList.toggle('on',on);y.setAttribute('aria-pressed',on)});order()})});
  if(tabs.length)show(tabs[0].dataset.course);order();
  });
});
</script>'''
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
TITLE = 'What does it cost? The price of the dream menu | Dream Menu'
DESC = f'{fmt(n_priced)} printed prices on {N} Scottish menus: what each dish guests want costs, where menus disagree and how Glasgow and Edinburgh differ.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(TITLE)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/analysis/prices', h)
h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/case.css"><script src="/case.js" defer></script>', 1)
h = h.replace('</head>', CSS + '\n</head>', 1)
os.makedirs('analysis', exist_ok=True)
open('analysis/prices.html', 'w', encoding='utf-8').write(h + '<main class="mn pr">\n' + cover + f'<div class="wrap cs-body">{toc}<article class="cs-art">{body}</article></div>\n</main>' + FOOT)
json.dump(dict(prices=n_priced, bands=len(BAND), main=med_main, lead=lead and dict(l=lead['l'], med=lead['med'], q1=lead['q1'], q3=lead['q3'], demand=lead['demand']),
               city=[dict(l=r['b']['l'], c=r['b']['k'], g=r['g'], e=r['e'], d=round(r['d'], 1)) for r in CITY],
               course={k: dict(a=course_med(k)[0], g=course_med(k, 'Glasgow')[0], e=course_med(k, 'Edinburgh')[0]) for k, _, _ in COURSES},
               bands_by={f'{b["k"]}|{b["l"]}': dict(med=b['med'], q1=b['q1'], q3=b['q3'], n=b['n'], v=b['v']) for b in BAND}),
          open('tools/data/prices-summary.json', 'w', encoding='utf-8'), indent=1)
print(f'analysis/prices.html: {n_priced} prices, {len(BAND)} dishes with a band, {len(CITY)} city comparisons')
