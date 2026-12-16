#!/usr/bin/env python3
"""Writes /reports: one library page for every dated publication (the 2026 report, the Insight Series,
State of the Menu), kept apart from the live analysis at /analysis.

Run from the repository root after build_case_studies.py and build_quarterly.py, before build_nav.py:
    python3 tools/build_reports.py

The page shell (head, header, footer) is copied from privacy.html; build_nav.py then refreshes the
header and footer. Dates are read from the pages themselves, so they stay true after a rebuild.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
E = lambda x: html.escape(x, quote=True)


def text(fn):
    s = open(fn, encoding='utf-8').read()
    return s


def data_to(fn):
    m = re.search(r'[Dd]ata to (\d{1,2} [A-Z][a-z]+ 20\d\d)', text(fn))
    return m.group(1) if m else ''


T = text('privacy.html')
head = T[:T.index('</head>')]
head = re.sub(r'<title>.*?</title>', '<title>Reports | Dream Menu</title>', head)
DESC = 'Every Dream Menu publication in one place: State of the Menu each quarter and the Insight Series of commissioned reports.'
head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>Reports | Dream Menu', head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', r'\g<1>https://www.dream-menu.com/reports', head)
head = re.sub(r'<link rel="stylesheet" href="/explore[^"]*">\n?', '', head)
if '/pages.css' not in head:
    head += '<link rel="stylesheet" href="/pages.css">\n'
HEADER = T[T.index('<body'):T.index('<main')]
FOOTER = T[T.index('</main>') + len('</main>'):]

# ---- the three collections
# 8 Dec 2026 (Gordon: "rather than the report 2026, incorporate analysis into the best sections for the data"): the
# 2026 report's chapters were fixed at a spring data date. Each now forwards to the live section that carries the same
# analysis, refreshed with every batch of interviews.
REPORT = [('/findings', 'Key findings', 'The headline findings, rewritten at every refresh', False),
          ('/quarterly#operators', 'Operator pulse', 'Now in State of the Menu: the operator view', False),
          ('/city/glasgow', "Glasgow's dining landscape", 'Now the live Glasgow guide and its neighbourhoods', False),
          ('/analysis/demand', "What's on the menu", 'Now live: demand course by course', False),
          ('/analysis/openings#concept-gaps', 'Opportunities and concept gaps', 'Now live: nine gaps, scored on today&rsquo;s data', False),
          ('/forecasts', 'Trend forecasts', 'Now the forecasts to 2031', False)]
MOVED = {'operator-pulse': '/quarterly#operators', 'glasgow': '/city/glasgow', 'whats-on-the-menu': '/analysis/demand',
         'opportunities': '/analysis/openings#concept-gaps'}
for slug, to in MOVED.items():   # the old chapter addresses forward to the live sections
    open(f'report/{slug}.html', 'w', encoding='utf-8').write(
        f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>Moved | Dream Menu</title><meta name="robots" content="noindex">'
        f'<link rel="canonical" href="https://www.dream-menu.com{to.split("#")[0]}"><meta http-equiv="refresh" content="0; url={to}">'
        f'<script>location.replace({json.dumps(to)});</script></head><body><p>This page now lives, with current data, at '
        f'<a href="{to}">{to}</a>.</p></body></html>\n')
def _load(fn, var):
    t = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t[m.end():])[0]
_P, _D = _load('partner-data.js', 'DM_PARTNER'), _load('dm-data.js', 'DM')

cs = text('case-studies.html')
cs_date = data_to('case-studies.html')
cs_items = []
for m in re.finditer(r'<a[^>]+href="(/case-studies/[a-z0-9-]+)"[^>]*>(.*?)</a>', cs, re.S):
    u, inner = m.group(1), m.group(2)
    h = re.search(r'<h3[^>]*>(.*?)</h3>', inner, re.S)
    if not h or any(u == x[0] for x in cs_items):
        continue
    t = re.sub(r'<[^>]+>', '', h.group(1)).strip()
    num = re.search(r'No\. (\d+)', inner)
    cs_items.append((u, html.unescape(t).strip(), num.group(1) if num else ''))
cs_items.sort(key=lambda x: x[2])

qs = sorted(glob.glob('quarterly/20*.html'), reverse=True)
q_items = []
for fn in qs:
    k = os.path.basename(fn)[:-5]
    y, q = k.split('-')
    q_items.append((f'/quarterly/{k}', f'{q.upper()} {y}', data_to(fn)))

LOCK = '<svg class="rp-lock" viewBox="0 0 16 16" width="12" height="12" aria-label="Partners" role="img"><path fill="currentColor" d="M4 7V5a4 4 0 1 1 8 0v2h1v8H3V7h1Zm2 0h4V5a2 2 0 1 0-4 0v2Z"/></svg>'
FREE = '/case-studies/guests-and-critics'


def row(u, t, note='', lock=False):
    return f'<li><a href="{u}"><span>{E(t)}{" " + LOCK if lock else ""}</span>{f"<em>{E(note)}</em>" if note else ""}</a></li>'


body = f'''<!--library--><section class="rp-sec" id="library" aria-label="All reports"><div class="wrap">
<article class="rp-col">
<p class="rp-kick">Quarterly · Public</p>
<h2><a href="/quarterly">State of the Menu</a></h2>
<p>The public headlines each quarter: the dream menu right now, the debates, what guests want gone and the most-named venues.</p>
<ul class="rp-list">{row('/quarterly', 'Latest edition: ' + q_items[0][1], 'Data to ' + q_items[0][2] if q_items[0][2] else '')}</ul>
</article>
<article class="rp-col">
<p class="rp-kick">Commissioned reports · {len(cs_items)} reports · Data to {E(cs_date)}</p>
<h2><a href="/case-studies">Insight Series</a></h2>
<p>Reports that answer one commercial question each, for suppliers, operators, investors and the public sector. Most are provisional samples showing what a commissioned report looks like. All are free to read; the charts and data tables are for partners, so sign in to see them. <a href="/for-business">Commission a report</a>.</p>
<ul class="rp-list">{row('/case-studies', f'Browse all {len(cs_items)} reports, by reader', '')}{row(FREE, next((('No. ' + n + ' · ') if n else '') + t for u, t, n in cs_items if u == FREE), 'Free to read')}</ul>
</article>
</div></section><!--/library-->'''

CSS = '''<style>
.rp-sec .wrap{display:grid;grid-template-columns:1fr 1fr;gap:28px 36px;padding-top:32px;padding-bottom:48px}
.rp-col{border-top:3px solid var(--ink);padding-top:14px;min-width:0}
.rp-col.rp-wide{grid-column:1/-1}
.rp-kick{font:700 12px/1.3 var(--body);letter-spacing:.05em;text-transform:uppercase;color:var(--muted,#666);margin:0 0 6px}
.rp-col h2{margin:0 0 8px;font-size:26px}
.rp-col h2 a{color:inherit;text-decoration:none;box-shadow:inset 0 -3px 0 var(--gold)}
.rp-col>p{max-width:68ch;margin:0 0 14px}
.rp-list{list-style:none;margin:0;padding:0}
.rp-list li{border-top:1px solid var(--rule)}
.rp-list a{display:flex;justify-content:space-between;gap:12px;padding:11px 0;color:var(--ink);text-decoration:none;font-weight:600}
.rp-list a:hover span{text-decoration:underline;text-decoration-color:var(--gold);text-decoration-thickness:2px}
.rp-list em{font-style:normal;font-weight:500;color:var(--muted,#666);white-space:nowrap;font-size:14px}
.rp-grid{display:grid;grid-template-columns:1fr 1fr;column-gap:36px}
.rp-lock{vertical-align:-1px;opacity:.6}
@media (max-width:760px){.rp-sec .wrap,.rp-grid{grid-template-columns:1fr}.rp-list a{flex-direction:column;gap:2px}}
</style>
'''
# One Reports page (24 Nov 2026): the library sits at the top of /report, under its hero; /reports redirects there.
rp = open('report.html', encoding='utf-8').read()
rp = re.sub(r'<!--library-->.*?<!--/library-->\s*', '', rp, flags=re.S)
rp = re.sub(r'<section><div class="wrap"><div class="callout signin">.*?</section>\s*', '', rp, count=1, flags=re.S)   # old "chapters need the password" note
rp = re.sub(r'<style id="rp-css">.*?</style>\s*', '', rp, flags=re.S)
rp = rp.replace('</head>', CSS.replace('<style>', '<style id="rp-css">', 1) + '</head>', 1)
rp = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + DESC, rp)
rp = re.sub(r'<title>[^<]*</title>', '<title>Reports and briefings | Dream Menu</title>', rp, count=1)
rp = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>Reports and briefings | Dream Menu', rp)
# the page: a live hero, the library and the sponsor note; the 2026 report's static findings and chapters are retired
m = re.search(r'<section class="navyband">.*?</section>\s*', rp, re.S)
sp = re.search(r'<section id="sponsor">.*?</section>\s*', rp, re.S)
_q = len([x for x in _P['extra']['interviews_q'] if x])
hero = ('<section class="navyband"><div class="wrap">\n  <div class="eyebrow">Reports and briefings</div>\n  <h1>Every Dream Menu publication, <em>kept current</em></h1>\n'
        '  <p class="lede">State of the Menu each quarter and the Insight Series of commissioned reports. The findings behind them live in the analysis, which refreshes with every interview.</p>'
        f'<div class="facts"><div><b>{_P["n_all"]:,}</b><span>interviews</span></div><div><b>{_D["meta"]["venues"]:,}</b><span>venues named</span></div>'
        f'<div><b>{_q}</b><span>quarters tracked</span></div><div><b>{len(cs_items)}</b><span>Insight Series reports</span></div></div>\n</div></section>\n')
main_a, main_b = rp.index('<main'), rp.index('</main>')
main_open = rp[main_a:rp.index('>', main_a) + 1]
rp = rp[:main_a] + main_open + '\n' + hero + body + '\n' + rp[main_b:]   # partnership and independence now on /about
open('report.html', 'w', encoding='utf-8').write(rp)

# the about page carries the partnership and independence note (8 Dec 2026, from the retired 2026 report)
import sys as _s; _s.path.insert(0, os.path.join(ROOT, 'tools'))
import r26
ab = open('about.html', encoding='utf-8').read()
ab = re.sub(r'<!--r26-about-->.*?<!--/r26-about-->', '', ab, flags=re.S)
k = ab.rfind('<section', 0, ab.find('Get in touch'))
ab = ab[:k] + r26.about_more() + '\n' + ab[k:]
open('about.html', 'w', encoding='utf-8').write(ab)
print('library written into report.html |', len(REPORT), 'report pages,', len(q_items), 'quarterly editions,', len(cs_items), 'Insight Series reports')
