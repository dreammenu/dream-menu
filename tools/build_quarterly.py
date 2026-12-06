#!/usr/bin/env python3
"""Builds the public quarterly edition, the guest menus and the email sign-up boxes.

  /quarterly                 State of the Menu: the public headlines for the current quarter (quarterly.html),
                             plus a dated copy in quarterly/<yyyy-qn>.html for the archive
  /menus                     published guest menus, from tools/data/guest-menus.json (opt-in guests only)
  <!--signup-->...<!--/signup-->   the quarterly email sign-up box on every page that carries the markers,
                             wired to the Google Form in tools/data/signup.json (email fallback until it is set)

Public headlines only: no quarterly risers or fallers (Heads of Terms 3.3 and 3.4).
Run after refresh_static.py:  python3 tools/build_quarterly.py && python3 tools/build_nav.py
"""
import datetime as dt, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from build_hubs import ico   # the site's line icons (6 Dec 2026)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


P, D, L = load('partner-data.js', 'DM_PARTNER'), load('dm-data.js', 'DM'), load('dm-labels.js', 'DML')
SC = json.load(open('tools/data/static-counts.json', encoding='utf-8'))
SIGN = json.load(open('tools/data/signup.json', encoding='utf-8'))
MENUS = json.load(open('tools/data/guest-menus.json', encoding='utf-8'))['menus']
E = lambda x: html.escape(str(x), quote=True)
fmt = lambda n: f'{n:,}'
lab = lambda c: (L.get(c) or [c])[0]
slugify = lambda s: re.sub(r'[^a-z0-9]+', '-', __import__('unicodedata').normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()).strip('-')
SITE, CONTACT = 'https://www.dream-menu.com', 'contact.dreammenu@gmail.com'
LAST = dt.date.fromisoformat(P['last'])
LAST_H = LAST.strftime('%-d %B %Y')
Q = f'{LAST.year}-Q{(LAST.month - 1) // 3 + 1}'
Q_H = f'Q{(LAST.month - 1) // 3 + 1} {LAST.year}'

# ---------------------------------------------------------------- sign-up box
def signup(where):
    fid, entry = SIGN.get('form_id'), SIGN.get('email_entry')
    if fid and entry:
        form = (f'<form class="su-form" action="https://docs.google.com/forms/d/e/{E(fid)}/formResponse" method="post" target="su-{where}">'
                f'<label class="sr" for="su-e-{where}">Email</label><input id="su-e-{where}" type="email" name="{E(entry)}" placeholder="you@example.com" required autocomplete="email">'
                f'<button class="cta" type="submit">Sign up</button></form><iframe name="su-{where}" title="Sign-up" hidden></iframe>'
                '<p class="su-done" hidden>Thanks: you are on the list for the next edition.</p>')
        js = ('<script>document.querySelectorAll(".su-form").forEach(function(f){f.addEventListener("submit",function(){setTimeout(function(){'
              'f.hidden=true;f.parentNode.querySelector(".su-done").hidden=false},400)})})</script>')
    else:
        form = (f'<p><a class="cta" href="mailto:{CONTACT}?subject=Subscribe%20to%20State%20of%20the%20Menu&body=Please%20add%20me%20to%20the%20quarterly%20edition.">Sign up by email</a></p>')
        js = ''
    return (f'<!--signup--><section class="su"><div class="wrap su-in"><div><div class="eyebrow">Quarterly email</div><h2>State of the Menu, <em>every quarter</em></h2>'
            '<p>The public headlines four times a year: what guests choose, the debates, the venues they name and where the evidence is growing. No spam; unsubscribe any time.</p></div>'
            f'<div class="su-box">{form}<p class="su-note">We keep your email only to send the edition. See the <a href="/privacy">privacy notice</a>.</p></div></div></section>{js}<!--/signup-->')


# ---------------------------------------------------------------- page shell
TPL = open('restaurant-mot.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
HEAD = HEAD.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/pages.css">', 1)


def page(path, title, desc, body):
    h = re.sub(r'<title>[^<]*</title>', f'<title>{E(title)}</title>', HEAD)
    for prop in ('name="description"', 'property="og:description"'):
        h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + SITE + path, h)
    fn = path.strip('/') + '.html'
    os.makedirs(os.path.dirname(fn) or '.', exist_ok=True)
    open(fn, 'w', encoding='utf-8').write(h + '<main class="pg">\n' + body + '\n</main>' + FOOT)
    return fn


