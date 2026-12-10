#!/usr/bin/env python3
"""Account playbook for partners (partner only, behind sign-in): /partner/playbook.

Turns the rep sheet (partner/sell-data.js, tools/build_accounts.py) into a plan for each part of the sponsor:
account tiers, six sales plays with named target venues and a talk track built on Dream Menu evidence, new openings
to prospect, accounts to protect, and recommendations for sales reps, sales leadership, category and buying,
marketing, strategy and the development chefs, with a 90-day plan and the measures to track.

Every figure is read live: partner/sell-data.js, partner-data.js, menu-audit-public.js, tools/data/menu-audit.json,
tools/data/menu-pairs.json and tools/data/openings.json. Partner only, so moves that pass the test are named here.
Run after build_accounts.py:  python3 tools/build_playbook.py
"""
import collections, datetime as dt, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from cs_kit import Ex, hbar, stack, cols, sowhat, esc, num
import pb_lens


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


S, P = load('partner/sell-data.js', 'DM_SELL'), load('partner-data.js', 'DM_PARTNER')
AU = load('menu-audit-public.js', 'DM_AUDIT')
MA = json.load(open('tools/data/menu-audit.json', encoding='utf-8'))
MP = json.load(open('tools/data/menu-pairs.json', encoding='utf-8'))
OPJ = json.load(open('tools/data/openings.json', encoding='utf-8'))
T = P['trends']
LAST_H = dt.date.fromisoformat(P['last']).strftime('%-d %B %Y')
fmt = lambda n: f'{n:,}'
pct1 = lambda x: f'{x:.1f}%'
_and_ = lambda xs: xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
pts = lambda x: ('+' if x > 0 else '−') + f'{abs(x):.1f} pts'
SRC = f'Dream Menu, {fmt(P["n_all"])} interviews to {LAST_H}; rep sheet of {len(S["v"])} Scottish venues'
ex = Ex()

lab = lambda x: x.get('l') or x['c']
def item(k, l):
    for x in (T[k].get('all') or []) + T[k]['cats'] + T[k]['groups']:
        if lab(x) == l:
            return x
    return None
aurow = {(r['course'], r['l']): r for r in AU['rows']}
menus = lambda c, l: (aurow.get((c, l)) or {}).get('menus')
tie = MP.get('venue_tie') or {}
mv = {(m['l'], m['course']): m for m in P['movers']}
LK = P['look']

# ---------------------------------------------------------------- accounts, tiers and plays
V = S['v']
score = lambda r: sum(b['x'] for b in r['r'].values())
V = sorted(V, key=lambda r: -score(r))
for i, r in enumerate(V):
    r['score'] = round(score(r), 1)
    r['tier'] = 'A' if i < 25 else 'B' if i < 75 else 'C'
TIER_N = collections.Counter(r['tier'] for r in V)
MK = ['Glasgow', 'Edinburgh', 'Rest of Scotland']
by_mt = {m: collections.Counter(r['tier'] for r in V if r['mk'] == m) for m in MK}

def awd(a, n=64):
    a = re.sub(r'\s*\([^)]*$', '', a or '')
    return a if len(a) <= n else a[:n].rsplit(' ', 1)[0] + '...'


def vlink(r):
    return f'<a href="/venue/{esc(r["p"])}">{esc(r["n"])}</a>' if os.path.exists(f'venue/{r["p"]}.html') else esc(r['n'])

def status(r):
    st = r.get('st') or {}
    bits = []
    if st.get('s') == 'new':
        bits.append('new this year')
    if st.get('s') == 'check':
        bits.append('check it is trading')
    if st.get('r') and st['r'] != 'Pass':
        bits.append(st['r'].lower())
    if st.get('cap'):
        bits.append(f'capacity {st["cap"]}')
    return ', '.join(bits)

PLAYS = [
    dict(id='seafood', name='Shellfish and seafood starters', rng='Fish and seafood'),
    dict(id='grill', name='The grill: steak, chips and the pudding after', rng='Meat and poultry'),
    dict(id='dessert', name='The dessert programme', rng=('Bakery, desserts and puddings', 'Dairy, cheese and frozen')),
    dict(id='world', name='Pasta, noodles and the curry house', rng='World foods, pasta and rice'),
    dict(id='sides', name='Sides that sell: chips, greens, mac and cheese', rng='Potatoes, vegetables and salad'),
    dict(id='bar', name='The bar: lager, whisky and the alcohol-free line', rng='Beer, wine and spirits'),
]
def play_rows(p):
    rs = p['rng'] if isinstance(p['rng'], tuple) else (p['rng'],)
    out = []
    for r in V:
        x = sum(r['r'][k]['x'] for k in rs if k in r['r'])
        if x > 0:
            sig = sorted([s for k in rs if k in r['r'] for s in r['r'][k]['s']], key=lambda s: -s['k'])
            out.append((x, r, sig))
    return sorted(out, key=lambda t: -t[0])

