#!/usr/bin/env python3
"""The private overview for investors (18 Dec 2026): investor-brief-2026.html.

Shared by link only: it is not in the menus, the site index, the search or the sitemap, and it asks search engines
not to list it. It shows two things Gordon cleared for it: the scale of the data and the audience. Every count is
read from the live data files on each run, so it stays in step with the rest of the site. It names no partner and
no price, and it carries no finding (no dish share, no trend): only how much there is.

Run from the repository root, before tools/build_nav.py (tools/refresh_all.py does):  python3 tools/build_investor.py
"""
import glob, html, json, os, re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
E = html.escape
OUT = 'investor-brief-2026.html'
REACH = 'Nearly 8,000'          # followers across platforms, as given by Gordon on 18 Dec 2026 (not read from a data file)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def fmt(n):
    return f'{n:,}'


def nice(d):
    y, m, dd = d.split('-')
    return f"{int(dd)} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(m) - 1]} {y}"


D, P = load('dm-data.js', 'DM'), load('partner-data.js', 'DM_PARTNER')
M = D['meta']
V = [v for v in D['venues'] if v.get('m', 0) > 0]
n_all, last = P['n_all'], P['last']
qs, iq = P['trends']['s']['q'], P['extra']['interviews_q']
groups = [(g['g'], g['n']) for g in P['groups']]
gtot = sum(n for _, n in groups) or 1
city = Counter(v['c'] for v in V if v.get('c'))
top_c = city.most_common(6)
vtot = len(V) or 1
fresh = open('dm-fresh.js', encoding='utf-8').read()
aw = re.search(r"awards: \{ label: '[^']*', size: '([\d,]+) award winners'", fresh)
pages = dict(dish=len(glob.glob('trends/*.html')), venue=len(glob.glob('venue/*.html')),
             guide=len(glob.glob('city/*.html')) + len(glob.glob('area/*.html')),
             report=len(glob.glob('case-studies/*.html')) + len(glob.glob('report/*.html')) + len(glob.glob('quarterly/*.html')))

qmax = max(iq) or 1
cols = ''.join(
    f'<div class="ivb-col"><b>{fmt(n)}</b><i style="height:{max(4, round(100 * n / qmax))}%"></i><span>{E(q[5:])}<br>{E(q[:4])}</span></div>'
    for q, n in zip(qs, iq))
who = ''.join(
    f'<li><span class="l">{E(g)}</span><span class="t"><i style="width:{100 * n / max(x for _, x in groups):.1f}%"></i></span><span class="v">{100 * n / gtot:.0f}%</span></li>'
    for g, n in sorted(groups, key=lambda x: -x[1]))
GLOSS = {'Industry': 'chefs, owners and people who work in hospitality', 'Creators': 'food writers, photographers and creators',
         'Enthusiasts': 'people who simply love eating out'}
who_note = '; '.join(f'{g}: {GLOSS[g]}' for g, _ in sorted(groups, key=lambda x: -x[1]) if g in GLOSS)
where = ''.join(
    f'<li><span class="l">{E(c)}</span><span class="t"><i style="width:{100 * n / top_c[0][1]:.1f}%"></i></span><span class="v">{100 * n / vtot:.0f}%</span></li>'
    for c, n in top_c)
tiles = [
    (fmt(pages['dish']), 'dish and drink pages', 'Every dish guests name gets its own page: who orders it, where, and how it is moving.', '/trends'),
    (fmt(pages['venue']), 'venue pages', 'A page for each venue guests name most, with what it is known for.', '/rankings'),
    (fmt(pages['guide']), 'city and neighbourhood guides', 'Where each city eats, by course and by area.', '/cities'),
    (fmt(pages['report']), 'reports and editions', 'State of the Menu each quarter, the Insight Series and the yearly report.', '/report'),
]
tile_html = ''.join(f'<a class="ivb-tile" href="{u}"><b>{n}</b><span>{E(l)}</span><em>{E(d)}</em></a>' for n, l, d, u in tiles)
steps = [('We ask', 'One question: build your dream menu, one dish per course, from places you actually go.'),
         ('We map', 'Every place named goes on the map, beside award winners and guides.'),
         ('We read', 'Answers are tested against chance each quarter and checked against outside research.'),
         ('You act', 'Foodies find a table. Venues, suppliers and sponsors see what guests want next.')]
