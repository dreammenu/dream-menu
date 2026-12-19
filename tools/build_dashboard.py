#!/usr/bin/env python3
"""Partner dashboard (/partner/dashboard), 18 Dec 2026.

Gordon: "Yes and do all of this" (one partner dashboard). The partner tools sit on several pages; this is the one screen
to open first: pick a role, get three moves for the quarter with the figure behind each and the evidence one tap away,
then every tool in one grid. Nothing here is new analysis: each card reads a figure another builder already produced.

Reads   tools/data/menus-summary.json, prices-summary.json, components-rollup.json, partner/dish-moves.js, partner-data.js, dm-data.js
Writes  partner/dashboard.html   partners only (the /partner/ folder is behind middleware.js)
Run after build_menus, build_prices, build_components and build_venue_pages:  python3 tools/build_dashboard.py
"""
import html, json, os, re, datetime as dt

esc = lambda t: html.escape(str(t), quote=True)


def load(fn, var=None):
    s = open(fn, encoding='utf-8').read()
    i = re.search(r'window\.' + var + r'\s*=\s*', s).end() if var else s.index('{')
    return json.JSONDecoder().raw_decode(s[i:])[0]


MS = json.load(open('tools/data/menus-summary.json', encoding='utf-8'))
PS = json.load(open('tools/data/prices-summary.json', encoding='utf-8'))
CR = json.load(open('tools/data/components-rollup.json', encoding='utf-8'))
MV = load('partner/dish-moves.js', 'DM_DISHMOVES')
P = load('partner-data.js', 'DM_PARTNER')
DM = load('dm-data.js')
N_ALL, N_VEN = P['n_all'], len(DM['venues'])
LAST = dt.date.fromisoformat(MV['meta']['last']).strftime('%-d %B %Y')
gbp = lambda v: f'£{v:.2f}'
low = lambda t: ' '.join(w if (w.isupper() and len(w) > 1) else w.lower() for w in t.split(' '))
name = lambda slug: slug.replace('-', ' ').capitalize()

FOOD = ('Starter', 'Main', 'Side', 'Dessert')
moves = sorted([(k, x) for k, v in MV['d'].items() for x in v if x.get('sig') and x['course'] in FOOD], key=lambda r: -r[1]['move'])
up = moves[0] if moves and moves[0][1]['move'] > 0 else None
down = moves[-1] if moves and moves[-1][1]['move'] < 0 else None
gap, lead = MS.get('top_gap'), PS.get('lead')
W = CR['whole_menu']['main']   # v141: what dishes are built on, not the kitchen basics
FRY = dict(CR['courses']['d']['methods']).get('deep-fry', 0)
ing_moves = sorted([(k, m) for k, c in CR['courses'].items() for m in c['movers'] if m[3] < 0.01], key=lambda r: r[1][3])
CN = {'s': 'starters', 'm': 'mains', 'd': 'sides', 'p': 'desserts'}
cm = PS.get('course', {}).get('m') or {}
edi = 100 * (cm['e'] / cm['g'] - 1) if cm.get('e') and cm.get('g') else None


def card(n, do, fig, cap, why, href, go='See the evidence'):
    return (f'<article class="dbc"><span class="dbc-n">Move {n}</span><h3>{do}</h3><div class="dbc-fig"><b>{fig}</b><span>{cap}</span></div>'
            f'<p>{why}</p><a class="dbc-go" href="{href}">{go}<span aria-hidden="true"> &rarr;</span></a></article>')


ROLES = []
# ---- venue or chef
v = []
if gap:
    v.append(card(1, f'Put {esc(low(gap["l"]))} on the {gap["c"].lower()} menu', f'{gap["d"]:.1f}%', f'of guests name it; {gap["m"]:.1f}% of menus list it',
                  'It is the widest gap between what guests ask for and what menus offer. Adding it meets demand few rivals serve.', '/analysis/menus#gaps'))
if lead:
    v.append(card(2, f'Check your {esc(low(lead["l"]))} price', gbp(lead['med']), f'typical price; the middle half charge {gbp(lead["q1"])} to {gbp(lead["q3"])}',
                  f'{esc(lead["l"])} is the most wanted main ({lead["demand"]:.1f}% of guests). Type your price into the price check to see where it sits.', '/analysis/prices#check', 'Run the price check'))
if up:
    k, x = up
    v.append(card(3, f'Make room for {esc(low(name(k)))}', f'{x["early"]:.1f}% to {x["late"]:.1f}%', f'of guests name it as their {x["course"].lower()}',
                  'It is the largest rise among the food courses this year that passes a test against chance.', f'/trends/{k}', 'See the trend'))