def play_table(rows, n=12):
    head = ['#', 'Venue', 'Market', 'Tier', 'Open with', 'Also', 'Status']
    body = []
    for i, (x, r, sig) in enumerate(rows[:n]):
        lead = sig[0]
        also = ', '.join(dict.fromkeys(s['d'] for s in sig[1:3]))
        body.append([str(i + 1), vlink(r) + (f'<br><small>{esc(awd(r["aw"]))}</small>' if r['aw'] else ''), esc(r['mk']), r['tier'],
                     f'{esc(lead["d"])} <small>(named {lead["k"]}&times;)</small>', esc(also), esc(status(r))])
    th = ''.join(f'<th>{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in b) + '</tr>' for b in body)
    return f'<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

PR = {p['id']: play_rows(p) for p in PLAYS}

# ---------------------------------------------------------------- dessert gap venues from the menus we read
id2row = {r['p']: r for r in V}
dgap = []
for v in MA['venues']:
    des = [d for d in v['dishes'] if d['course'] == 'p']
    if not des:
        continue
    have = {d['dish'] for d in des}
    miss = [x for x in ('Tiramisu', 'Sticky toffee pudding', 'Cheesecake') if x not in have]
    if miss:
        r = id2row.get(re.sub(r'-x$', '', v['id']))
        dgap.append((v, des, miss, r))
dgap.sort(key=lambda t: -(t[3]['m'] if t[3] else 0))
no_des = [v for v in MA['venues'] if not any(d['course'] == 'p' for d in v['dishes'])]

N_DES = len(MA['venues']) - len(no_des)

# ---------------------------------------------------------------- the evidence each play stands on (live)
sc, sea_s = item('s', 'Scallops'), next(g for g in T['s']['groups'] if g['c'] == 'Shellfish and squid')
oy = next((r for r in MP.get('trade', []) if r['l'] == 'Oysters'), None)
stk, chips, stp_i = item('m', 'Steak'), item('d', 'Chips and fries'), item('p', 'Sticky toffee pudding')
pairs = (MP.get('pairs') or {}).get('mp', {}).get('dish', {}).get('pairs', [])
stp = next((p for p in pairs if p['a'] == 'Steak' and p['b'] == 'Sticky toffee pudding'), None)
mac_pair = next((p for p in (MP.get('pairs') or {}).get('md', {}).get('dish', {}).get('pairs', []) if p['a'] == 'Steak' and p['b'] == 'Mac and cheese'), None)
tir, chs = item('p', 'Tiramisu'), item('p', 'Cheesecake')
cnt = {r['course']: r for r in AU['prices']}
pasta, noodle, curry = item('m', 'Pasta'), item('m', 'Noodles and ramen'), item('m', 'Curry')
mac, crisp, greens = item('d', 'Mac and cheese'), item('d', 'Crispy potatoes'), item('d', 'Green vegetables')
vs_g = next(g for g in T['d']['groups'] if g['c'] == 'Vegetables and salad')
ck = next(g for g in T['a']['groups'] if g['c'] == 'Cocktails')
sp = next(g for g in T['a']['groups'] if g['c'] == 'Spirits')
whisky, lager = mv.get(('Whisky', 'Alcoholic drink')), mv.get(('Lager and beer', 'Alcoholic drink'))
nolo = next((g for g in T['k']['groups'] if g['c'] == 'No and low alcohol'), None)
fries_mv = mv.get(('Chips and fries', 'Side'))
COST = S['cost']
costline = lambda *ks: '; '.join(f'{k} {COST[k]["level"].lower()} ({esc(COST[k]["who"])}, {esc(COST[k]["date"])})' for k in ks if k in COST)

EVID = {
    'seafood': dict(
        why=f'Shellfish and squid are {pct1(sea_s["pct"])} of every dream starter, and scallops ({pct1(sc["pct"])}) are the most-named starter across every interview, yet scallops are on only {pct1(menus("Starter", "Scallops"))} of the menus we read. '
            + (f'The trade picks oysters for {pct1(oy["trade"])} of starters, other guests for {pct1(oy["others"])}: oysters are a chef&rsquo;s dish, scallops and prawns are the guest&rsquo;s. ' if oy else '')
            + f'Guests name a venue for {pct1(tie["s"]["p"])} of their starters, the highest of any course, so a good seafood starter builds a venue&rsquo;s name.',
        talk='&ldquo;Scallops are the starter guests name most in all {n} interviews, and they remember where they had them: half of dream starters come with a venue. You already sell seafood here; let&rsquo;s make one starter the one they name, at a portion spec that holds your margin while seafood prices climb.&rdquo;'.format(n=fmt(P['n_all'])),
        sell='Scallops, prawns and langoustines, crab and mussels; portion-controlled and frozen-at-sea specs where price matters.',
        cost=costline('Shellfish and squid')),
    'grill': dict(
        why=f'Steak is {pct1(stk["pct"])} of dream mains, the biggest dish on any course after chips, and on {pct1(menus("Main", "Steak"))} of menus. '
            + (f'Steak guests finish on sticky toffee pudding {pct1(stp["within"])} of the time against {pct1(stp["base"])} of all guests who named both courses' if stp else '')
            + (f', and pick mac and cheese as their side {mac_pair["lift"]:.1f} times as often as chance' if mac_pair else '') + '. The grill sells three courses, not one.',
        talk='&ldquo;Your steak guests are the most predictable on the menu: they want proper chips, often mac and cheese, and a sticky toffee pudding to finish. Let&rsquo;s price the whole plate, steak to pudding, and lock in chip supply before potatoes tighten.&rdquo;',
        sell='Steak cuts and sharing steaks, triple-cooked and skin-on chips, mac and cheese, sticky toffee pudding, steak sauces.',
        cost=costline('Potatoes and fries', 'Chicken')),
    'dessert': dict(
        why=f'Menus list {cnt["Dessert"]["count"]:.1f} desserts on average against {cnt["Main"]["count"]:.1f} mains. Tiramisu ({pct1(tir["pct"])}) and sticky toffee pudding ({pct1(stp_i["pct"])}) lead dream desserts, '
            f'yet each is on only {pct1(menus("Dessert", "Tiramisu"))} of dessert lists, and cheesecake ({pct1(chs["pct"])}) on {pct1(menus("Dessert", "Cheesecake"))}. Only {pct1(tie["p"]["p"])} of dream desserts come with a venue named: no one owns the course.',
        talk=f'&ldquo;{("Every one of the " + str(N_DES) + " dessert lists we could read is") if len(dgap) == N_DES else (str(len(dgap)) + " of the " + str(N_DES) + " dessert lists we could read are")} missing at least one of the three desserts guests want most. Add one, name it, photograph it and put it online: it is the cheapest way to be the place guests remember for pudding, and it needs no pastry chef.&rdquo;',
        sell='Ready-to-finish tiramisu, sticky toffee pudding and baked cheesecake; ice cream and gelato; a cheese board for the venues that want one.',
        cost=costline('Tiramisu and creamy desserts', 'Cheesecake', 'Ice cream and frozen')),
    'world': dict(
        why=f'Counted as one dish, pasta is {pct1(pasta["pct"])} of dream mains, second only to steak; noodles and ramen {pct1(noodle["pct"])} and curry {pct1(curry["pct"])}. '
            f'Noodles are on only {pct1(menus("Main", "Noodles and ramen"))} of menus and curry on {pct1(menus("Main", "Curry"))}: two of the biggest gaps on the main course. '
            'The trade under-picks pasta and curry against other guests, so chefs underrate them.',
        talk='&ldquo;One good pasta and one noodle bowl cover one dream main in six. Noodles are on fewer than one menu in ten. A noodle bowl is a quick, high-margin main that guests already ask for.&rdquo;',
        sell='Fresh and dried pasta, sauces, noodles and ramen bases, curry pastes and Asian store-cupboard lines.',
        cost=''),
    'sides': dict(
        why=f'Chips and fries are {pct1(chips["pct"])} of dream sides and on {pct1(menus("Side", "Chips and fries"))} of menus. Mac and cheese ({pct1(mac["pct"])}) is on only {pct1(menus("Side", "Mac and cheese"))} and crispy potatoes ({pct1(crisp["pct"])}) on {pct1(menus("Side", "Crispy potatoes"))}. '
            f'Vegetable and salad sides moved from {pct1(vs_g["early"])} to {pct1(vs_g["late"])} of answers, a clear move'
            + (f', while skinny fries fell {pts(fries_mv["move"])}' if fries_mv else '') + ': guests want better chips and more greens, not more fries.',
        talk='&ldquo;Guests are trading skinny fries for proper chips, greens and mac and cheese. Swap the fries for a triple-cooked chip and add one side guests ask for that your menu is missing.&rdquo;',
        sell='Triple-cooked and crispy potatoes, mac and cheese, seasonal greens, salad leaves.',
        cost=costline('Potatoes and fries')),
    'bar': dict(
        why=f'On the original drink question, cocktails fell from {pct1(ck["early"])} to {pct1(ck["late"])} of alcoholic picks while spirits rose from {pct1(sp["early"])} to {pct1(sp["late"])}'
            + (f'; whisky gained {pts(whisky["move"])}' if whisky else '') + (f' and lager {pts(lager["move"])}' if lager else '') + '. '
            + (f'No and low alcohol drinks are {pct1(nolo["pct"])} of soft drink picks.' if nolo else ''),
        talk='&ldquo;Your guests are moving from the cocktail list to a dram, a good lager or an alcohol-free serve. Make the whisky shelf and the draught list as considered as the cocktails, and give the alcohol-free line a proper place.&rdquo;',
        sell='Scotch whisky range, lager and craft beer, alcohol-free beers and spirits, mixers.',
        cost=''),
}

# ---------------------------------------------------------------- openings and accounts to protect
leads = sorted([l for l in S['leads'] if l['d']], key=lambda l: l['d'], reverse=True)   # dated: Scotland
uk_n = sum(1 for l in S['leads'] if not l['d'])
lead_mk = collections.Counter(l['mk'] for l in leads)
months = collections.Counter(l['d'][:7] for l in leads)
mlist = sorted(months)[-12:]
prot = sorted([r for r in V if r['w']], key=lambda r: -r['m'])

# ---------------------------------------------------------------- exhibits
e_tiers = ex('Where the accounts are: tier by market',
             'Scottish venues on the rep sheet, by market and account tier. Tier A is the top 25 by demand score, Tier B the next 50, Tier C the rest.',
             stack([(m, f'{sum(by_mt[m].values())} venues', [(f'Tier {t}', by_mt[m][t], k) for t, k in (('A', 'k1'), ('B', 'k2'), ('C', 'k0'))]) for m in MK],
                   [('Tier A', 'k1'), ('Tier B', 'k2'), ('Tier C', 'k0')]), SRC,
             data=(['Market', 'Tier A', 'Tier B', 'Tier C'], [[m, by_mt[m]['A'], by_mt[m]['B'], by_mt[m]['C']] for m in MK]))
rng_rows = []
for p in PLAYS:
    rows = PR[p['id']]
    rng_rows.append((p['name'], sum(x for x, _, _ in rows), f'{len(rows)} venues'))
e_pools = ex('Where the demand pools: the six plays',
             'Total demand score of the venues in each play: the times guests name them for dishes in the range, weighted by whether each dish is worth backing.',
             hbar(sorted(rng_rows, key=lambda r: -r[1]), on=None, dec=1), SRC,
             data=(['Play', 'Demand score', 'Venues'], [[r[0], f'{r[1]:.1f}', r[2]] for r in rng_rows]))
top_rows = []
for r in V[:20]:
    lead_r = max(r['r'].items(), key=lambda kv: kv[1]['x'])
    top_rows.append([str(V.index(r) + 1), vlink(r) + (f'<br><small>{esc(awd(r["aw"]))}</small>' if r['aw'] else ''), esc(r['mk']), f'{r["score"]:.1f}',
                     esc(lead_r[0]), f'{esc(lead_r[1]["s"][0]["d"])} <small>(named {lead_r[1]["s"][0]["k"]}&times;)</small>',
                     esc(', '.join(k for k in sorted(r['r'], key=lambda k: -r['r'][k]['x'])[1:3])), esc(status(r))])
th = ''.join(f'<th>{h}</th>' for h in ['#', 'Venue', 'Market', 'Score', 'Lead range', 'Open with', 'Next ranges', 'Status'])
top_table = f'<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr>{th}</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in b) + '</tr>' for b in top_rows) + '</tbody></table></div>'
e_open = ex(f'{len(leads)} new venues registered in the last year and not yet inspected',
            'Restaurants, cafés and bars in Scotland\'s cities newly on the food hygiene register, by month registered.',
            cols([(dt.date.fromisoformat(m + '-01').strftime('%b %y'), months[m]) for m in mlist], on=tuple(dt.date.fromisoformat(m + '-01').strftime('%b %y') for m in mlist[-3:])),
            f'Food Standards Agency food hygiene register, extract {S["status"]["extract"]}' if S.get('status') else 'Food Standards Agency food hygiene register',
            data=(['Month', 'New venues'], [[m, months[m]] for m in mlist]))
_sites, _seen = [], {}
for l in [l for l in leads if l['t'] == 'Restaurant or café']:   # one row per address: a campus of outlets is one account
    key = (l['a'], l['pc'])
    if key in _seen:
        _seen[key]['k'] += 1
        continue
    _seen[key] = dict(l, k=1)
    _sites.append(_seen[key])
lead_tbl = ''.join(f'<tr><td>{esc(l["n"])}{f" <small>and {l[chr(107)] - 1} more outlets here</small>" if l["k"] > 1 else ""}</td><td>{esc(l["t"])}</td><td>{esc(l["a"])}, {esc(l["pc"])}</td><td>{esc(l["mk"])}</td><td>{dt.date.fromisoformat(l["d"]).strftime("%-d %b %Y")}</td></tr>'
                   for l in _sites[:12])
lead_table = f'<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>Venue</th><th>Type</th><th>Address</th><th>Market</th><th>Registered</th></tr></thead><tbody>{lead_tbl}</tbody></table></div>'
prot_tbl = ''.join(f'<tr><td>{vlink(r)}</td><td>{esc(r["mk"])}</td><td>{r["tier"]}</td><td>{esc(", ".join(w["d"] + ((f" (skinny fries {pts(w['mv'])})" if w["d"] == "Chips and fries" else f" ({pts(w['mv'])})") if w.get("mv") is not None else " (falling food group)") for w in r["w"]))}</td>'
                   f'<td>{esc(r["r"][max(r["r"], key=lambda k: r["r"][k]["x"])]["s"][0]["d"])}</td></tr>' for r in prot[:12])
prot_table = f'<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>Venue</th><th>Market</th><th>Tier</th><th>Named for, now falling</th><th>Its strongest dish to lead with</th></tr></thead><tbody>{prot_tbl}</tbody></table></div>'
dg_tbl = ''.join(f'<tr><td>{vlink(r) if r else esc(v["name"])}</td><td>{esc(v["city"])}</td><td>{len(des)}</td><td>{esc(", ".join(miss))}</td><td>{(r["tier"] if r else "")}</td></tr>' for v, des, miss, r in dgap[:14])
dg_table = f'<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>Venue</th><th>City</th><th>Desserts listed</th><th>Missing</th><th>Tier</th></tr></thead><tbody>{dg_tbl}</tbody></table></div>'
LKp = dict(LK['pressures'])
sup = dict(LK['supplier'])
rising = sum(v for k, v in sup.items() if k.startswith('Rising'))
sup_n = sum(sup.values())

# ---------------------------------------------------------------- plays chapter
def play_card(p, i):
    rows, e = PR[p['id']], EVID[p['id']]
    mk = collections.Counter(r['mk'] for _, r, _ in rows)
    extra = ''
    if p['id'] == 'dessert':
        extra = (f'<h4 class="pb-h4">Menus we read that miss the desserts guests want</h4><p class="pb-p">{("Every one of the " + str(N_DES) + " venues whose dessert list we could read is") if len(dgap) == N_DES else (str(len(dgap)) + " of the " + str(N_DES) + " venues whose dessert list we could read are")} missing at least one of tiramisu, sticky toffee pudding and cheesecake. '
                 f'A fit by cuisine is the rep&rsquo;s call: a curry house may want a kulfi before a tiramisu. {len(no_des)} more had no dessert list we could find online: ask to see it.</p>{dg_table}')
    return (f'<div class="pb-play" id="play-{p["id"]}"><p class="pb-n">Play {i}</p><h3>{esc(p["name"])}</h3>'
            f'<p class="pb-meta">{len(rows)} venues: {mk["Glasgow"]} in Glasgow, {mk["Edinburgh"]} in Edinburgh, {mk["Rest of Scotland"]} elsewhere in Scotland. '
            f'<a href="/partner/accounts?range={esc(p["rng"] if isinstance(p["rng"], str) else p["rng"][0])}">Full list on the rep sheet</a></p>'
            f'<div class="pb-grid"><div><b>Why it sells</b><p>{e["why"]}</p></div><div><b>What to sell</b><p>{e["sell"]}</p>'
            + (f'<b>Cost watch</b><p>{e["cost"]}</p>' if e['cost'] else '') + f'</div></div>'
            f'<div class="pb-talk"><b>Talk track</b><p>{e["talk"]}</p></div>'
            + pb_lens.note(pb_lens.PLAY_LENS.get(p['id']), 'Use it as the opening line of the conversation.') +
            f'<h4 class="pb-h4">Venues to call first</h4>{play_table(rows)}{extra}</div>')
plays_html = ''.join(play_card(p, i + 1) for i, p in enumerate(PLAYS))

# ---------------------------------------------------------------- stakeholders
OBJ = [
    ('&ldquo;We already have a dessert.&rdquo;', f'The average list has {cnt["Dessert"]["count"]:.1f}; guests spread their dream desserts over seven dishes. The question is whether it is one guests name: only {pct1(tie["p"]["p"])} of dream desserts come with a venue.'),
    ('&ldquo;Seafood is too expensive right now.&rdquo;', f'Shellfish is the one category guests name most at the start of the meal ({pct1(sea_s["pct"])} of starters). Protect it with spec and portion, not by taking it off.'),
    ('&ldquo;Our chef knows what guests want.&rdquo;', f'The trade and guests disagree on a handful of dishes: chips and fries are {pct1(next(r["others"] for r in MP["trade"] if r["l"] == "Chips and fries"))} of other guests&rsquo; sides against {pct1(next(r["trade"] for r in MP["trade"] if r["l"] == "Chips and fries"))} of the trade&rsquo;s. Test on guests.'),
    ('&ldquo;We are cutting the menu, not adding to it.&rdquo;', f'Good: {AU["n"]} menus show which lines carry demand. Cut the crowded lines ({", ".join(r["l"].lower() for r in AU["rows"] if r["read"] == "Crowded")}) and keep the expected dishes.'),
    ('&ldquo;Cocktails are our margin.&rdquo;', f'They still lead, but fell from {pct1(ck["early"])} to {pct1(ck["late"])} of drink picks. A whisky and a lager worth naming hold the guest who has stopped ordering the second cocktail.'),
]
obj_tbl = '<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>What the operator says</th><th>What the data says</th></tr></thead><tbody>' + ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in OBJ) + '</tbody></table></div>'

