#!/usr/bin/env python3
"""Builds /press (press.html): quotable figures from the live data, how to credit Dream Menu, the method in brief,
logo downloads and the contact. Every figure is read from the site's data files, so rerun after each refresh:

  python3 tools/build_press.py && python3 tools/build_nav.py

Only public headline figures appear here (Heads of Terms: headlines public, depth locked). No quarterly movers.
"""
import datetime as dt, html, json, os, re
import benchlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


P, D, C, L = load('partner-data.js', 'DM_PARTNER'), load('dm-data.js', 'DM'), load('dm-cat.js', 'DMC'), load('dm-labels.js', 'DML')
A = load('awards.js', 'DM_AWARDS')
SC = json.load(open('tools/data/static-counts.json', encoding='utf-8'))
M = D['meta']
E = lambda x: html.escape(str(x), quote=True)
fmt = lambda n: f'{n:,}'
pc = lambda a, b: f'{round(100 * a / b)}%'
lab = lambda c: (L.get(c) or [c])[0]
LAST = dt.date.fromisoformat(P['last'])
LAST_H = LAST.strftime('%-d %B %Y')
CONTACT = 'contact.dreammenu@gmail.com'

# ---------------------------------------------------------------- figures
deb = SC['debates']
tap = deb['water']['c']['Tap'] + deb['water']['c'].get('Scottish tap water', 0)
top = {}
for k in ('s', 'm', 'd', 'p'):
    it = P['trends'][k]['cats'][0]
    top[k] = (it.get('l') or lab(it['c']), f"{100 * it['n'] / P['trends'][k]['n']:.1f}%")   # one decimal, as on the dream menu card
dl, dn = SC['drink_card']['c'][0]
guest_award = sum(1 for p in A['places'] if p[15])
MK = {m['id']: m for m in D['markets']}


def city_index(mid, name):
    """The dish a city names most above the all-market share (five or more mentions)."""
    w = {ci: n for ci, n, _ in C['m']['world:World']}
    cnt, wt = {}, {}
    for i, v in enumerate(D['venues']):
        for ci, n in C['v'].get(str(i)) or []:
            wt[ci] = wt.get(ci, 0) + n
            if (v['c'], v['co']) == (name, 'United Kingdom'):
                cnt[ci] = cnt.get(ci, 0) + n
    T, WT = sum(cnt.values()), sum(wt.values())
    best = max((ci for ci in cnt if cnt[ci] >= 5), key=lambda ci: (cnt[ci] / T) / (wt[ci] / WT))
    return lab(C['c'][best]), (cnt[best] / T) / (wt[best] / WT), 100 * cnt[best] / T, 100 * wt[best] / WT


edi_dish, edi_x, edi_sh, edi_all = city_index('city:Edinburgh|United Kingdom', 'Edinburgh')
gla_dish, gla_x, gla_sh, gla_all = city_index('city:Glasgow|United Kingdom', 'Glasgow')
top_v = [v for v in D['venues'] if v['i'] == MK['city:Glasgow|United Kingdom']['top'][0]][0]

FACTS = [
    (pc(deb['coke']['c']['Irn Bru'], deb['coke']['n']), f'choose Irn-Bru over Coca-Cola ({fmt(deb["coke"]["n"])} answers)'),
    (pc(deb['pineapple']['c']['No'], deb['pineapple']['n']), f'say no to pineapple on pizza: the closest debate on the menu'),
    (pc(deb['tea']['c']['Coffee'], deb['tea']['n']), f'pick coffee over tea ({fmt(deb["tea"]["n"])} answers)'),
    (pc(tap, deb['water']['n']), 'ask for tap water with dinner, close behind still at ' + pc(deb['water']['c']['Still'], deb['water']['n'])),
    (top['p'][1], f'name {top["p"][0].lower()} as their dream dessert, the top dessert by a clear margin'),
    (top['s'][1], f'choose {top["s"][0].lower()} to start'),
    (f'{edi_sh:.1f}%', f'of Edinburgh venue mentions are for the {edi_dish.lower()}, against {edi_all:.1f}% across all markets'),
    (f'{P["extra"]["bin"][0][1]}', f'guests want {P["extra"]["bin"][0][0].lower()} binned: the trend they are most tired of'),
    (f'{P["extra"]["guilty"][0][1]}', f'name {P["extra"]["guilty"][0][0].lower()} as their guilty pleasure, the top answer'),
    (fmt(guest_award), 'venues guests name also hold a MICHELIN, 50 Best or guide award'),
]
# 5 Dec 2026: the category audit and the Christmas story poll. Soup and pasta are read live; the poll has its own source line.
def _pi(k, l):
    return next((x for x in (P['trends'][k].get('all') or P['trends'][k]['cats']) if (x.get('l') or x['c']) == l), None)