# ---------------------------------------------------------------- State of the Menu
qi = P['trends']['s']['q'].index(Q) if Q in P['trends']['s']['q'] else -1
n_q = P['extra']['interviews_q'][qi] if qi >= 0 else 0
menu = []
for k, c in (('s', 'Starter'), ('m', 'Main'), ('d', 'Side'), ('p', 'Dessert')):
    T = P['trends'][k]
    a, b = T['cats'][0], T['cats'][1]
    # 6 Dec 2026: the same share as every dish page (answers to the course, coded), not the card base that included
    # uncoded answers, which showed scallops 7.6% here against 7.7% everywhere else
    menu.append((c, a.get('l') or lab(a['c']), a['pct'], b.get('l') or lab(b['c']), b['pct']))
dc = SC['drink_card']
menu.append(('Drink', dc['c'][0][0], 100 * dc['c'][0][1] / dc['n'], dc['c'][1][0], 100 * dc['c'][1][1] / dc['n']))
# 5 Dec 2026: two cards for the Q4 edition. "Counted as one dish" reports the category audit (every soup, pasta shape and
# noodle counted once, spritzes and fizz folded), read live from partner-data; "Christmas" reports the follower story poll
# (tools/data/follower-polls.json) beside the interview archive. Kept apart from interview shares.
def _and(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def _qi(k, l):
    return next((x for x in (P['trends'][k].get('all') or P['trends'][k]['cats']) if (x.get('l') or x['c']) == l), None)
_rows = []
for k, l, what in (('s', 'Soup', 'starter'), ('m', 'Pasta', 'main'), ('m', 'Noodles and ramen', 'main'), ('a', 'Spritz', 'alcoholic drink'), ('a', 'Champagne and fizz', 'alcoholic drink')):
    it = _qi(k, l)
    if not it:
        continue
    rk = 1 + sum(1 for x in P['trends'][k]['cats'] if x['n'] > it['n'])
    mv = f' overall; {it["early"]:.1f}% in late 2025, {it["late"]:.1f}% since April 2026' if it.get('sig') and it['move'] > 0 else ''
    tie = sum(1 for x in P['trends'][k]['cats'] if x['n'] == it['n']) > 1
    _rows.append(f'<li>{E(l)}: {"joint " if tie else ""}number {rk} {what}, {it["pct"]:.1f}%{mv}</li>')
extra_cards = ('  <div class="card"><h2>Counted as one dish</h2><p class="pg-mut">This quarter every soup, every pasta shape and every noodle dish counts once, as guests think of them, and spritzes and fizz are counted together.</p>'
               f'<ul class="pg-list">{"".join(_rows)}</ul><p class="pg-mut"><a href="/trends">Every dish</a></p></div>')
try:
    _poll = next(x for x in json.load(open('tools/data/follower-polls.json', encoding='utf-8'))['polls'] if x['id'] == 'turkey-2026')
    _tk = dict(_poll['answers'])['Turkey']
    _tn = sum(x['n'] for x in (P['trends']['m'].get('all') or []) if 'turkey' in (x.get('l') or x['c']).lower())
    extra_cards += ('\n  <div class="card"><h2>Christmas: turkey at home, not out</h2>'
                    f'<ul class="pg-list"><li>{_tk}% of {_poll["n"]:,} followers plan turkey for Christmas dinner; {100 - _tk}% do not</li>'
                    f'<li>{_tn} of {P["trends"]["m"]["n"]:,} dream mains name turkey</li></ul>'
                    '<p class="pg-mut">Instagram story poll, December 2026: self-selected and not weighted, so kept apart from the interview figures. <a href="/case-studies/festive#turkey">The festive report</a></p></div>')
except (OSError, StopIteration):
    pass
deb = SC['debates']
tap = deb['water']['c']['Tap'] + deb['water']['c'].get('Scottish tap water', 0)
pc = lambda a, b: f'{100 * a / b:.1f}%'   # one decimal, as on /eat (6 Dec 2026)
MK = {m['id']: m for m in D['markets']}
# 6 Dec 2026: only cities where guests have named a venue (list-only towns made this "161 more cities and towns")
_cities = sorted((m for m in D['markets'] if m['k'] == 'city' and m['mn'] > 0), key=lambda m: (-m['mn'], m['n']))
cov = [(m['n'] + (' (deep)' if m['g'] >= 30 and m['mn'] >= 300 else ''), m['mn']) for m in _cities[:5]] + [(f'{len(_cities) - 5} more cities', sum(m['mn'] for m in _cities[5:]))]
dish_link = lambda l: f'<a href="/trends/{slugify(l)}">{E(l)}</a>' if os.path.exists(f'trends/{slugify(l)}.html') else E(l)
vlink = lambda v: f'<a href="/venue/{re.sub(r"-x$", "", v["i"])}">{E(v["n"])}</a>' if os.path.exists(f'venue/{re.sub(r"-x$", "", v["i"])}.html') else E(v['n'])

# ---------------------------------------------------------------- the edition (6 Dec 2026 rewrite)
# A quarterly briefing rather than a list of headlines: a written summary, the points that matter with what to do about
# each, the meal as guests build it, the openings, the seasonal story, and what to watch next quarter. Every figure is read
# live: partner-data.js, static-counts.json, tools/data/openings.json and menu-pairs.json (both written by build_pages.py /
# build_menu_pairs.py, so run this after them), and the menu audit. Public figures only: the two moves named here (soup,
# cocktails) are the ones already published on the home page; every other riser and faller stays in the partner briefing.
def _j(fn):
    try:
        return json.load(open(fn, encoding='utf-8'))
    except (OSError, ValueError):
        return {}
OPJ, MP = _j('tools/data/openings.json'), _j('tools/data/menu-pairs.json')
_au = open('menu-audit-public.js', encoding='utf-8').read()
AU = json.loads(_au[_au.index('=') + 1:].rstrip().rstrip(';'))
OWN = {o['l']: o for o in OPJ.get('owners', [])}
FIND = {x['id']: x for x in OPJ.get('findings', [])}
pct1 = lambda x: f'{x:.1f}%'
soup, pasta = _qi('s', 'Soup'), _qi('m', 'Pasta')
ck = next((g for g in P['trends']['a'].get('groups', []) if g['c'] == 'Cocktails'), None)
q_prev = P['extra']['interviews_q'][qi - 1] if qi > 0 else 0

# 1. the dream menu table: leader, runner-up, how settled, and where guests go for the leader
def _race(pa, pb):
    gap = pa - pb
    return ('Close race' if gap < 2 else 'Clear lead' if gap < 6 else 'Settled'), gap
mrows = ''
for c, a, pa, b, pb in menu:
    race, gap = _race(pa, pb)
    o = OWN.get(a)
    where = ''
    if o and c != 'Drink':
        where = (f'<b class="q-own y">{E(o["lead"])}</b>' if o['lead_s'] >= 20 else f'<span class="q-own n">Up for grabs</span> <small>{o["nv"]} places named</small>')
    mx = max(m[2] for m in menu) or 1
    gapbar = f'<span class="q-gap" aria-hidden="true"><i style="width:{100 * pa / mx:.1f}%"></i><i class="b" style="width:{100 * pb / mx:.1f}%"></i></span>'
    mrows += (f'<tr><td>{c}</td><td><b>{dish_link(a)}</b> {pa:.1f}%{gapbar}</td><td>{dish_link(b)} {pb:.1f}%</td>'
              f'<td><span class="q-race {race[:5].lower()}">{race}</span> <small>{gap:.1f} pts</small></td><td>{where}</td></tr>')
close = [c.lower() + 's' for c, a, pa, b, pb in menu if c != 'Drink' and pa - pb < 2]
# the table in words, for readers who are not signed in (tables are partner data on the open copy, 28 Nov 2026)
def _wordrow(c, a, pa, b, pb):
    race, gap = _race(pa, pb)
    lead = f'{a} ({pa:.1f}%)'
    if race == 'Close race':
        return f'{c}s are a close race: {lead} just ahead of {b.lower()} ({pb:.1f}%).'
    pl = ' and ' in a or a.endswith('s')
    verb = ('lead' if pl else 'leads') if c == 'Drink' else ('hold' if pl else 'holds')
    return f'{lead} {verb} the {c.lower()}s, {gap:.1f} points clear of {b.lower()}.'
menu_words = ' '.join(_wordrow(*m) for m in menu)


# 2. the points that matter this quarter
pts = []
if soup and soup.get('sig') and soup['move'] > 0:
    pts.append(('Starters', f'Soup has more than doubled as a dream starter',
                f'Counted as one dish, soup went from {pct1(soup["early"])} of starters in late 2025 to {pct1(soup["late"])} since April 2026, a move far beyond chance, and is now the number 2 starter behind scallops. It was lowest last winter, so this is not the season.',
                'Put a named soup on the starter list all year (French onion, Cullen skink), not a &ldquo;soup of the day&rdquo;.', '/trends/soup'))
if FIND.get('dessert'):
    gaps = sorted([r for r in AU['rows'] if r['read'] == 'Gap' and r['course'] == 'Dessert'], key=lambda r: -r['demand'])
    pts.append(('Desserts', FIND['dessert']['t'],
                f'Only {pct1(OPJ["dessert_tie"])} of dream desserts come with a venue named, against {pct1(OPJ["starter_tie"])} of starters, and no venue holds more than a sliver of the ones that do. '
                + (f'On the menus we read, {_and([g["l"].lower() for g in gaps[:3]])}, three of the four most-wanted desserts, are each missing from more than {100 - max(g["menus"] for g in gaps[:3]):.0f}% of dessert lists.' if len(gaps) >= 3 else ''),
                'Make one dessert famous: name it, photograph it and put it on the online menu.', '/analysis/openings#dessert'))
if FIND.get('pairs'):
    pts.append(('The meal', FIND['pairs']['t'], re.sub('<[^>]+>', '', FIND['pairs']['s']),
                'Build set menus from the pairings guests already make; put the pudding on the table before the bill.', '/analysis/openings#pairs'))
if FIND.get('with-drinks'):
    pts.append(('Drinks', FIND['with-drinks']['t'], re.sub('<[^>]+>', '', FIND['with-drinks']['s'])
                + (f' Over the year, cocktails also slipped from {pct1(ck["early"])} to {pct1(ck["late"])} of drink picks on the original question.' if ck and ck.get('sig') else ''),
                'Sell the drinks list on its own merits; put a signature cocktail beside the steak, not just a red.', '/analysis/openings#with-drinks'))
if pasta:
    pts.append(('Mains', 'Pasta is the second most-wanted main',
                f'No single pasta dish is big, but counted as one dish pasta takes {pct1(pasta["pct"])} of dream mains, second only to steak. Noodles and ramen follow the same pattern.',
                'Judge pasta and noodles as a category: one well-made pasta and one noodle bowl cover about 1 in 6 dream mains.', '/trends/pasta'))
if FIND.get('trade'):
    pts.append(('Who is asking', FIND['trade']['t'], re.sub('<[^>]+>', '', FIND['trade']['s']),
                'Test a new menu on guests, not just the kitchen team.', '/analysis/openings#trade'))
_QI = {'Starters': 'menu', 'Desserts': 'star', 'The meal': 'chef', 'Drinks': 'glass', 'Mains': 'chart', 'Who is asking': 'hand'}
pts_html = '<ol class="q-points">' + ''.join(
    f'<li>{ico(_QI.get(t, "bulb"))}<span class="q-tag">{E(t)}</span><h3>{h}</h3><p>{b}</p><p class="q-do"><b>What to do</b> {d}</p><a class="q-more" href="{u}">The evidence &rarr;</a></li>'
    for t, h, b, d, u in pts) + '</ol>'

# 3. the meal guests build, and what it costs
meal = ''
price = FIND.get('price')
stk = (MP.get('pairs') or {}).get('mp', {}).get('dish', {}).get('pairs', [])
stp = max((p for p in stk if p['n'] >= 20), key=lambda p: p['n'], default=None)
if price or stp:
    meal = ('<div class="card q-meal"><h2>The meal guests build</h2><ol class="q-course">'
            + ''.join(f'<li><span>{c}</span><b>{dish_link(a)}</b></li>' for c, a, *_ in menu)
            + '</ol>'
            + (f'<p>Price the top dish on each food course at the venues guests name and the dream comes to <b>{E(price["t"].split(" costs ")[1].split(" ")[0])}</b>. {E(price["s"])}</p>' if price else '')
            + (f'<p>The courses travel together: {pct1(stp["within"])} of guests whose main is {stp["a"].lower()} finish with {stp["b"].lower()}, against {pct1(stp["base"])} of all guests who named both courses. '
               'And the drink is chosen for itself: cocktails lead with every kind of main.</p>' if stp else '')
            + '<p class="pg-mut"><a href="/analysis/openings">Where the openings are</a> · <a href="/my-dream-menu">Build your own</a></p></div>')

# 4. openings for next quarter: the biggest menu gaps outside dessert, and the favourite dishes nobody owns
og = sorted([r for r in AU['rows'] if r['read'] == 'Gap' and r['course'] != 'Dessert'], key=lambda r: -r['demand'])[:3]
open_dishes = [o for o in OPJ.get('owners', []) if o['lead_s'] < 20][:4]
openings = ('<div class="card"><h2>Openings for next quarter</h2><ul class="pg-list">'
            + ''.join(f'<li>{dish_link(r["l"])} ({r["course"].lower()}): {pct1(r["demand"])} of guests want it, on {r["menus"]:.0f}% of the menus we read</li>' for r in og)
            + (f'<li>Favourites nobody owns yet: {_and([dish_link(o["l"]).replace(">" + E(o["l"]) + "<", ">" + E(o["l"].lower()) + "<") for o in open_dishes])}. No venue holds a fifth of the mentions for any of them.</li>' if open_dishes else '')
            + f'</ul><p class="pg-mut">Menus: {AU["n"]} published menus of the venues guests name most, read in November 2026. <a href="/analysis/demand#th-audit">Demand against menus</a></p></div>')

# 5. what to watch next quarter
watch = []
if soup:
    watch.append(f'Whether soup holds its {pct1(soup["late"])} into the winter: it was at its lowest last October to December.')
watch.append(f'Dessert listings: {OPJ.get("no_dessert", 0)} of the {OPJ.get("menus", 0)} menus we read had no dessert list we could find online.' if OPJ else '')
watch.append('The alcohol-free share of the new alcoholic drink question, once two quarters each hold 100 answers.')
watch.append(f'The quarter&rsquo;s own sample: {fmt(n_q)} interviews so far against {fmt(q_prev)} last quarter. Quarter-on-quarter moves are only called when they pass a significance test.')
watch = [w for w in watch if w]

# 6. venues: the most-named in the two deep markets
def _top(city_id):
    m = MK.get(city_id)
    if not m:
        return '', None
    vs = sorted((v for v in D['venues'] if v['i'] in m['top'][:5]), key=lambda v: -v['m'])
    return ''.join(f'<li>{vlink(v)} <b>{100 * v["m"] / max(1, m["mn"]):.1f}%</b></li>' for v in vs), m
gl, glm = _top('city:Glasgow|United Kingdom')
ed, edm = _top('city:Edinburgh|United Kingdom')

summary = (f'{fmt(P["n_all"])} interviews in, the dream menu is settled at the main and the side and a close race at the '
           + (_and(close) if close else 'top') + '. '
           + (f'The clearest new signal is soup, now the number 2 starter. ' if soup and soup.get('sig') else '')
           + ('Guests build the meal around steak and finish it on a pudding, but choose their drink on its own. ' if stp else '')
           + ('The opening is dessert: the course guests love most in general and can least tie to a place.' if FIND.get('dessert') else ''))

body = f'''<section class="pg-hero q-hero"><div class="wrap"><p class="eyebrow">State of the Menu · {Q_H}</p><h1>The quarter <em>in food</em></h1>
<p class="lede q-sum">{summary}</p>
<div class="pg-facts"><div><b>{fmt(P["n_all"])}</b><span>interviews</span></div><div><b>{fmt(n_q)}</b><span>this quarter so far</span></div><div><b>{fmt(D["meta"]["venues"])}</b><span>venues named</span></div><div><b>{D["meta"]["countries"]}</b><span>countries</span></div></div>
<p class="q-jump"><a href="#points">The points that matter</a><a href="#menu">The dream menu</a><a href="#meal">The meal</a><a href="#openings">Openings</a><a href="#season">Christmas</a><a href="#watch">What to watch</a></p></div></section>
<section id="points"><div class="wrap"><h2 class="q-h2">The points that matter <em>this quarter</em></h2><p class="q-intro">Each one with the evidence and what to do about it. Data to {LAST_H}.</p>{pts_html}</div></section>
<section id="menu" class="q-alt"><div class="wrap"><h2 class="q-h2">The dream menu <em>right now</em></h2><p class="q-intro q-words">{menu_words}</p>
<div class="card"><div class="tablewrap" style="border:0"><table class="q-table"><thead><tr><th>Course</th><th>Leads</th><th>Runner-up</th><th>How settled</th><th>Where guests go for the leader</th></tr></thead><tbody>{mrows}</tbody></table></div>
<p class="pg-mut">Share of each course&rsquo;s answers, all interviews. A close race is under 2 points between first and second. &ldquo;Up for grabs&rdquo;: no venue holds a fifth of the mentions for the dish. <a href="/trends">Every dish</a></p></div></div></section>
<section id="meal"><div class="wrap pg-grid">
{meal}
{openings.replace('<div class="card">', '<div class="card" id="openings">', 1)}
{extra_cards.replace('<div class="card"><h2>Christmas', '<div class="card" id="season"><h2>Christmas', 1)}
</div></section>
<section id="watch" class="q-alt"><div class="wrap pg-grid">
  <div class="card q-watch"><h2>What we are watching next quarter</h2><ul class="pg-list">{"".join(f"<li>{w}</li>" for w in watch)}</ul></div>
  <div class="card"><h2>The debates, settled for now</h2><ul class="pg-list"><li>Irn-Bru beats Coca-Cola, {pc(deb["coke"]["c"]["Irn Bru"], deb["coke"]["n"])} to {pc(deb["coke"]["c"]["Coca Cola"], deb["coke"]["n"])}</li><li>Coffee over tea, {pc(deb["tea"]["c"]["Coffee"], deb["tea"]["n"])} to {pc(deb["tea"]["c"]["Tea"], deb["tea"]["n"])}</li><li>Pineapple on pizza: {pc(deb["pineapple"]["c"]["No"], deb["pineapple"]["n"])} say no</li><li>Water: still {pc(deb["water"]["c"]["Still"], deb["water"]["n"])}, tap {pc(tap, deb["water"]["n"])}</li></ul>
  <h3 class="q-h3">What guests want gone</h3><ol class="pg-list">{"".join(f"<li>{E(t)} <b>{n}</b></li>" for t, n in P["extra"]["bin"][:5])}</ol><p class="pg-mut"><a href="/eat#fun">All the debates</a></p></div>
  <div class="card"><h2>Most-named venues</h2><div class="q-two"><div><h3 class="q-h3">Glasgow</h3><ol class="pg-list">{gl}</ol></div><div><h3 class="q-h3">Edinburgh</h3><ol class="pg-list">{ed}</ol></div></div><p class="pg-mut">Share of all venue mentions in each city. <a href="/rankings">Rankings by market and course</a></p></div>
  <div class="card"><h2>Where the evidence is growing</h2><ul class="pg-list">{"".join(f"<li>{n}: {100 * c / max(1, sum(x for _, x in cov)):.1f}% of venue mentions</li>" for n, c in cov)}</ul><p class="pg-mut">Glasgow and Edinburgh are each deep markets; the other cities are early signals. <a href="/cities">Every city</a> · <a href="/take-part">Add your city</a></p></div>
  <div class="card pg-lock"><h2>What else is moving</h2><p>Every dish that is clearly rising or falling, by course and market, with a trend score out of 10, is in the partner briefing.</p><p><a class="go" href="/analysis/partner">Partner briefing</a> · <a class="go" href="/for-business#work">Become a partner</a></p></div>
</div></section>
<section><div class="wrap"><p class="pg-src">Source: Dream Menu, {fmt(P["n_all"])} interviews, September 2025 to {LAST_H}; {AU["n"]} published menus read in November 2026; pairings from each guest&rsquo;s full answer. Qualitative fieldwork with a large base, not a representative survey. Moves are only called when they pass a significance test. Credit: Dream Menu (dream-menu.com). <a href="/press">Press kit</a> · <a href="/analysis/trust">How the numbers are made</a></p>
<p class="pg-mut">Editions: {" · ".join(f'<a href="/quarterly/{os.path.basename(f)[:-5]}">{os.path.basename(f)[:-5].upper().replace("-", " ")}</a>' for f in sorted(set(glob.glob("quarterly/*.html")) | {f"quarterly/{Q.lower()}.html"}))}</p></div></section>
<!--signup--><!--/signup-->'''
written = [page('/quarterly', f'State of the Menu, {Q_H} | Dream Menu', f'The quarter in food from {fmt(P["n_all"])} Dream Menu interviews: the points that matter, the dream menu and how settled it is, the meal guests build, the openings and what to watch next.', body),
           page(f'/quarterly/{Q.lower()}', f'State of the Menu, {Q_H} | Dream Menu', f'Dream Menu quarterly edition, {Q_H}.', body)]

# ---------------------------------------------------------------- guest menus (opt-in only)
if MENUS:
    cards = ''.join(
        f'<article class="card gm"><p class="eyebrow">{E(m.get("role", ""))} · {E(m.get("city", ""))}</p><h2>{E(m["name"])}&rsquo;s dream menu</h2>'
        '<ol class="gm-list">' + ''.join(f'<li><span>{E(c)}</span><b>{dish_link(d)}</b><em>{E(v)}</em></li>' for c, d, v in m['menu']) + '</ol>'
        + (f'<p class="pg-mut"><a href="https://www.instagram.com/{E(m["handle"])}/" rel="noopener" target="_blank">@{E(m["handle"])}</a></p>' if m.get('handle') else '') + '</article>'
        for m in sorted(MENUS, key=lambda m: m.get('date', ''), reverse=True))
    body = (f'<section class="pg-hero"><div class="wrap"><p class="eyebrow">Guest menus</p><h1>Dream menus, <em>in full</em></h1>'
            f'<p class="lede">Menus from guests who chose to be named. {len(MENUS)} so far; every other answer is counted anonymously in the trends.</p></div></section>'
            f'<section><div class="wrap pg-grid">{cards}</div></section><section><div class="wrap"><p><a class="cta" href="/take-part">Add your dream menu</a></p></div></section>')
    written.append(page('/menus', 'Guest dream menus | Dream Menu', 'Dream menus from named guests: five courses and the venue that does each best.', body))
elif os.path.exists('menus.html'):
    os.remove('menus.html')

# ---------------------------------------------------------------- sign-up boxes on every page with markers
n = 0
for fn in glob.glob('*.html') + glob.glob('quarterly/*.html'):
    s = open(fn, encoding='utf-8').read()
    if '<!--signup-->' in s:
        s2 = re.sub(r'<!--signup-->.*?<!--/signup-->', lambda m: signup(slugify(fn)), s, flags=re.S)
        if s2 != s:
            open(fn, 'w', encoding='utf-8').write(s2)
            n += 1

sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'\s*<url><loc>https://www\.dream-menu\.com/(?:quarterly|menus)[^<]*</loc>[^\n]*</url>', '', sm)
sm = sm.replace('\n</urlset>', ''.join(f'\n  <url><loc>{SITE}/{f[:-5]}</loc><lastmod>{P["last"]}</lastmod></url>' for f in written) + '\n</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('wrote', written, '| sign-up boxes', n, '| guest menus', len(MENUS), '| sign-up form', 'set' if SIGN.get('form_id') else 'not set (email fallback)')