def who(title, sub, items):
    return f'<div class="pb-who"><h3>{title}</h3><p class="pb-meta">{sub}</p><ol>' + ''.join(f'<li><b>{h}</b> {t}</li>' for h, t in items) + '</ol></div>'

reps = who('Sales reps and telesales', 'Field reps, telesales and account managers', [
    ('Work one play a week.', 'Each play has a target list, a talk track and the dish to open with. Start with Tier A in your patch, then Tier B.'),
    ('Open with the dish the venue is named for.', 'Every row on the rep sheet gives the dish guests name at that venue and how often. It is proof the venue sells it, and the easiest way into the range behind it.'),
    ('Sell the plate, not the line.', 'Steak sells chips, mac and cheese and a pudding; a seafood starter sells the bread and butter with it. Quote the pairing figures in the grill play.'),
    ('Lead with cost answers where prices are rising.', 'Seafood, dairy desserts and potatoes are on the cost watch. Bring the spec that protects the margin before the operator raises the price.'),
    ('Tick your own customers on the rep sheet.', 'It filters to prospects and stays in your browser only. Use the &ldquo;watch out&rdquo; column before each visit.'),
])
lead = who('Sales leadership', 'Regional and national sales managers', [
    ('Set cadence by tier.', f'Tier A ({TIER_N["A"]} venues): a visit every two weeks. Tier B ({TIER_N["B"]}): a call or visit every month. Tier C ({TIER_N["C"]}): a quarterly email with the State of the Menu.'),
    ('Split territory by demand, not postcode count.', f'{sum(by_mt["Glasgow"].values())} of {len(V)} venues on the rep sheet are in Glasgow and {sum(by_mt["Edinburgh"].values())} in Edinburgh. Edinburgh&rsquo;s Tier A: {_and_([r["n"] for r in V if r["tier"] == "A" and r["mk"] == "Edinburgh"])}. Give each a named rep.'),
    ('Give the openings list an owner.', f'{len(leads)} venues registered in the last year are not yet inspected. One telesales owner, a call inside 30 days of registration.'),
    ('Review the protect list monthly.', f'{len(prot)} venues on the rep sheet are named for dishes that are falling. These are retention calls: offer the replacement before a competitor does.'),
    ('Measure plays, not just revenue.', 'Track how many calls use a play and the range lines won per Tier A account. The measures are at the end of this playbook.'),
])
cat = who('Category and buying', 'Category managers, buyers and supply planning', [
    ('Deepen the seafood starter range.', f'Shellfish and squid are {pct1(sea_s["pct"])} of dream starters. Hold scallops, prawns and langoustines and mussels through the winter, with a lower-cost spec alongside each.'),
    ('Build a dessert range for short lists.', 'Ready-to-finish tiramisu, sticky toffee pudding and cheesecake answer the biggest gap on the menu. Dairy costs are rising, so quote a spec that uses less.'),
    ('Shift potato mix from skinny fries to proper chips.', (f'Skinny fries fell {pts(fries_mv["move"])}; ' if fries_mv else '') + 'triple-cooked and crispy potatoes, mac and cheese and greens are where sides are going. Potatoes are tight for 2026/27: secure volume early.'),
    ('Rebalance the bar.', f'Spirits rose from {pct1(sp["early"])} to {pct1(sp["late"])} of alcoholic picks, whisky and lager clearly. Widen whisky and lager; keep cocktail ingredients but do not grow them. Grow alcohol-free.'),
    ('Add noodles and soup.', f'Noodles are on {pct1(menus("Main", "Noodles and ramen"))} of menus against {pct1(noodle["pct"])} of dream mains; soup is {__import__("starter_rank").since_april(P)} ({pct1(next(x for x in P["trends"]["s"]["cats"] if (x.get("l") or x["c"]) == "Soup")["late"])}). Both are simple to stock.'),
])
mkt = who('Marketing and partnerships', 'Brand, trade marketing and customer events', [
    ('Put the sponsorship to work.', 'State of the Menu is published every quarter. Send it to every Tier A and B account with the rep&rsquo;s name on it.'),
    ('Run a &ldquo;famous dessert&rdquo; campaign.', 'Back five accounts to make one dessert their own: photography, a social post and a window sticker. Report the venues guests name for dessert next quarter.'),
    ('Use the Popular Venue stickers as a door-opener.', 'Venues guests name are proud of it. A branded sticker is a reason to visit a prospect.'),
    ('Ask the panel a question.', 'Up to two commissioned questions a quarter. Suggested for Q1 2027: what guests would pay for a better dessert, and which drinks they would swap a cocktail for.'),
])
strat = who('Strategy and leadership', 'Directors, commercial strategy and finance', [
    ('Grow in the two cities.', f'Glasgow and Edinburgh hold most of the demand Dream Menu can read and are holding up while towns shrink (NIQ). Weight new-business targets to them.'),
    ('Win openings, protect the named.', f'Britain lost 977 licensed venues in the year to September 2026, but 2,191 opened in the third quarter alone (NIQ). Each opening is an account to win in its first 90 days; the venues guests name are the safer accounts to grow.'),
    ('Sell value, not discount.', f'{rising} of {sup_n} operators in the Look Ahead survey see supplier prices rising and {LKp.get("Food input costs", 0)} of {LK["n"]} name food input costs as a pressure. A supplier wins by showing which lines carry demand, so cuts fall elsewhere.'),
    ('Build a category story the market cannot copy.', f'Desserts, seafood starters and the bar shift are three demand stories backed by {fmt(P["n_all"])} interviews and {AU["n"]} menus. Own them in trade press and at customer events.'),
])
chefs = who('Development chefs and menu support', 'Customer development chefs and menu engineering', [
    ('Offer a one-hour menu check.', 'Run the account&rsquo;s menu against the gap list: what guests want that the menu misses, what is listed that few guests dream of.'),
    ('Write the three dishes of the moment.', 'A named soup, a seafood starter and a famous dessert, each with a spec, a price point and a photo, for reps to leave behind.'),
    ('Keep proper dishes, smaller.', 'Guests want small plates binned but appetites are getting lighter: half portions of real dishes, greens and fruit desserts.'),
])

