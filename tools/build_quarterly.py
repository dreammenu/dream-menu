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
    return (f'<!--signup--><section class="su" id="signup"><div class="wrap su-in"><div><div class="eyebrow">Quarterly email</div><h2>State of the Menu, <em>every quarter</em></h2>'
            '<p>The public headlines four times a year: what guests choose, the debates, the venues they name and where the evidence is growing. No spam; unsubscribe any time.</p></div>'
            f'<div class="su-box">{form}<p class="su-note">We keep your email only to send the edition. See the <a href="/privacy">privacy notice</a>.</p></div></div></section>{js}<!--/signup-->')


# ---------------------------------------------------------------- page shell
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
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
    tie = sum(1 for x in P['trends'][k]['cats'] if x['n'] == it['n']) > 1
    # 10 Dec 2026: each figure names its period, and a riser's rank since April is shown beside its since-April share
    mv = ''
    if it.get('sig') and it['move'] > 0:
        rl = 1 + sum(1 for x in P['trends'][k]['cats'] if (x.get('l') or x['c']) != l and (x.get('late') or 0) > it['late'])
        mv = f'; {it["early"]:.1f}% in late 2025, {it["late"]:.1f}% and number {rl} since April 2026'
    _rows.append(f'<li>{E(l)}: {it["pct"]:.1f}% of all {what} answers, {"joint " if tie else ""}number {rk}{mv}</li>')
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
        if f'{pb:.1f}%' in lead:
            return f'{c}s are a tie at the top: {lead} level with {b.lower()} ({pb:.1f}%).'
        return f'{c}s are a close race: {lead} just ahead of {b.lower()} ({pb:.1f}%).'
    pl = ' and ' in a or a.endswith('s')
    verb = ('lead' if pl else 'leads') if c == 'Drink' else ('hold' if pl else 'holds')
    return f'{lead} {verb} the {c.lower()}s, {gap:.1f} points clear of {b.lower()}.'
menu_words = ' '.join(_wordrow(*m) for m in menu)


# the meal: the strongest steak pairing (read by the summary line)
stk = (MP.get('pairs') or {}).get('mp', {}).get('dish', {}).get('pairs', [])
stp = max((p for p in stk if p['n'] >= 20), key=lambda p: p['n'], default=None)

summary = (f'{fmt(P["n_all"])} interviews in, the dream menu is settled at the main and the side and a close race at the '
           + (_and(close) if close else 'top') + '. '
           + (f'The clearest new signal is soup, {__import__("starter_rank").since_april(P)}. ' if soup and soup.get('sig') else '')
           + ('Guests build the meal around steak and finish it on a pudding, but choose their drink on its own. ' if stp else '')
           + ('The opening is dessert: the course guests love most in general and can least tie to a place.' if FIND.get('dessert') else ''))

# 6 Dec 2026: State of the Menu as a consultancy report (tools/quarterly_report.py), in the Insight Series layout
import quarterly_report
_ad = open('analysis-data.js', encoding='utf-8').read()
AN = json.JSONDecoder().raw_decode(_ad[_ad.index('{'):])[0]
def _toprows(city_id):
    m = MK.get(city_id)
    if not m:
        return []
    vs = sorted((v for v in D['venues'] if v['i'] in m['top'][:5]), key=lambda v: -v['m'])
    return [(v['n'], 100 * v['m'] / max(1, m['mn'])) for v in vs]
_season = ''
if '_tk' in globals():
    _season = ('<div class="qr-note" id="season"><b>Christmas: turkey at home, not out</b>'
               f'<ul><li>{_tk}% of {_poll["n"]:,} followers plan turkey for Christmas dinner; {100 - _tk}% do not</li>'
               + (f'<li>Not one of {P["trends"]["m"]["n"]:,} dream mains names turkey</li></ul>' if _tn == 0 else f'<li>{_tn} of {P["trends"]["m"]["n"]:,} dream mains name turkey</li></ul>')
               + '<p>Instagram story poll, December 2026: self-selected and not weighted, so kept apart from the interview figures. <a href="/case-studies/festive#turkey">The festive report</a></p></div>')
