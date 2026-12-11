#!/usr/bin/env python3
"""Where to sell it: Scottish venues guests name for dishes that are rising, by supplier range (partners only).

The account finder the trade intelligence firms charge most for, built from data Dream Menu already holds:
which venues guests name (dm-data.js), for which dishes (dm-cat.js, dm-labels.js), and which of those dishes
are worth backing (partner/dish-moves.js: Back / Watch / Review tiers and trend scores; partner/category-data.js:
food groups with a Grow call). Ranges come from tools/ranges.py. Cost flags and the market watch board come from
tools/data/market-watch.json (outside sources, kept beside Dream Menu figures, never mixed in).

Writes partner/sell-data.js (window.DM_SELL, behind sign-in). partner/sell.js draws it twice:
  /analysis "Where to sell it" chapter (top venues per range) and the market watch board in the partner briefing,
  /partner/accounts  the full rep sheet: filter by range and market, mark your own customers, print.

Run after build_venue_pages.py (it writes partner/dish-moves.js) and build_pages.py (partner/category-data.js):
  python3 tools/build_accounts.py
"""
import datetime as dt, json, os, re, unicodedata
from ranges import RANGES, RANGE_OF

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def slugify(s):
    s = re.sub(r'[̀-ͯ]', '', unicodedata.normalize('NFKD', str(s)).lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


D, C, L = load('dm-data.js', 'DM'), load('dm-cat.js', 'DMC'), load('dm-labels.js', 'DML')
# the audited dishes per venue, the same list the venue page and /map show (written by build_venue_pages.py)
VD = load('venue-dishes.js', 'DM_VD') if os.path.exists('venue-dishes.js') else {}
MV = load('partner/dish-moves.js', 'DM_DISHMOVES')
CATS = load('partner/category-data.js', 'DM_CATS')
P = load('partner-data.js', 'DM_PARTNER')
W = json.load(open('tools/data/market-watch.json', encoding='utf-8'))
ST = json.load(open('tools/data/venue-status.json', encoding='utf-8')) if os.path.exists('tools/data/venue-status.json') else None
OA = load('other-awards.js', 'DM_OA')['v']
STOP = {'the', 'restaurant', 'kitchen', 'house', 'cafe', 'glasgow', 'edinburgh', 'london', 'grill', 'and', 'with', 'street', 'road'}
MIN_M = D['meta']['thresholds'].get('min_public_mentions', 2)

# weights: a Back dish counts in full, a Watch dish half, a dish in a Grow food group (not itself scored) a third,
# each scaled by its trend score where it has one. Review dishes are listed as "watch out", not scored.
WT = {'Back': 1.0, 'Watch': 0.5}
GROW = {r['l'] for r in CATS['rows'] if r['call'] == 'Grow'}
FALL = {r['l'] for r in CATS['rows'] if r['call'] in ('Trim', 'Defend')}


def best(slug):
    """The strongest course entry for a dish: Back before Watch before Review, then score."""
    es = [e for e in MV['d'].get(slug) or [] if e.get('tier')]
    order = {'Back': 0, 'Watch': 1, 'Review': 2}
    return sorted(es, key=lambda e: (order[e['tier']], -e['score']))[0] if es else None


def market(v):
    if v['c'] == 'Glasgow':
        return 'Glasgow'
    if v['c'] == 'Edinburgh':
        return 'Edinburgh'
    return 'Rest of Scotland'


rows = []
for n, v in enumerate(D['venues']):
    if v.get('na') != 'Scotland' or (v.get('m') or 0) < MIN_M or not v.get('c') or v.get('y') == 'area':
        continue
    sell, risk = {}, []
    for ci, k in C['v'].get(str(n)) or []:
        ent = L.get(C['c'][ci]) or [C['c'][ci]]
        lab, grp = ent[0], (ent[1] if len(ent) > 1 else '')
        rng = RANGE_OF.get(grp)
        if not rng:
            continue
        slug = slugify(lab)
        e = best(slug)
        if e and e['tier'] in WT:
            w = WT[e['tier']] * e['score'] / 10
            sig = dict(d=lab, s=slug, k=k, t=e['tier'], sc=e['score'], mv=e['move'], cl=bool(e['sig']), co=e['course'])
        elif grp in GROW and not (e and e['tier'] == 'Review'):
            w = 0.33 * 0.6
            sig = dict(d=lab, s=slug if slug in MV['d'] else '', k=k, t='Grow', g=grp)
        else:
            if (e and e['tier'] == 'Review' and e['sig'] and e['move'] < 0) or (grp in FALL and not e):
                risk.append(dict(d=lab, k=k, mv=e['move'] if e else None, g=grp, r=rng))
            continue
        b = sell.setdefault(rng, dict(x=0.0, s=[]))
        b['x'] += k * w
        b['s'].append(sig)
    if not sell:
        continue
    for b in sell.values():
        b['x'] = round(b['x'], 2)
        b['s'].sort(key=lambda s: (-(s['k'] * (WT.get(s['t'], 0.2) * (s.get('sc') or 6) / 10)), s['d']))
    aw = D['aw'].get(v['i'])
    o = (ST or {}).get('v', {}).get(v['i']) or {}
    lic = o.get('lic') or {}
    st = {k: x for k, x in dict(s=o.get('s'), r=o.get('r'), d=o.get('d'), cap=lic.get('cap'), lg=lic.get('g'), ch=lic.get('ch')).items() if x}
    # guest quotes that name the venue, the same rule as the public venue page (build_venue_pages.py)
    _keys = [w for w in re.findall(r"[a-z0-9']+", slugify(v['n']).replace('-', ' ')) if len(w) >= 4 and w not in STOP]
    qs = [t for c_, t in (v.get('q') or []) if _keys and any(k in slugify(t).replace('-', ' ') for k in _keys)][:2]
    rows.append(dict(la=v.get('la'), lo=v.get('lo'), cu=((VD.get(v['i']) or [['']])[0][0]), q=qs,
                     n=v['n'], p=re.sub(r'-x$', '', v['i']), mk=market(v), c=v.get('tw') or v['c'], ad=v.get('ad') or '',
                     m=v['m'], g=v.get('g') or v['m'], aw=(aw['a'][0] if aw and aw.get('a') else (OA[v['i']][0][0] if OA.get(v['i']) else '')), st=st, ch=v.get('y') == 'chain',
                     r=sell, w=sorted(risk, key=lambda r: -r['k'])[:2]))
rows.sort(key=lambda r: -sum(b['x'] for b in r['r'].values()))
# 6 Dec 2026: account score and tier on every row (Tier A the top 25, B the next 50), shared by the rep sheet and the playbook
for _i, _r in enumerate(rows):
    _r['sc'] = round(sum(b['x'] for b in _r['r'].values()), 2)
    _r['tier'] = 'A' if _i < 25 else 'B' if _i < 75 else 'C'

# ---------------------------------------------------------------- market watch: outside finding, Dream Menu reading, what to do
TR = P['trends']
gp = lambda k, l: next(g for g in TR[k]['groups'] if g['c'] == l)
sc_v = [v for v in D['venues'] if v.get('na') == 'Scotland']
sc_m = sum(v.get('m') or 0 for v in sc_v) or 1
city_m = sum(v.get('m') or 0 for v in sc_v if v['c'] in ('Glasgow', 'Edinburgh'))
AU = load('menu-audit-public.js', 'DM_AUDIT')
main_p = next((x for x in AU.get('prices') or [] if x['course'] == 'Main'), None)
DR = load('drinks-new.js', 'DM_DRINKS')
nolo = re.search(r'([\d.]+)% answer the alcoholic drink question with something alcohol-free', ' '.join(DR.get('find') or []))
binned = dict(P['extra']['bin']).get('Small plates', 0)
aw_n = sum(1 for r in rows if r['aw'])
vs, fm, ck, bc = gp('d', 'Vegetables and salad'), gp('p', 'Fruit and meringue'), gp('a', 'Cocktails'), gp('a', 'Beer and cider')
sea_s, sea_m, pot = gp('s', 'Shellfish and squid'), gp('m', 'Fish'), gp('d', 'Potatoes and fries')
pc = lambda x: f'{x:.1f}%'
DMR = {
    'churn': (f"Guests name {sum(1 for v in sc_v if (v.get('m') or 0) >= MIN_M):,} Scottish venues two or more times; {len(rows)} are named for dishes worth backing and make up the rep sheet."
              + (f" On the food hygiene register, {ST['n_new']} named venues registered in the last year and {ST['n_check']} of the {ST['n_exact']} with a full address could not be found: some have closed, others trade under another name. "
                 f"{sum(1 for l in ST['leads'] if l['d'])} restaurants, cafés and bars in Scotland's cities registered in the last 12 months and are not yet inspected, "
                 f"and {sum(1 for l in ST['leads'] if not l['d']):,} more await a first inspection in London and other UK cities." if ST else '')),
    'cities': f"Glasgow and Edinburgh hold {100 * city_m / sc_m:.0f}% of Scottish venue mentions: the two places Dream Menu can read in depth.",
    'costs': f"Shellfish and squid are {pc(sea_s['pct'])} of dream starters and fish {pc(sea_m['pct'])} of mains; potatoes and fries are {pc(pot['pct'])} of sides.",
    'value': (f"The median main on the menus of the {AU['n']} most-named venues is £{main_p['median']:.2f} (middle half £{main_p['lo']:.2f} to £{main_p['hi']:.2f})."
              if main_p else 'The menu audit has too few priced mains to compare yet.'),
    'lighter': f"Vegetable and salad sides moved from {pc(vs['early'])} to {pc(vs['late'])} of answers and fruit desserts from {pc(fm['early'])} to {pc(fm['late'])}; {100 * binned / P.get('n_sheet', P['n_all']):.1f}% of guests want small plates binned.",
    'drinks': (f"On the original drinks question, cocktails fell from {pc(ck['early'])} to {pc(ck['late'])} of alcoholic picks{', a clear move' if ck['sig'] else ''}; beer and cider rose from {pc(bc['early'])} to {pc(bc['late'])}."
               + (f" {nolo.group(1)}% now answer the alcoholic drink question with something alcohol-free." if nolo else '')),
}
watch = [dict(w, dm=DMR[w['id']]) for w in W['watch']]

out = dict(built=dt.date.today().isoformat(), last=P['last'], n=P['n_all'], outside=W['updated'],
           ranges=[dict(r=r, cost=sorted({f"{g}: {W['cost'][g]['level'].lower()}" for g in gs if g in W['cost']})) for r, gs in RANGES],
           cost=W['cost'], watch=watch, v=rows,
           status=(dict(extract=ST['extract'], lic=ST.get('lic'), n_new=ST['n_new'], n_check=ST['n_check'], ir_named=ST['ir_named'], ir_all=ST['ir_all']) if ST else None),
           leads=(ST['leads'] if ST else []),
           how=('A venue\'s score in a range adds up the times guests name it for dishes in that range, '
                'weighted by each dish\'s call: Back counts in full and Watch half, scaled by the trend score; a dish in a food group to grow counts a fifth. '
                'It shows proven demand at the venue, not who supplies it today.'))
open('partner/sell-data.js', 'w', encoding='utf-8').write(
    '/* Generated by tools/build_accounts.py. Partner only (behind sign-in). */\nwindow.DM_SELL='
    + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
by_mk = {m: sum(1 for r in rows if r['mk'] == m) for m in ('Glasgow', 'Edinburgh', 'Rest of Scotland')}
print('partner/sell-data.js:', len(rows), 'venues', by_mk, '| watch', len(watch), '| top', [r['n'] for r in rows[:5]])

# ---------------------------------------------------------------- /partner/accounts: the full rep sheet (behind sign-in)
import html as _html
E_ = lambda x: _html.escape(str(x), quote=True)
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
T = 'Rep sheet: venues to call | Dream Menu'
DESC = 'Partner rep sheet: Scottish venues guests name for rising dishes, by supplier range.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{E_(T)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E_(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E_(T), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/partner/accounts', h)
h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/pages.css">\n<link rel="stylesheet" href="/dmviz.css">\n<link rel="stylesheet" href="/partner/rep.css">', 1)
h = h.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n</head>', 1)
LAST_H = dt.date.fromisoformat(P['last']).strftime('%-d %B %Y')
_tA = sum(1 for r in rows if r['tier'] == 'A')
_kp = [(len(rows), 'venues scored'), (_tA, 'Tier A accounts'), (by_mk['Glasgow'], 'in Glasgow'), (by_mk['Edinburgh'], 'in Edinburgh'),
       (len(ST['leads']) if ST else 0, 'new openings'), (sum(1 for r in rows if r['w']), 'to protect'), (sum(1 for r in rows if r['aw']), 'with an award or listing')]
# ---------------------------------------------------------------- the guide (8 Dec 2026, Gordon: "include a guide for the rep sheet: tiering etc")
_top = rows[0]
_sig = sorted(((s_, rng) for rng, b in _top['r'].items() for s_ in b['s']), key=lambda t: -(t[0]['k'] * WT.get(t[0]['t'], .2) * (t[0].get('sc') or 6) / 10))[:3]
def _contrib(s_):
    w = WT.get(s_['t'], 0.2) * ((s_.get('sc') or 6) / 10 if s_['t'] in WT else 1)
    return s_['k'] * (WT[s_['t']] * s_['sc'] / 10 if s_['t'] in WT else 0.33 * 0.6)
_ex = ''.join(f'<li>{E_(s_["d"])} ({E_(rng.lower())}): named {s_["k"]} time{"s" if s_["k"] != 1 else ""}, '
              + (f'a {s_["t"]} dish at {s_["sc"]:.1f}/10, so {s_["k"]} × {WT[s_["t"]]:g} × {s_["sc"] / 10:.2f} = <b>{_contrib(s_):.2f}</b>' if s_['t'] in WT
                 else f'in a food group to grow, so {s_["k"]} × 0.2 = <b>{_contrib(s_):.2f}</b>') + '</li>' for s_, rng in _sig)
_cut = lambda i: rows[min(i, len(rows) - 1)]['sc']
_nB, _nC = sum(1 for r in rows if r['tier'] == 'B'), sum(1 for r in rows if r['tier'] == 'C')
GUIDE = f"""<section class="rp-guide" id="guide">
<h2 class="rp-h" style="margin-top:40px">How the rep sheet works</h2>
<p class="rp-sub">Who is on it, how the score and the tiers are worked out, and how to read every part of the page.</p>
<div class="rg-grid">
<article class="rg-card"><h3>Who is on the sheet</h3>
<p>Every Scottish venue that guests name at least {MIN_M} times, and name for at least one dish in a supplier range that is worth backing. That is <b>{len(rows)}</b> venues today: {by_mk["Glasgow"]} in Glasgow, {by_mk["Edinburgh"]} in Edinburgh and {by_mk["Rest of Scotland"]} elsewhere. A venue named only for dishes that are falling is left off; its falling dishes show as &ldquo;Watch out&rdquo; on venues that are on the sheet.</p></article>
<article class="rg-card"><h3>The demand score</h3>
<p>Each time guests name a venue for a dish counts towards the range that dish belongs to, weighted by the dish&rsquo;s call:</p>
<ul><li><b>Back</b> counts in full, scaled by its score out of 10.</li><li><b>Watch</b> counts half, scaled the same way.</li><li><b>Grow</b>: a dish in a food group called to grow, but not scored itself, counts a fifth.</li><li><b>Review</b>: falling dishes add nothing and show as &ldquo;Watch out&rdquo;.</li></ul>
<p>A venue&rsquo;s score is its range scores added together. It measures proven demand at the venue, not who supplies it today.</p></article>
<article class="rg-card rg-ex"><h3>Worked example: {E_(_top["n"])}</h3>
<p>Number 1 on the sheet, with a score of <b>{_top["sc"]:.2f}</b>. Its three biggest contributions:</p><ul>{_ex}</ul>
<p class="rg-mut">Every other dish it is named for adds a little more, and the ranges are summed into one score.</p></article>
</div>
<h3 class="rg-h">The tiers</h3>
<p class="rp-sub">Every venue is ranked by score across all ranges. The tiers are cut by rank, so they always hold the same number of venues and move as the data does.</p>
<div class="rg-tiers">
<div class="rg-tier"><b class="rp-tier tA">A</b><div><h4>Tier A: the top 25</h4><p>Scores from {_top["sc"]:.2f} down to {_cut(24):.2f}. The venues with the deepest proven demand for dishes to back. Suggested: a named owner, a visit or a call this quarter, opening with the dish on the card.</p></div></div>
<div class="rg-tier"><b class="rp-tier tB">B</b><div><h4>Tier B: the next {_nB}</h4><p>Scores from {_cut(25):.2f} down to {_cut(74):.2f}. Strong in one range or steady across several. Suggested: a call with a sample or a tasting offer, and the cross-sell range from the matrix.</p></div></div>
<div class="rg-tier"><b class="rp-tier tC">C</b><div><h4>Tier C: the other {_nC}</h4><p>Scores below {_cut(74):.2f}. Named less often or for fewer dishes to back, so each figure rests on fewer guests. Suggested: email or a visit when nearby; watch for a move up at the Monday refresh.</p></div></div>
</div>
<h3 class="rg-h">The dish calls</h3>
<p class="rp-sub">The calls come from the dish scores in State of the Menu, rechecked every Monday. Each dish is scored out of 100 and shown out of 10.</p>
<div class="rg-calls">
<div><b class="rg-call back">Back</b><p>Clearly rising in a significance test, or a score of 60 or more.</p></div>
<div><b class="rg-call watch">Watch</b><p>A score of 45 to 59, or not clearly moving.</p></div>
<div><b class="rg-call grow">Grow</b><p>Not scored on its own, but in a food group State of the Menu says to grow.</p></div>
<div><b class="rg-call review">Review</b><p>Clearly falling, or a low score and moving down. Shown as &ldquo;Watch out&rdquo;, never scored.</p></div>
</div>
<p class="rg-mut">The score: demand (the dish&rsquo;s share of its course) 30%, momentum (its move between late 2025 and now) 35%, strength of evidence 15%, and room to enter (how much guests tie the dish to one venue) 20%, less 10 points when guests also want it binned.</p>
<h3 class="rg-h">Reading the page</h3>
<div class="rg-grid">
<article class="rg-card"><h3>An account card</h3><ul>
<li><b>Tier badge, city, cuisine</b> and how many guests name the venue.</li>
<li><b>Yellow strip:</b> an award or listing, where it has one.</li>
<li><b>Open with:</b> the range and dish to lead with, how often guests name it there, and its call and score.</li>
<li><b>The coloured bar:</b> how the venue&rsquo;s demand splits across ranges.</li>
<li><b>Play:</b> the sales play that fits (the account playbook explains each).</li>
<li><b>Watch out:</b> dishes guests name there that are falling: bring the replacement.</li>
<li><b>Account detail:</b> the rank and score, every range and dish, guest quotes, the venue page and Google Maps.</li></ul></article>
<article class="rg-card"><h3>Status labels</h3><ul>
<li><b>Hygiene: pass</b> or <b>improvement required</b>: the latest Food Standards Agency result.</li>
<li><b>New this year</b> and <b>new licence holder</b>: a new owner or operator is a reason to call.</li>
<li><b>Capacity</b> (Glasgow only): licensed capacity, a rough guide to account size.</li>
<li><b>Check it still trades:</b> no match on the hygiene register, usually closed or renamed.</li></ul></article>
<article class="rg-card"><h3>The map and the matrix</h3><ul>
<li><b>Map:</b> a bigger dot means more demand in the range you picked. Dark is Tier A, gold Tier B, grey Tier C, and a ring marks your own customers.</li>
<li><b>Matrix:</b> the top 20 accounts in your selection against every range. A filled cell is a range guests name the venue for, with the dish; a stronger colour means deeper demand.</li>
<li><b>Cross-sell:</b> a venue strong in one range and empty in the next is the second conversation.</li></ul></article>
<article class="rg-card"><h3>Filters and your customers</h3><ul>
<li>Filter by <b>range</b> (the cards at the top), <b>market</b>, <b>tier</b> and <b>owner</b>, and switch between cards and a table.</li>
<li>Tick <b>Already our customer</b> in an account&rsquo;s detail, or <b>Ours</b> on a card. &ldquo;Not yet ours&rdquo; then lists the prospects, and the map rings your customers.</li>
<li>Ticks stay in this browser only; nothing is sent to Dream Menu.</li>
<li><b>Print this list</b> prints the current selection.</li></ul></article>
</div>
<h3 class="rg-h">New openings, refresh and limits</h3>
<ul class="rg-list">
<li><b>New openings to call</b> are restaurants, cafés and bars in Glasgow, Edinburgh, Aberdeen and Dundee that registered in the last 12 months and are not yet inspected, plus the newest still awaiting a first inspection in London and 14 other UK cities (those registers give no registration date, so they are ordered newest record first). They are not scored, since guests have not named them yet; call them before their supplier list is set.</li>
<li><b>The sheet refreshes every Monday</b> with new interviews and rechecked dish calls, so venues can change tier.</li>
<li><b>Read the score as demand, not supply.</b> It says where guests go for dishes worth backing, not who supplies the venue.</li>
<li><b>Small numbers move.</b> A Tier C venue named by two or three guests can rise or fall on a handful of interviews.</li>
<li><b>Partner only.</b> Please don&rsquo;t share outside your organisation.</li>
</ul>
</section>"""
BODY = f'''<main class="pg">
<section class="rp-hero"><div class="wrap">
<p class="eyebrow">Partners · The rep sheet</p>
<h1>Every venue to call, <em>and why</em></h1>
<p class="lede">The Scottish venues guests name for dishes in supplier ranges, scored by proven demand and tiered for the sales team. Pick a range and a market, find each venue on the map, see where its demand sits, and open any account for the dish to lead with, the play and what guests say.</p>
<div class="rp-kpis">{"".join(f'<div class="rp-kpi"><b>{v:,}</b><span>{E_(l)}</span></div>' for v, l in _kp)}</div>
<p class="rp-act acct-noprint"><a class="pri" href="/partner/playbook">The account playbook</a><a href="#new-openings">New openings</a><a href="#guide">How it works</a><button type="button" onclick="window.print()">Print this list</button><a href="/quarterly#sell-sec">Venues to call in State of the Menu</a></p>
</div></section>
<section><div class="wrap">
<div class="rp-key" id="key">
<div class="rk-col"><p class="rk-h">The tiers</p>
<p><b class="rp-tier tA">A</b><span><b>Tier A</b>: the 25 venues with the most proven demand for dishes to back. Call these first.</span></p>
<p><b class="rp-tier tB">B</b><span><b>Tier B</b>: the next 50. Strong in one range, or steady across several.</span></p>
<p><b class="rp-tier tC">C</b><span><b>Tier C</b>: the other {_nC}. Named less often, so the figures rest on fewer guests.</span></p></div>
<div class="rk-col"><p class="rk-h">The dish calls</p>
<p><b class="rg-call back">Back</b><span>Rising, or scored 6 out of 10 or more: lead with it.</span></p>
<p><b class="rg-call watch">Watch</b><span>Steady, or scored 4.5 to 5.9: worth offering.</span></p>
<p><b class="rg-call grow">Grow</b><span>In a food group State of the Menu says to grow.</span></p>
<p><b class="rg-call review">Review</b><span>Falling: shown as &ldquo;Watch out&rdquo;, bring the replacement.</span></p></div>
<div class="rk-col rk-score"><p class="rk-h">The score</p>
<p>How often guests name the venue for dishes worth backing, weighted by each dish&rsquo;s call. Tiers rank every venue by that score: it shows demand at the venue, not who supplies it.</p>
<p><a href="#guide">How the score and the tiers work &rarr;</a></p></div>
</div>
<h2 class="rp-h" style="margin-top:28px">Choose a range</h2><p class="rp-sub">Each card is a supplier range: how many venues guests name for it, the strongest three and the cost watch. Tap one to filter everything below.</p>
<div class="rp-rcs acct-noprint" id="rep-ranges"></div>
<p class="pg-src" id="acct-print-h"></p>
<div id="rep-app" style="margin-top:26px"></div>
<div class="acct-noprint">
<div id="new-openings" style="margin-top:40px;scroll-margin-top:90px"><div id="acct-leads"></div></div>
{GUIDE}
<p class="pg-src">Source: Dream Menu, {P["n_all"]:,} interviews to {LAST_H}; {len(rows)} Scottish venues. Calls (Back, Watch, Grow) come from the dish scores in State of the Menu and are rechecked at every Monday refresh. Tier A is the top 25 venues by demand score across all ranges, Tier B the next 50. Status: Food Standards Agency food hygiene register and Glasgow City Council licensed premises data, both Open Government Licence. Partner only: please do not share outside your organisation.</p>
</div>
</div></section>
</main>'''
open('partner/accounts.html', 'w', encoding='utf-8').write(h + BODY + FOOT.replace('</body>', '<script src="/dmviz.js"></script><script src="/partner/sell-data.js"></script><script src="/partner/play-data.js"></script><script src="/partner/sell.js"></script><script src="/partner/rep.js"></script>\n</body>', 1))
print('partner/accounts.html written')

# the account playbook reads partner/sell-data.js, so it is rebuilt with it (6 Dec 2026)
import subprocess, sys as _sys
subprocess.run([_sys.executable, os.path.join('tools', 'build_playbook.py')], check=False)