# ---------------------------------------------------------------- plan and measures
plan = [('Weeks 1 to 2', 'Brief the sales team on the six plays; load Tier A into the CRM; give the openings list an owner.', 'Sales leadership'),
        ('Weeks 3 to 6', 'Visit every Tier A venue with its play; call the 30 newest openings; first menu checks by the development chefs.', 'Reps, telesales, chefs'),
        ('Weeks 3 to 6', 'Range review: seafood starter specs, a dessert range for short lists, potato mix, whisky, lager and alcohol-free.', 'Category and buying'),
        ('Weeks 7 to 10', 'Tier B calls; the &ldquo;famous dessert&rdquo; campaign with five accounts; send the Q4 State of the Menu to every account.', 'Reps, marketing'),
        ('Weeks 11 to 12', 'Review the measures; set two commissioned questions for Q1 2027 by 14 January; refresh tiers from the new data.', 'Leadership, Dream Menu')]
plan_tbl = '<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>When</th><th>What</th><th>Who</th></tr></thead><tbody>' + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in plan) + '</tbody></table></div>'
kpis = [('Tier A coverage', f'Share of the {TIER_N["A"]} Tier A venues visited with a play', 'Every one in 90 days'),
        ('Range lines per Tier A account', 'Number of the six play ranges each Tier A account buys', 'Set a baseline in weeks 1 to 2, then raise it'),
        ('Openings converted', 'New venues that open an account within 90 days of registering', 'Set from the first month'),
        ('Dessert lines placed', 'Accounts adding tiramisu, sticky toffee pudding or cheesecake', 'Track against the dessert gap list'),
        ('Protect list retained', f'Of the {len(prot)} venues named for falling dishes, accounts kept and switched', 'Review monthly'),
        ('Named venues won', 'Accounts that move from prospect to customer on the rep sheet', 'Report each quarter')]