_soup, _pasta = _pi('s', 'Soup'), _pi('m', 'Pasta')
if _soup and _soup.get('sig') and _soup['move'] > 0:
    import starter_rank as _SR   # 10 Dec 2026: rank on the same measure (since April) as the figure
    FACTS.insert(0, (f'{_soup["late"]:.1f}%', f'of dream starters since April 2026 are soup, up from {_soup["early"]:.1f}% in late 2025: {"more than" if _soup["late"] >= 2 * _soup["early"] else "nearly"} double, and {_SR.since_april(P)}'))
if _pasta:
    FACTS.insert(1, (f'{_pasta["pct"]:.1f}%', 'of dream mains are pasta, second only to steak, once every shape is counted as one dish'))
try:
    _poll = next(x for x in json.load(open('tools/data/follower-polls.json', encoding='utf-8'))['polls'] if x['id'] == 'turkey-2026')
    _tk = dict(_poll['answers'])['Turkey']
    _tn = sum(x['n'] for x in (P['trends']['m'].get('all') or []) if 'turkey' in (x.get('l') or x['c']).lower())
    FACTS.insert(2, (f'{_tk}%', f'of Dream Menu followers plan turkey for Christmas dinner, yet ' + (f'not one of {fmt(P["trends"]["m"]["n"])} dream mains is turkey' if not _tn else f'only {_tn} of {fmt(P["trends"]["m"]["n"])} dream mains are turkey'),
                     f'Source: Dream Menu Instagram story poll of {_poll["n"]} followers, December 2026, and {fmt(P["n_all"])} Dream Menu interviews to {LAST_H}.'))
except (OSError, StopIteration):
    pass
# 6 Dec 2026: two figures from Question four (tools/data/openings.json, written by build_pages.py)
try:
    _op = json.load(open('tools/data/openings.json', encoding='utf-8'))
    FACTS.append((f'{_op["dessert_tie"]:.1f}%', f'of dream desserts come with a named venue, against {_op["starter_tie"]:.1f}% of starters: dessert is the course nobody owns'))
    _pr = next((x for x in _op['findings'] if x['id'] == 'price'), None)
    if _pr:
        FACTS.append((_pr['t'].split(' costs ')[1].split(' ')[0], 'is what the dream menu (the top dish on each of four courses) costs at the venues guests name; ' + _pr['s'].replace('Against', 'against', 1).rstrip('.'),
                      f'Source: Dream Menu interviews to {LAST_H} and {_op["menus"]} published menus read in November 2026.'))
except (OSError, ValueError, StopIteration, IndexError):
    pass
# 6 Dec 2026: two figures from the hospitality playbooks report (tools/data/playbooks.json, written by build_case_studies.py)
try:
    _pb = json.load(open('tools/data/playbooks.json', encoding='utf-8'))
    _a = _pb['anchors']
    FACTS.append((f'{_a["top10_share"]:.1f}%', f'of all venue mentions go to the ten most-named venues, and {_a["once_share"]:.1f}% to venues named only once: guests remember many places and recommend few',
                  f'Source: Dream Menu interviews to {LAST_H}; read against Fred Reichheld\'s ultimate question at dream-menu.com{_pb["url"]}'))
    FACTS.append((f'{100 * _a["hygiene_pass"] / _a["hygiene_rated"]:.1f}%', f'of the rated venues guests name twice or more pass their food hygiene inspection ({_a["hygiene_pass"]} of {_a["hygiene_rated"]})',
                  f'Source: Food Standards Agency food hygiene register, matched to Dream Menu venues; read against Ray Kroc\'s Quality, Service, Cleanliness and Value at dream-menu.com{_pb["url"]}'))
except (OSError, ValueError, KeyError, ZeroDivisionError):
    pass
cards = ''.join(f'<div class="card stat"><b>{E(f[0])}</b><span>{E(f[1])}</span>'
                f'<button type="button" class="pr-copy" data-q="{E(f[0] + " " + f[1] + ". " + (f[2] if len(f) > 2 else "Source: Dream Menu, " + str(fmt(P["n_all"])) + " interviews to " + LAST_H + "."))}">Copy with source</button></div>'
                for f in FACTS)