ROLES.append(('venue', 'Venue or chef', 'What to change on the menu this quarter.', v))
# ---- supplier
s = []
s.append(card(1, f'Open calls with the {MS["gaps"]} opportunity dishes', MS['gaps'], f'dishes guests want that fewer than one menu in four lists',
              (f'Led by {esc(low(gap["l"]))}. ' if gap else '') + 'A venue can add these without competing with every menu in town, which makes them the easiest range conversation to start.',
              '/analysis/menus#gaps'))
s.append(card(2, f'Lead with {esc(W[0][0])}, {esc(W[1][0])} and {esc(W[2][0])}', f'{W[0][1]:.0f}%', f'of guests chose a dish built on {esc(W[0][0])}',
              'A short list of ingredients sits at the heart of most of what guests want. Quality and price on these reach further than any single dish.', '/analysis/ingredients#whole'))
s.append(card(3, 'Back the fryer lines for sides', f'{FRY:.0f}%', 'of the sides guests chose are usually deep-fried',
              'No other course leans on one piece of kit this much. Frying oil, coatings and frozen potato lines follow the sides.', '/analysis/ingredients#kitchen'))
ROLES.append(('supplier', 'Supplier or brand', 'Where the demand is, and what to lead with.', s))
# ---- investor or developer
i = []
if edi is not None:
    i.append(card(1, 'Price for the city, not the country', f'{edi:+.0f}%', f'Edinburgh mains against Glasgow ({gbp(cm["e"])} and {gbp(cm["g"])})',
                  'The same dish carries a different price in each city. A concept that works at Glasgow prices is not the same business in Edinburgh.', '/analysis/prices#cities'))
i.append(card(2, 'Back concepts that fill a gap', f'{MS["no_dessert"]} of {MS["n"]}', 'Scottish menus read publish no desserts at all',
              f'{MS["gaps"]} dishes guests want sit on few menus, and dessert is where menus fall shortest.', '/analysis/menus#brief'))
i.append(card(3, 'Read the scale before the story', f'{N_ALL:,}', f'interviews, {N_VEN:,} venues named',
              'Every figure on the site comes from the interviews and the menus read. The trust page shows the sample, the tests and the limits.', '/analysis/trust', 'See how far to trust it'))
ROLES.append(('investor', 'Investor or developer', 'Where the evidence points for capital and sites.', i))

tabs = ''.join(f'<button type="button" class="db-tab" data-role="{k}" aria-pressed="false">{esc(t)}</button>' for k, t, _, _ in ROLES)
panes = ''.join(f'<section class="db-pane" data-role="{k}"><h2 class="db-h">{esc(t)}<small>{esc(sub)}</small></h2><div class="db-cards">{"".join(cs)}</div></section>' for k, t, sub, cs in ROLES)

TOOLS = [('State of the Menu', '/quarterly', 'The quarter in full: movers, calls and scores'), ('Partner calls and scores', '/quarterly#partner', 'Buying calls and dish scores'),
         ('Price check', '/analysis/prices#check', 'Where a price sits among the prices read'), ('Dish look-up', '/analysis/ingredients#lookup', 'What a dish is usually made of'),
         ('What is on the menu', '/analysis/menus', 'Demand against supply, dish by dish'), ('Insights generator', '/generator', 'Findings and recommendations for your role'),
         ('Check my menu', '/menu-check', 'Your menu against what guests want'), ('Rep sheet', '/partner/accounts', 'Venues to call, with the dish to open with'),
         ('Account playbook', '/partner/playbook', 'Six sales plays and who to call'), ('One-pager', '/onepager', 'One page to share with your team'),
         ('Forecasts', '/forecasts', 'What guests will order next'), ('Insight Series', '/case-studies', 'Seventeen deep-dive reports')]
tools = ''.join(f'<a class="db-tool" href="{u}"><b>{esc(t)}</b><span>{esc(d)}</span></a>' for t, u, d in TOOLS if os.path.exists(u.split('#')[0].strip('/') + '.html'))

body = (f'<section class="db-top"><div class="wrap"><p class="db-kick">For partners</p><h1>Your quarter <em>on one screen</em></h1>'
        f'<p class="db-lede">Pick who you are. You get three moves for the quarter, the figure behind each, and the evidence one tap away.</p>'
        f'<div class="db-tabs" role="group" aria-label="Who you are">{tabs}</div>'
        f'<p class="db-fresh">{N_ALL:,} interviews &middot; {N_VEN:,} venues &middot; {MS["n"]} menus read &middot; data to {LAST}</p></div></section>'
        f'<div class="wrap db-body">{panes}<section class="db-tools"><h2 class="db-h">Every tool<small>Each opens on the page that holds it.</small></h2><div class="db-grid">{tools}</div></section></div>')