kpi_tbl = '<div class="cs-table-wrap"><table class="cs-table pb-t"><thead><tr><th>Measure</th><th>How to count it</th><th>Target</th></tr></thead><tbody>' + ''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a, b, c in kpis) + '</tbody></table></div>'

# ---------------------------------------------------------------- the page
secs = [('summary', 'In brief'), ('tiers', 'Who to call'), ('plays', 'Six sales plays'), ('openings', 'New openings'), ('protect', 'Accounts to protect'),
        ('stakeholders', 'Recommendations by team'), ('objections', 'Handling objections'), ('plan', 'The first 90 days'), ('measures', 'What to measure'), ('method', 'How it is built')]
toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
sec = lambda i, n, kick, h2, lede, body: f'<section id="{i}"><p class="cs-kicker">{n:02d} · {kick}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>'
msgs = [
    (str(TIER_N['A']), 'Tier A accounts', 'Start with the venues guests name most', f'{TIER_N["A"]} venues carry the most proven demand for supplier ranges: steak houses, seafood restaurants and the best-known names in both cities.'),
    ('6', 'sales plays', 'Each with a list, a reason and a line to open with', 'Seafood starters, the grill, the dessert programme, pasta and noodles, sides, and the bar.'),
    (str(len(leads)), 'new venues to prospect', 'Win openings in their first 90 days', f'{lead_mk["Glasgow"]} in Glasgow and {lead_mk["Edinburgh"]} in Edinburgh registered in the last year and are not yet inspected.'),
    (str(len(prot)), 'accounts to protect', 'Retention calls before a competitor makes them', 'Venues guests name for dishes that are falling: offer the replacement first.'),
]
msgs_html = ''.join(f'<li><span class="n">{esc(n)}<small>{esc(u)}</small></span><h3>{h}</h3><p>{t}</p></li>' for n, u, h, t in msgs)
summary = (f'<section id="summary"><p class="cs-kicker">01 · In brief</p><h2>Sell what guests already name</h2>'
           f'<div class="cs-answer"><small>In one sentence</small><p>Dream Menu shows which Scottish venues guests name and for which dishes; A supplier wins by calling those venues with the dish they are already known for, '
           f'then selling the plate around it, while the dessert list, the seafood starter and the bar shift give every rep a reason to call this quarter.</p></div><ul class="cs-msgs">{msgs_html}</ul></section>')