body = f'''<section class="navyband"><div class="wrap">
  <div class="eyebrow">Press and researchers</div>
  <h1>Press <em>kit</em></h1>
  <p class="lede">Dream Menu asks chefs, creators and foodies one question: build your dream menu, one dish per course, from places you actually go. {fmt(P["n_all"])} interviews later, these are the figures most worth quoting, how to credit them and who to call.</p>
</div></section>
<section><div class="wrap">
  <h2 id="figures">Figures worth quoting</h2>
  <p class="lede" style="margin-bottom:14px">From {fmt(P["n_all"])} Dream Menu interviews, September 2025 to {LAST_H}. Each card copies the figure with its source line.</p>
  <div class="grid pr-grid">{cards}</div>
  <p class="note" style="margin-top:12px">Glasgow&rsquo;s most-named venue is {E(top_v["n"])} ({100 * top_v["m"] / MK['city:Glasgow|United Kingdom']['mn']:.1f}% of the city&rsquo;s venue mentions). {E(gla_dish)} takes {gla_sh:.1f}% of Glasgow&rsquo;s venue mentions, against {gla_all:.1f}% across all markets. More on the <a href="/">food trends page</a>, the <a href="/analysis/cities">analysis</a> and the <a href="/rankings">rankings</a>.</p>
</div></section>
<section><div class="wrap">
  <h2 id="checked">Checked against outside research</h2>
  <p class="lede" style="margin-bottom:14px">{benchlib.headline()}. Each finding below is backed by a published source; quote both with their dates.</p>
  {benchlib.agree_list()}
  <p class="note"><a href="/analysis/trust#compare">Every comparison, including the local insights</a></p>
</div></section>
<section><div class="wrap prose">
  <h2 id="credit">How to credit</h2>
  <p>Please credit <b>Dream Menu (dream-menu.com)</b> and give the base and date, for example: <em>Source: Dream Menu, {fmt(P["n_all"])} interviews to {LAST_H}.</em> Link to the page the figure came from where you can.</p>
  <h2 id="method">The method in brief</h2>
  <p>Guests answer the same questions through Instagram: a starter, main, side, dessert and drinks, and the venue that does each best, plus a hidden gem and four debates. Answers are coded by hand to {len(C["c"])} dish categories. Venues are matched and placed on the map ({fmt(M["pinned"])} of {fmt(M["venues"])} pinned). It is qualitative fieldwork with a large base, not a statistically representative survey: guests are weighted towards Glasgow and towards people who work in or write about food. Movement over time is only called when it passes a two-proportion test. <a href="/how-it-works">Full method</a>.</p>
  <h2 id="assets">Logo and images</h2>
  <p><a href="/logo-256.png" download>Dream Menu badge (PNG, 256 px)</a> · <a href="/og.png" download>Share image (PNG)</a> · <a href="/map-preview.png" download>Venue map preview (PNG)</a></p>
  <h2 id="contact">Contact</h2>
  <p>Gordon Best, founder. <a href="mailto:{CONTACT}?subject=Press%20enquiry">{CONTACT}</a> · <a href="https://www.instagram.com/dream.menu/" rel="noopener" target="_blank">@dream.menu</a>. Interviews, custom cuts of the data and comment on the hospitality industry on request.</p>
  <h2 id="podcast">Podcast</h2>
  <p><b>Napkin Pitch</b> is the Dream Menu podcast, filmed at Anxious Pete's with Denis Fisher. Guests pitch their fantasy restaurant. Watch on <a href="https://www.youtube.com/@NapkinPitchPodcast" rel="noopener" target="_blank">YouTube</a> or listen on <a href="https://open.spotify.com/show/73JUCHe4JtVNfbvh6VyUuU" rel="noopener" target="_blank">Spotify</a>.</p>
</div></section>
<!--signup--><!--/signup-->
<script>document.querySelectorAll('.pr-copy').forEach(function(b){{b.addEventListener('click',function(){{var t=b.getAttribute('data-q');
(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){{b.textContent='Copied'}},function(){{prompt('Copy this line',t)}});setTimeout(function(){{b.textContent='Copy with source'}},2000)}})}})</script>'''

TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
head, foot = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
title, desc = 'Press kit | Dream Menu', f'Quotable figures from {fmt(P["n_all"])} Dream Menu interviews, how to credit them, the method in brief, logos and the press contact.'
head = re.sub(r'<title>[^<]*</title>', f'<title>{E(title)}</title>', head)
for prop in ('name="description"', 'property="og:description"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(desc), head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://www.dream-menu.com/press', head)
open('press.html', 'w', encoding='utf-8').write(head + '<main>\n' + body + '\n</main>' + foot)
print('wrote press.html:', [f[0] for f in FACTS])
# 7 Dec 2026: the same public facts for the "Did you know?" strip that dm-visual.js draws on the home, findings,
# where-to-eat and about pages (figures already public in the press kit; nothing from the partner files)
_pf = [{'b': re.sub('<[^>]+>', '', f[0]), 't': re.sub('<[^>]+>', '', html.unescape(f[1]) if 'html' in globals() else f[1])} for f in FACTS]
open('facts-public.js', 'w', encoding='utf-8').write('/* Public facts from the press kit (tools/build_press.py). */\nwindow.DM_FACTS=' + json.dumps(_pf, ensure_ascii=False, separators=(',', ':')) + ';\n')