CSS = '''<style>
.db-top{padding:44px 0 26px}.db-kick{font-size:12.5px;letter-spacing:.04em;color:var(--muted);margin:0 0 6px}
.db-top h1{font-size:clamp(30px,6vw,52px);line-height:1.04;margin:0 0 12px}.db-top h1 em{font-style:normal;color:var(--gold,#f4c430)}
.db-lede{font-size:18px;line-height:1.45;max-width:56ch;margin:0 0 20px;color:var(--muted)}
.db-tabs{display:flex;flex-wrap:wrap;gap:8px}
.db-tab{font:inherit;font-size:15px;font-weight:600;padding:11px 18px;border-radius:999px;border:1px solid var(--rule,#d9d6cf);background:transparent;color:var(--ink);cursor:pointer;min-height:44px}
.db-tab.on{background:var(--gold,#f4c430);border-color:var(--gold,#f4c430);color:#14142b}.db-tab:focus-visible,.dbc-go:focus-visible,.db-tool:focus-visible{outline:2px solid var(--c1);outline-offset:2px}
.db-fresh{font-size:13px;color:var(--muted);margin:18px 0 0}
.db-body{padding-bottom:60px}.db-h{font-size:22px;margin:26px 0 14px}.db-h small{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:3px}
.db-js .db-pane[hidden]{display:none}
.db-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:16px}
.dbc{display:flex;flex-direction:column;border:1px solid var(--rule,#d9d6cf);border-radius:16px;padding:20px;background:var(--card,transparent)}
.dbc-n{font-size:12px;font-weight:700;color:var(--gold,#b8860b);letter-spacing:.04em}
.dbc h3{font-size:20px;line-height:1.2;margin:6px 0 14px}
.dbc-fig{border-top:2px solid var(--gold,#f4c430);padding-top:10px;margin-bottom:12px}
.dbc-fig b{display:block;font-size:clamp(30px,7vw,40px);line-height:1;font-variant-numeric:tabular-nums}.dbc-fig span{display:block;font-size:13.5px;color:var(--muted);margin-top:6px}
.dbc p{font-size:14.5px;line-height:1.5;margin:0 0 16px;flex:1}
.dbc-go{align-self:flex-start;font-weight:700;font-size:14.5px;text-decoration:none;color:var(--ink);border:1px solid var(--ink);border-radius:999px;padding:9px 16px;min-height:40px;display:inline-flex;align-items:center}
.dbc-go:hover{background:var(--ink);color:var(--card,#fff)}
.db-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:10px}
.db-tool{display:block;border:1px solid var(--rule,#d9d6cf);border-radius:12px;padding:13px 15px;text-decoration:none;color:var(--ink)}
.db-tool b{display:block;font-size:15px}.db-tool span{display:block;font-size:13px;color:var(--muted);margin-top:3px;line-height:1.35}.db-tool:hover{border-color:var(--ink)}
</style>
<script>
document.addEventListener('DOMContentLoaded',function(){
  var tabs=[].slice.call(document.querySelectorAll('.db-tab')),panes=[].slice.call(document.querySelectorAll('.db-pane'));if(!tabs.length)return;
  document.documentElement.classList.add('db-js');
  function show(r,keep){panes.forEach(function(p){p.hidden=p.dataset.role!==r});tabs.forEach(function(t){var on=t.dataset.role===r;t.classList.toggle('on',on);t.setAttribute('aria-pressed',on)});
    if(keep){try{localStorage.setItem('dm-role',r)}catch(e){}}}
  var r=null;try{r=localStorage.getItem('dm-role')}catch(e){}
  if(!tabs.some(function(t){return t.dataset.role===r}))r=tabs[0].dataset.role;
  tabs.forEach(function(t){t.addEventListener('click',function(){show(t.dataset.role,true)})});show(r,false);
});
</script>'''
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
TITLE = 'Partner dashboard: your quarter on one screen | Dream Menu'
DESC = 'Three moves for the quarter for venues, suppliers and investors, with the figure behind each and every partner tool in one place.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(TITLE)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/partner/dashboard', h)
if 'name="robots"' not in h:
    h = h.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n</head>', 1)
h = h.replace('</head>', CSS + '\n</head>', 1)
open('partner/dashboard.html', 'w', encoding='utf-8').write(h + '<main class="db">\n' + body + '\n</main>' + FOOT)
print(f'partner/dashboard.html: {len(ROLES)} roles, {sum(len(r[3]) for r in ROLES)} moves, {tools.count("db-tool")} tools')