body = (summary
        + sec('tiers', 2, 'Who to call', 'The accounts with the most proven demand',
              f'Every Scottish venue guests name at least twice and for a dish worth backing: {len(V)} venues, scored by how often guests name them for dishes in supplier ranges.',
              f'{e_tiers}{e_pools}<h3 class="pb-h3">The top 20 accounts</h3><p class="pb-p">Ranked by demand score across all ranges. The lead range is where the venue is strongest; open with the dish guests name there.</p>{top_table}'
              + sowhat('sales leadership', 'Tier A is short enough for every venue to have a named rep and a plan. Check the status column: a venue marked &ldquo;check it is trading&rdquo; may have closed or renamed.'))
        + sec('plays', 3, 'Six sales plays', 'A reason to call, a dish to open with, a range to sell',
              'Each play turns a Dream Menu finding into a call: why it sells, what to sell, the cost watch, a talk track and the venues to call first.', plays_html)
        + sec('openings', 4, 'New openings', 'Win the venues before their supplier list sets',
              f'{len(leads)} restaurants, cafés and bars in Scotland\'s cities registered on the food hygiene register in the last year and are not yet inspected, and {uk_n:,} more await a first inspection in London and other UK cities.',
              f'{e_open}<h3 class="pb-h3">The newest restaurants and cafés</h3>{lead_table}<p class="pb-p">The full list, with bars and pubs, is on the <a href="/partner/accounts#new-openings">rep sheet</a>.</p>'
              + sowhat('telesales', 'Call within 30 days of registration. Lead with the opening menu: the dishes guests dream of in that city, and the gaps on menus nearby.'))
        + sec('protect', 5, 'Accounts to protect', 'Venues named for dishes that are falling',
              f'{len(prot)} venues on the rep sheet are named for a dish that is falling clearly or sits in a food group that is shrinking. These are the accounts a competitor could take with a menu refresh.',
              f'{prot_table}' + sowhat('account managers', 'Bring the replacement before the menu changes: proper chips for skinny fries, a lighter dessert for a heavy chocolate one, a whisky or lager serve for a cocktail that is no longer moving.'))
        + sec('stakeholders', 6, 'Recommendations by team', 'What each team can do with this',
              'The same evidence, put to work by six teams.', f'<div class="pb-whos">{reps}{lead}{cat}{mkt}{strat}{chefs}</div>')
        + sec('objections', 7, 'Handling objections', 'What the operator says, and what the data says',
              'The five objections reps will hear most, with the Dream Menu figure that answers each.', obj_tbl)
        + sec('plan', 8, 'The first 90 days', 'A plan for the rest of the partnership term', 'Built to finish before the Q1 2027 review.', plan_tbl)
        + sec('measures', 9, 'What to measure', 'Six measures that show the plays are working',
              'Set baselines in the first fortnight from the partner&rsquo;s own sales data; Dream Menu refreshes the venue lists every Monday.', kpi_tbl)
        + sec('method', 10, 'How it is built', 'Proven demand, not who supplies it today',
              'Read every list as where guests say the dish is good, not as a picture of anyone&rsquo;s current supply.',
              f'<div class="prose"><p>{esc(S["how"])} Tiers rank venues by the total across ranges. Plays group ranges into the six conversations above. '
              f'The dessert gap list compares each venue&rsquo;s published dessert list, read in November 2026, with the three desserts guests name most. New openings come from the Food Standards Agency food hygiene register; status lines add the latest hygiene result and, for Glasgow, licensed capacity. '
              f'Cost watch lines are outside sources, named where they appear. Source: {SRC}; {AU["n"]} published menus; {LK["n"]} operators in the 2026 Look Ahead survey.</p>'
              f'<p>Confidential: licensed to the partner for internal use under the partnership terms. Please do not share outside your organisation. <a href="/partner/accounts">Rep sheet</a> · <a href="/quarterly">State of the Menu</a></p></div>'))