step_html = ''.join(f'<li class="hw-step"><span class="hw-n">{i}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(steps, 1))

body = f'''<section class="pg-hero"><div class="wrap">
<p class="eyebrow">Private overview · shared by link only</p>
<h1>What people who love food would order, measured</h1>
<p class="lede">Dream Menu asks chefs, creators and food lovers one question, then turns the answers into a live map and a weekly read of demand. This page shows how much there is.</p>
<div class="pg-facts"><div><b>{fmt(n_all)}</b><span>interviews</span></div><div><b>{fmt(M['venues'])}</b><span>venues named, all on the map</span></div><div><b>{fmt(M['mentions'])}</b><span>venue mentions</span></div><div><b>{fmt(M['cities'])}</b><span>cities in {M['countries']} countries</span></div></div>
<p class="pg-mut">Data from 1 September 2025 to {nice(last)}. Refreshed every week.</p>
</div></section>
<section class="ivb"><div class="wrap pg-grid">
<div class="card"><h2>Interviews by quarter</h2><div class="ivb-cols" role="img" aria-label="Interviews coded in each quarter: {E(', '.join(f'{q} {n}' for q, n in zip(qs, iq)))}">{cols}</div>
<p class="pg-mut">{fmt(sum(iq))} interviews with coded answers, by the quarter they were given. The latest quarter is still filling. The headline count of {fmt(n_all)} also includes festival specials.</p></div>
<div class="card"><h2>Who answers</h2><ol class="pg-bars">{who}</ol><p class="pg-mut">{E(who_note)}. Every trend is weighted so a change in who was asked is not read as a change in taste.</p></div>
<div class="card"><h2>Where the venues are</h2><ol class="pg-bars">{where}</ol><p class="pg-mut">Share of the {fmt(len(V))} venues guests have named. The rest are spread across {fmt(max(0, M['cities'] - len(top_c)))} more cities.</p></div>
<div class="card"><h2>Checked against the guides</h2><div class="pg-facts"><div><b>{aw.group(1) if aw else ''}</b><span>award winners on file, from MICHELIN to the World’s 50 Best</span></div><div><b>{fmt(len(qs))}</b><span>quarters of answers to compare</span></div></div><p class="pg-mut">Guest answers sit beside the guides and published research, so a finding can be checked from outside.</p></div>
</div></section>
<section class="ivb"><div class="wrap"><h2 class="pg-h2">What the answers power</h2><div class="ivb-tiles">{tile_html}</div>
<p class="pg-mut">Plus the <a href="/map">venue map</a>, the six-question <a href="/analysis">analysis</a>, an <a href="/generator">insights generator</a> and signed-in tools for partners.</p></div></section>
<section class="ivb"><div class="wrap"><h2 class="pg-h2">Audience and reach</h2>
<div class="pg-facts"><div><b>{REACH}</b><span>followers across platforms</span></div><div><b>Weekly</b><span>new interviews, published as an Instagram series</span></div><div><b>4 a year</b><span>State of the Menu, sent by email</span></div><div><b>Napkin Pitch</b><span>the podcast, on YouTube and Spotify</span></div></div>
</div></section>
<section class="ivb"><div class="wrap"><h2 class="pg-h2">How it works</h2><ol class="hw-steps ivb-steps">{step_html}</ol></div></section>
<section class="ivb"><div class="wrap"><div class="card ivb-cta"><h2>Talk to us</h2><p>Gordon Best, founder. <a href="mailto:contact.dreammenu@gmail.com">contact.dreammenu@gmail.com</a></p><p class="pg-mut">This page is not linked from the site. Please do not pass the link on without asking.</p></div></div></section>'''

TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
head, foot = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
title, desc = 'Dream Menu: private overview', 'The scale of the Dream Menu data and its audience. Shared by link only.'
head = re.sub(r'<title>[^<]*</title>', f'<title>{E(title)}</title><meta name="robots" content="noindex,nofollow">', head)
for prop in ('name="description"', 'property="og:description"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(desc), head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://www.dream-menu.com/investor-brief-2026', head)
if '/pages.css' not in head:   # the fact tiles, bars and cards are styled there
    head = head.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css"><link rel="stylesheet" href="/pages.css">', 1)
assert '/pages.css' in head
open(OUT, 'w', encoding='utf-8').write(head + '<main>\n' + body + '\n</main>' + foot)
assert '—' not in body
print(f'wrote {OUT}: {fmt(n_all)} interviews, {fmt(M["venues"])} venues, {M["cities"]} cities, {M["countries"]} countries; reach line "{REACH}"')