_eds = " · ".join(f'<a href="/quarterly/{os.path.basename(f)[:-5]}">{os.path.basename(f)[:-5].upper().replace("-", " ")}</a>' for f in sorted(set(glob.glob("quarterly/*.html")) | {f"quarterly/{Q.lower()}.html"}))
G = dict(P=P, D=D, SC=SC, AU=AU, OPJ=OPJ, MP=MP, AN=AN, fmt=fmt, pct1=pct1, dish_link=dish_link, _and=_and, LAST_H=LAST_H, Q_H=Q_H,
         n_q=n_q, q_prev=q_prev, soup=soup, ck=ck, stp=stp, FIND=FIND, cov=cov, menu_words=menu_words, mrows=mrows,
         one_dish=[re.sub(r'^<li>|</li>$', '', r) for r in _rows], season=_season, deb=deb, pc=pc, tap=tap,
         gl_rows=_toprows('city:Glasgow|United Kingdom'), ed_rows=_toprows('city:Edinburgh|United Kingdom'), summary=summary, editions=_eds)
from rep_teaser import teaser as _rep_teaser   # the rep sheet, locked: counts only (6 Dec 2026)
# 8 Dec 2026 (Gordon: the partner briefing was too close to State of the Menu): one quarterly product. The report's
# chapters come first; the briefing's live sections (category calls, venues to call, dish scores, every dish in detail)
# follow as its partner part, drawn by the same scripts as the analysis pages. They replace the locked rep-sheet teaser,
# which the "venues to call" section covers.
_PB = json.load(open('tools/data/partner-block.json', encoding='utf-8'))
_live = ('<section class="qr-part" id="partner-part"><div class="wrap"><p class="cs-kicker">Part two · For partners</p><h2>Calls, venues and scores</h2>'
         '<p class="cs-lede">The report above says what changed. This part turns it into calls: a buying call for every food group, the venues to call range by range, '
         'and a score for every dish. Every figure is live, weighted to the same respondent mix as the trends, and refreshed with each batch of interviews.</p></div></section>'
         + '<div class="iv-page qr-live-part">' + _PB['html'] + '</div>')
body = quarterly_report.build(G) + _live + '\n<!--signup--><!--/signup-->'
RHEAD = HEAD.replace('<link rel="stylesheet" href="/pages.css">', '<link rel="stylesheet" href="/pages.css">\n<link rel="stylesheet" href="/case.css"><link rel="stylesheet" href="/dmviz.css"><script src="/case.js" defer></script>', 1)
_ad_html = open('analysis/demand.html', encoding='utf-8').read()
_i, _j = _ad_html.index('<script src="/dmviz.js"></script>'), _ad_html.index('<script src="/fold.js" defer></script>') + len('<script src="/fold.js" defer></script>')
LIVE_JS = _ad_html[_i:_j]


def report_page(path, title, desc, body):
    h = re.sub(r'<title>[^<]*</title>', f'<title>{E(title)}</title>', RHEAD)
    for prop in ('name="description"', 'property="og:description"'):
        h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + SITE + path, h)
    fn = path.strip('/') + '.html'
    os.makedirs(os.path.dirname(fn) or '.', exist_ok=True)
    foot = FOOT.replace('</body>', LIVE_JS + '\n</body>', 1) if 'id="partner"' in body else FOOT
    open(fn, 'w', encoding='utf-8').write(h + '<main class="qr">\n' + body + '\n</main>' + foot)
    return fn


_desc = f'State of the Menu, {Q_H}: the quarterly market report from {fmt(P["n_all"])} Dream Menu interviews and {AU["n"]} menus. The dream menu course by course, demand against supply, who owns the favourites, the trade against guests, drinks, the operator view and what to do.'
written = [report_page('/quarterly', f'State of the Menu, {Q_H} | Dream Menu', _desc, body),
           report_page(f'/quarterly/{Q.lower()}', f'State of the Menu, {Q_H} | Dream Menu', f'Dream Menu quarterly market report, {Q_H}.', body)]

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