cover = (f'<div class="cs-strip"><div class="wrap"><b>Confidential.</b> Licensed to Dream Menu partners for internal sales, buying, marketing and strategic use under the partnership terms. Data to {LAST_H}; venue lists refresh every Monday. <a href="/logout">Sign out</a></div></div>'
         f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">Partner</span><span>Dream Menu · Account playbook for partners</span></div>'
         f'<h1>Who to call, <em>and what to say</em></h1><p class="cs-stand">Target venues, six sales plays and recommendations for every team at a supplier or wholesaler, built from {fmt(P["n_all"])} Dream Menu interviews, {AU["n"]} published menus and the food hygiene register.</p>'
         f'<dl class="cs-meta"><div><dt>Written for</dt><dd>Sales, category, marketing, strategy and development chefs</dd></div><div><dt>The question</dt><dd>Which venues should a supplier call this quarter, and with what?</dd></div>'
         f'<div><dt>Evidence</dt><dd>{len(V)} venues scored, {len(leads)} openings, {AU["n"]} menus</dd></div><div><dt>Updated</dt><dd>{dt.date.today().strftime("%-d %B %Y")}</dd></div></dl>'
         f'<div class="cs-kpis"><div class=cs-kpi><b>{len(V)}</b><span>venues scored</span></div><div class=cs-kpi><b>{TIER_N["A"]}</b><span>Tier A accounts</span></div><div class=cs-kpi><b>6</b><span>sales plays</span></div>'
         f'<div class=cs-kpi><b>{len(leads)}</b><span>openings to prospect</span></div><div class=cs-kpi><b>{len(prot)}</b><span>accounts to protect</span></div></div>'
         f'<div class="cs-actions"><a class="cs-btn" href="/partner/accounts">Open the rep sheet</a><a class="cs-btn" href="/quarterly#partner">State of the Menu, for partners</a></div></div></section>')

CSS = '''<style>
.pb .pb-play{border:1px solid var(--rule);border-top:4px solid var(--gold);border-radius:6px 6px 12px 12px;padding:18px 20px 8px;margin:0 0 28px;background:var(--card)}
.pb .pb-play h3{font:800 22px/1.2 var(--display);margin:2px 0 6px}
.pb .pb-n{font:700 11px/1 var(--display);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:0}
.pb .pb-meta{font-size:14px;color:var(--muted);margin:0 0 12px}
.pb .pb-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:6px 24px}
.pb .pb-grid b,.pb .pb-talk b{display:block;font:700 11px/1.3 var(--display);letter-spacing:.12em;text-transform:uppercase;margin:6px 0 4px}
.pb .pb-grid p{margin:0 0 8px;font-size:15px;line-height:1.5}
.pb .pb-talk{background:var(--hl);border-radius:10px;padding:12px 16px;margin:8px 0 6px}.pb .pb-talk p{margin:0;font-size:15.5px;line-height:1.5;font-style:italic}
.pb .pb-h3{font:800 20px/1.2 var(--display);margin:30px 0 6px}.pb .pb-h4{font-size:15px;margin:18px 0 6px}
.pb .pb-p{font-size:15px;line-height:1.55;max-width:70ch}
.pb .pb-t{font-size:14px}.pb .pb-t td{vertical-align:top}.pb .pb-t small{color:var(--muted)}
.pb .pb-whos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:18px}
.pb .pb-who{border:1px solid var(--rule);border-radius:10px;padding:16px 18px;background:var(--card)}
.pb .pb-who h3{font:800 19px/1.2 var(--display);margin:0 0 2px}.pb .pb-who ol{margin:8px 0 0;padding-left:20px;font-size:14.5px;line-height:1.5}.pb .pb-who li{margin:0 0 8px}
@media(max-width:600px){.pb .pb-play{padding:14px 12px 4px}.pb .pb-t{font-size:13px}}
</style>'''

TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
TITLE = 'Account playbook for partners: who to call and what to say | Dream Menu'
DESC = 'Partner only: target venues, six sales plays and recommendations for every team at a supplier or wholesaler.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(TITLE)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/partner/playbook', h)
h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/case.css"><script src="/case.js" defer></script>', 1)
h = h.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n' + CSS + '\n</head>', 1)
open('partner/playbook.html', 'w', encoding='utf-8').write(h + '<main class="pb">\n' + cover + f'<div class="wrap cs-body">{toc}<article class="cs-art">{body}</article></div>\n</main>' + FOOT)
print('partner/playbook.html:', len(V), 'venues, tiers', dict(TIER_N), '| plays', {p['id']: len(PR[p['id']]) for p in PLAYS}, '| openings', len(leads), '| protect', len(prot), '| dessert gaps', len(dgap))

# the plays for the rep sheet (partner/rep.js): each range's play, talk track, what to sell and cost watch
_pd = {}
for p in PLAYS:
    for rg in (p['rng'] if isinstance(p['rng'], tuple) else (p['rng'],)):
        e = EVID[p['id']]
        _pd[rg] = dict(id=p['id'], name=p['name'], talk=e['talk'], sell=e['sell'], cost=re.sub('<[^>]+>', '', e['cost']), why=re.sub('<[^>]+>', '', e['why']), lens=pb_lens.plain(pb_lens.PLAY_LENS.get(p['id'])))
open('partner/play-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_playbook.py. Partner only (behind sign-in). */\nwindow.DM_PLAYS='
                                                          + json.dumps(dict(ranges=_pd, tiers=dict(TIER_N), leads=len(leads), protect=len(prot)), ensure_ascii=False, separators=(',', ':')) + ';\n')
print('partner/play-data.js:', len(_pd), 'ranges')
