#!/usr/bin/env python3
"""Writes the three hub pages (2 Dec 2026 restructure):

  /findings  Trends and insights: the start page for the trade (this quarter, the six questions,
             dish trends, reports and briefings, the interest filter, tools and ways to work with us)
  /eat       Where to eat: the start page for foodies (map, dietary picks, most-named places, city and
             neighbourhood guides, the great debates, guilty pleasures and bin it, ways to join in)
  /explore   Site index: every page on the site, grouped the same way as the header menus

Run after build_home.py and before build_info.py (which adds the debate note on /eat) and build_nav.py (which adds the header and footer):
  python3 tools/build_hubs.py
"""
import ast, glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_nav as N   # the page list (ITEMS, GROUPS, SUB); main() only runs from the command line

E = lambda x: html.escape(str(x), quote=True)


def load(fn):
    t = open(fn, encoding='utf-8').read()
    return json.JSONDecoder().raw_decode(t[t.index('=') + 1:])[0]


P, D = load('partner-data.js'), load('dm-data.js')
M = D['meta']
SC = json.load(open('tools/data/static-counts.json', encoding='utf-8'))
N_ALL = f"{P['n_all']:,}"

# The debate cards and comfort lists use exactly the same code as refresh_static.py, so the figures match
_src = open('tools/refresh_static.py', encoding='utf-8').read()
_ns = {'re': re, 'html': html, 'P': P, 'SC': SC, 'N_ALL': N_ALL}
for node in ast.parse(_src).body:
    if isinstance(node, ast.FunctionDef) and node.name in ('dcount', 'debates_home', 'rank_list'):
        exec(compile(ast.Module([node], []), 'refresh_static', 'exec'), _ns)
    elif isinstance(node, ast.Assign) and any(getattr(t, 'id', '') in ('fmt', 'pc1', 'HOME_NAME', 'hn') for t in node.targets):
        exec(compile(ast.Module([node], []), 'refresh_static', 'exec'), _ns)
debates_html, rank_list = _ns['debates_home'](), _ns['rank_list']

ARR = '<span aria-hidden="true">&rarr;</span>'
ICON = {   # same line style as dm-visual.js
 'map': '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2Z"/><path d="M9 4v14M15 6v14"/>',
 'city': '<path d="M3 21h18M5 21V8l5-3v16M10 21V3h9v18M13 7h3M13 11h3M13 15h3"/>',
 'rank': '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0Z"/><path d="M17 5h3a3 3 0 0 1-3 4M7 5H4a3 3 0 0 0 3 4"/>',
 'leaf': '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19 13 11"/>',
 'menu': '<path d="M6 3h12v18H6z"/><path d="M9 8h6M9 12h6M9 16h4"/>',
 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z"/>',
 'chef': '<path d="M6 14a4 4 0 1 1 1.5-7.7 4.5 4.5 0 0 1 9 0A4 4 0 1 1 18 14v6H6Z"/><path d="M6 17h12"/>',
 'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
 'phone': '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>',
 'chart': '<path d="M3 20h18M6 16v-5M11 16V7M16 16v-8M21 16V4"/>',
 'up': '<path d="M3 17 9 11l4 4 8-8"/><path d="M15 7h6v6"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
 'bulb': '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3Z"/>',
 'doc': '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h8M9 17h6"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
 'tool': '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4L15 12l-3-3Z"/>',
 'hand': '<path d="M3 12h4l3-3h4a2 2 0 0 1 0 4h-3"/><path d="M7 12v7h7l6-6a2 2 0 0 0-3-3l-3 3"/>',
 'quote': '<path d="M5 11h5v7H4v-5a6 6 0 0 1 6-6M15 11h5v7h-6v-5a6 6 0 0 1 6-6"/>',
 'glass': '<path d="M8 3h8l-1 8a3 3 0 0 1-6 0Z"/><path d="M12 14v7M8 21h8"/>',
}
ico = lambda k: f'<span class="hb-ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICON[k]}</svg></span>'


def card(icon, tag, title, body, href, more, extra=''):
    return (f'<article class="hb-card">{ico(icon)}<p class="hb-tag">{tag}</p><h3><a href="{href}">{title}</a></h3>'
            f'<p>{body}</p>{extra}<a class="hb-more" href="{href}" tabindex="-1" aria-hidden="true">{more} {ARR}</a></article>')


def sec(id_, eyebrow, title, lede, inner, alt=False):
    return (f'<section class="h-sec{" alt" if alt else ""}" id="{id_}"><div class="wrap">'
            f'<div class="h-head"><div class="eyebrow">{eyebrow}</div><h2 id="{id_}-h">{title}</h2>'
            + (f'<p class="lede">{lede}</p>' if lede else '') + f'</div>\n{inner}\n</div></section>\n')


def shell(path, title, desc, main, extra_head=''):
    src = open('cities.html', encoding='utf-8').read()
    head, rest = src.split('<header class="top">', 1)
    head = re.sub(r'<title>.*?</title>', f'<title>{E(title)} | Dream Menu</title>', head, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(desc), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title) + ' | Dream Menu', head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com' + path, head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
    head = head.replace('<link rel="stylesheet" href="/pages.css">', '<link rel="stylesheet" href="/pages.css">\n<link rel="stylesheet" href="/home.css">' + extra_head, 1)
    hdr = '<header class="top">' + rest.split('</header>', 1)[0] + '</header>'
    foot = '<footer class="foot">' + rest.split('<footer class="foot">', 1)[1]
    fn = path.lstrip('/') + '.html'
    if os.path.exists(fn):   # keep the header and footer build_nav.py last wrote
        old = open(fn, encoding='utf-8').read()
        if '<header class="top">' in old and '<footer class="foot">' in old:
            hdr = '<header class="top">' + old.split('<header class="top">', 1)[1].split('</header>', 1)[0] + '</header>'
            foot = '<footer class="foot">' + old.split('<footer class="foot">', 1)[1]
    page = head + hdr + f'\n<main class="pg hub" id="main">\n{main}</main>\n' + foot
    open(fn, 'w', encoding='utf-8').write(page)
    return fn


def hero(eyebrow, h1, lede, ctas):
    return (f'<section class="pg-hero hb-hero"><div class="wrap"><p class="eyebrow">{eyebrow}</p><h1>{h1}</h1>'
            f'<p class="lede">{lede}</p><div class="h-ctas">{ctas}</div></div></section>\n')


# ------------------------------------------------------------------ /eat
def venue_link(v):
    slug = re.sub(r'-x$', '', v['i'])
    return f'/venue/{slug}' if os.path.exists(f'venue/{slug}.html') else f'/map#venue-{v["i"]}'


def eat():
    vs = sorted(D['venues'], key=lambda v: -int(v.get('g') or 0))
    top = vs[:10]
    named_cities = sorted({v['c'] for v in D['venues'] if v.get('c')})
    rows = ''.join(f'<li><span class="r">{i}</span><span class="t"><a href="{venue_link(v)}">{E(v["n"])}</a>'
                   f'<small>{E(v.get("c") or "")}</small></span><span class="v">{int(v["g"])} guest{"" if int(v["g"]) == 1 else "s"}</span></li>'
                   for i, v in enumerate(top, 1))
    cities_src = open('cities.html', encoding='utf-8').read()
    m = re.search(r'<div class="ct-grid">(.*?)</div>', cities_src, re.S)   # the cards are <a> elements, so the first </div> closes the grid
    cgrid = m.group(0) if m else ''
    if not cgrid:
        raise SystemExit('build_hubs: city cards not found on cities.html')
    areas = []
    for fn in sorted(glob.glob('area/*.html')):
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', open(fn, encoding='utf-8').read(), re.S)
        name = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else fn
        name = re.sub(r'\s*[:,]\s*where foodies eat.*$', '', name, flags=re.I)
        city = 'Glasgow' if '/glasgow-' in fn else 'Edinburgh'
        areas.append((city, name, '/' + fn[:-5]))
    area_html = ''.join(
        f'<div class="hb-areas"><b>{c}</b>' + ''.join(f'<a href="{u}">{E(re.sub(r",? (Glasgow|Edinburgh)$", "", n))}</a>' for cc, n, u in areas if cc == c) + '</div>'
        for c in ('Glasgow', 'Edinburgh'))
    diet = ''.join(f'<a class="hb-chip" href="/map?diet={k}">{l}</a>' for k, l in
                   (('vegan', 'Vegan'), ('vegetarian', 'Vegetarian'), ('gluten-free', 'Gluten free'), ('halal', 'Halal')))
    diet += '<a class="hb-chip" href="/map?diet=vegan&amp;dedicated=1">Fully vegan only</a>'

    main = hero('For foodies', 'Where to eat, <em>chosen by foodies</em>',
                f'Every place here was named by someone asked for their dream menu: {N_ALL} interviews, {M["venues"]:,} venues in {M["cities"]} cities. '
                'No critics, no paid placements, just the places people actually go back to.',
                '<a class="btn gold" href="/map">Open the venue map</a><a class="btn ghost" href="#cities">City guides</a>')
    main += sec('find', 'Find a place', 'Three ways to <em>find your next table</em>', '',
        '<div class="hb-grid hb-3">'
        + card('map', 'Venue map', 'The venue map', f'{M["venues"]:,} venues guests have named, all on one map, with award winners, Dream Menu&rsquo;s own list and a filter for every dish, course and diet.', '/map', 'Open the map',
               '<a class="hb-pic" href="/map" tabindex="-1" aria-hidden="true"><img src="/map-card.webp" alt="" width="640" height="431" loading="lazy"></a>')
        + card('city', 'City guides', 'City and neighbourhood guides', 'Most named, hidden gems, award holders and what each city orders more than anywhere else.', '#cities', 'See every city')
        + card('rank', 'Rankings', 'The rankings', 'The venues guests name most, by market, course, dish and drink. Pick a dish and see who does it best.', '/rankings', 'See the rankings')
        + '</div>'
        + f'<div class="hb-diet" id="diet">{ico("leaf")}<div><h3>Eating vegan, vegetarian, gluten free or halal?</h3>'
          '<p>Each venue has been checked against its own menu, reviews and specialist guides. Pick one and the map shows only the places that fit. Always confirm with the venue.</p>'
          f'<p class="hb-chips">{diet}</p></div></div>')
    main += sec('top', 'Most named', 'The places foodies <em>name most</em>',
        'Ranked by how many guests chose a dish there for their dream menu. Every venue has its own page with the dishes and the words guests used.',
        f'<ol class="rk hb-rk">{rows}</ol><p class="hb-foot"><a class="btn dark" href="/rankings">Full rankings</a> <a href="/rankings">By dish, course or city {ARR}</a></p>', alt=True)
    # Who does each favourite best? (6 Dec 2026): the foodie side of Question four. A dish has a clear favourite when one
    # venue holds a fifth or more of the venue mentions for it; otherwise it is still up for grabs.
    try:
        _ow = json.load(open('tools/data/openings.json', encoding='utf-8')).get('owners') or []
    except (OSError, ValueError):
        _ow = []
    if _ow:
        def _slug(l):
            return re.sub(r'[^a-z0-9]+', '-', l.lower()).strip('-')
        def _row(d):
            clear = d['lead_s'] >= 20
            where = f' <small>{E(d["lead_c"])}</small>' if d['lead_c'] and d['lead_c'] not in d['lead'] else ''
            verdict = (f'<b class="ow-y">Clear favourite</b> {E(d["lead"])}{where} takes {d["lead_s"]}% of the mentions' if clear
                       else f'<b class="ow-n">Up for grabs</b> {d["nv"]} places named; {E(d["lead"])}{where} leads with {d["lead_s"]}%')
            return (f'<li><a href="/trends/{_slug(d["l"])}">{E(d["l"])}</a><span>{verdict}</span></li>')
        main += sec('best', 'Who does it best', 'The favourite dishes, <em>and who owns them</em>',
            'For each of the dishes guests want most: is there one place everyone names, or is it still up for grabs? Open a dish for every venue guests named.',
            '<ul class="hb-own">' + ''.join(_row(d) for d in _ow[:10]) + '</ul>'
            '<p class="hb-foot"><a href="/analysis/openings#owners">Why it matters to the people who run them ' + ARR + '</a></p>')
    main += sec('cities', 'City guides', 'Where foodies eat, <em>city by city</em>',
        'A guide opens once guests have named five places in a city. Glasgow and Edinburgh also have neighbourhood guides.',
        cgrid + f'<h3 class="hb-h3" id="areas">Neighbourhood guides</h3>{area_html}')
    main += sec('fun', 'The fun stuff', 'Settled, <em>more or less</em>',
        'Every interview ends with the questions that divide a dinner table, then a confession and a complaint.',
        debates_html
        + '<div class="hb-grid hb-2 hb-lists">'
          f'<article class="hb-list"><h3>Guilty pleasures</h3><p class="sub">Comfort food guests admit to, as a share of all interviews</p>{rank_list(P["extra"]["guilty"])}</article>'
          f'<article class="hb-list"><h3>Bin it</h3><p class="sub">Trends guests would happily see go, as a share of all interviews</p>{rank_list(P["extra"]["bin"])}</article></div>'
          '<p class="hb-foot"><a href="/trends">Look up any dish and see where to get it ' + ARR + '</a></p>', alt=True)
    main += sec('join', 'Join in', 'Add your own <em>dream menu</em>',
        'Dream Menu is built from answers like yours. Play with the data, read the specials, or take part.',
        '<div class="hb-grid hb-3">'
        + card('menu', 'Play', 'Build your dream menu', 'Pick six courses, see what share of guests agree and which city you eat like.', '/my-dream-menu', 'Build mine')
        + card('glass', 'Specials', 'Fringe, Cocktail and Sandwich', 'Themed editions: late-night food after the shows, the drinks bartenders order, the sandwiches Scotland dreams of.', '/specials', 'Read the specials')
        + card('chef', 'From the kitchen', 'From the kitchen', 'Caf&eacute;s, restaurants and bars describe their own menus in three words, with advice for anyone who cooks.', '/from-the-kitchen', 'Read them')
        + card('hand', 'Take part', 'Share your dream menu', 'Five courses and the places that do them best. Every answer goes on the map and into the trends.', '/take-part', 'Take part')
        + card('phone', 'On your phone', 'Get the app', 'Add Dream Menu to your home screen: free, no app store, works offline.', '/app', 'Get the app')
        + card('mic', 'Listen', 'The Napkin Pitch podcast', 'Conversations with the people behind the food, on YouTube and Spotify.', '/about', 'About Dream Menu')
        + '</div>')
    return shell('/eat', 'Where to eat: places chosen by foodies',
                 f'The venue map, city and neighbourhood guides, the most-named places, dietary picks and the great debates, from {N_ALL} Dream Menu interviews.', main)


# ------------------------------------------------------------------ /findings
def findings():
    ix = open('index.html', encoding='utf-8').read()
    now = []
    for m in re.finditer(r'<article class="hf-card( hf-ext)?">(.*?)</article>', ix[ix.find('id="now"'):ix.find('</section>', ix.find('id="now"'))], re.S):
        b = m.group(2)
        tag = re.search(r'<div class="hf-tag">(.*?)</div>', b, re.S)
        h3 = re.search(r'<h3>(.*?)</h3>', b, re.S)
        lk = re.search(r'<a class="hf-more" href="([^"]+)"', b)
        do = re.search(r'<p class="hf-do">(?:<b>.*?</b>)?(.*?)</p>', b, re.S)
        if h3 and lk:
            now.append(f'<li class="{"ext" if m.group(1) else ""}"><a href="{lk.group(1)}"><small>{tag.group(1) if tag else ""}</small><b>{h3.group(1)}</b>'
                       + (f'<span>{re.sub(r"<[^>]+>", "", do.group(1)).strip()}</span>' if do else '') + '</a></li>')
    n_rep = len(N.children('b9'))
    def _ans(slug):
        """The answer each question page gives right now (its section headline), so the hub reads as the story."""
        try:
            h = open(f'analysis/{slug}.html', encoding='utf-8').read()
            m = re.search(r'<h2 class="iv-title"[^>]*>(.*?)</h2>', h, re.S)
            a = re.sub(r'<[^>]+>', '', m.group(1)).replace('&nbsp;', '').strip() if m else ''
            return a if len(a) > 3 else ''
        except OSError:
            return ''
    q = [('chart', '1', 'What do guests want?', 'Every course ranked, the dish life cycle, the staples, and demand against what menus actually list.', '/analysis/demand', _ans('demand')),
         ('up', '2', 'What is changing?', 'How far each course has moved against chance, the risers and fallers, and the drinks baseline.', '/analysis/change', _ans('change')),
         ('pin', '3', 'Where does it differ?', 'What each city names more than everywhere else, and where guests and the critics part ways.', '/analysis/cities', _ans('cities')),
         ('bulb', '4', 'Where are the openings?', 'The dessert gap, dishes nobody owns, comfort against dream, the price of a dream, trade against public, how guests build the meal and what they drink with it.', '/analysis/openings', _ans('openings')),
         ('check', '5', 'Can we trust it?', 'Dream Menu against national polls, menu trackers and sales data, with every source named.', '/analysis/trust', _ans('trust')),
         ('hand', '6', 'What should I do?', 'The evidence read for venues, suppliers, investors and press, one action at a time.', '/operators#evidence', '')]
    qhtml = '<div class="hb-grid hb-3">' + ''.join(
        f'<article class="hb-card hb-q">{ico(i)}<p class="hb-tag">Question {n}</p><h3><a href="{u}">{t}</a></h3>'
        + (f'<p class="hb-ans"><b>The answer:</b> {a}</p>' if a else '') + f'<p>{d}</p><a class="hb-more" href="{u}" tabindex="-1" aria-hidden="true">Read it {ARR}</a></article>'
        for i, n, t, d, u, a in q) + '</div>'
    latest = sorted(glob.glob('quarterly/*.html'))[-1][:-5] if glob.glob('quarterly/*.html') else 'quarterly'
    main = hero('For the hospitality trade', 'Trends and insights, <em>straight from the table</em>',
                f'What {N_ALL} chefs, creators and foodies want to eat and drink, where they go for it, and how it moves quarter by quarter. '
                'Changes are tested against chance and checked against outside research. Every finding ends with what to do about it.',
                '<a class="btn gold" href="/analysis/demand">Read the findings</a><a class="btn ghost" href="/analysis/partner">Partner briefing</a>')
    if now:
        main += sec('brief', 'This quarter', 'This quarter <em>in brief</em>',
                    'The headline findings right now. Grey is an outside source, kept apart as a challenge to our own data.',
                    f'<ol class="hb-brief">{"".join(now)}</ol>')
    main += sec('questions', 'The findings', 'Six questions, <em>answered in order</em>',
                'Read them in order and they tell one story: what guests want, how it is moving, where it differs, where the gaps are, why you can trust it, and what to do. The text is free to read; partners also see the charts.',
                qhtml + '<div class="hb-band">' + ico('menu') + '<div><h3><a href="/trends">Dish trends</a></h3><p>A page for every dish and drink we track: its share, where guests go for it, which markets name it most and whether it is rising.</p></div>'
                '<form class="hb-search" role="search" action="/trends"><input type="search" data-search-input placeholder="Look up a dish: scallops, tiramisu, negroni&hellip;" aria-label="Look up a dish" autocomplete="off"></form></div>', alt=True)
    # 6 Dec 2026: the hospitality playbooks (Insight Series No. 17), benchmarked against the findings above
    main += sec('playbooks', 'Benchmark', 'The hospitality playbooks, <em>tested</em>',
                'Danny Meyer, Will Guidara, the Ritz-Carlton, Four Seasons, Chip Conley, Marriott, Disney, Ray Kroc, Fred Reichheld and Pine and Gilmore wrote the rules the trade lives by. We set eight of their lessons against what Scottish guests choose.',
                '<div class="hb-grid hb-3">'
                + card('star', 'Lesson 1', 'Be remembered', 'Guests name a place for half their starters and mains but only a third of desserts: memory fades at the end of the meal.', '/case-studies/playbooks#remembered', 'The evidence')
                + card('bulb', 'Lesson 2', 'Invest in the last impression', 'Guidara&rsquo;s 5% belongs on the dessert, the course menus give the least room.', '/case-studies/playbooks#last', 'The evidence')
                + card('chart', 'Lesson 3', 'Scale the essential', 'Meyer&rsquo;s test fails at the main: menus list far more mains than guests need.', '/case-studies/playbooks#essential', 'The evidence')
                + card('star', 'Lesson 6', 'Earn the 5%', 'Under cost pressure, cut what guests do not notice and protect what they remember.', '/case-studies/playbooks#discipline', 'The evidence')
                + card('bulb', 'Lesson 7', 'Hold the basics everywhere', 'Kroc&rsquo;s Quality, Service, Cleanliness and Value: nine in ten rated venues guests name pass their hygiene inspection.', '/case-studies/playbooks#value', 'The evidence')
                + card('chart', 'Lesson 8', 'Earn the recommendation', 'Reichheld&rsquo;s ultimate question: guests remember many places and recommend few.', '/case-studies/playbooks#recommend', 'The evidence')
                + '</div><p class="hb-foot"><a class="btn gold" href="/case-studies/playbooks">Eight lessons and the scorecard</a></p>', alt=True)
    main += sec('forecast', 'Forecasts', 'What guests will order <em>next</em>',
                'Dish projections, city forecasts to 2030, the ten forces to 2031 and the niche items most likely to cross over, all on one page.',
                '<div class="hb-grid hb-4">'
                + card('up', 'Dishes', 'Dish projections', 'Where each clear mover is heading over the next three quarters.', '/forecasts#dishes', 'Dish forecasts')
                + card('city', 'Cities', 'Glasgow and Edinburgh to 2030', 'What each city orders next and where the scene is moving.', '/forecasts#cities', 'City forecasts')
                + card('bulb', 'Long range', 'Ten forces to 2031', 'Weight-loss drugs, less drinking, levies and the turn to fish and vegetables.', '/case-studies/ten-forces', 'The ten forces')
                + card('star', 'Next wave', 'The edge of the menu', '26 niche items on an adoption curve, with timing.', '/case-studies/edge-of-the-menu', 'Items to watch')
                + '</div><p class="hb-foot"><a class="btn gold" href="/forecasts">All forecasts</a></p>')
    main += sec('reports', 'Reports and briefings', 'Dated publications, <em>to read and share</em>',
                'The live findings above update as interviews come in. These are fixed editions you can cite.',
                '<div class="hb-grid hb-4">'
                + card('doc', 'Every quarter', 'State of the Menu', 'The quarter in food and drink, with an email edition four times a year.', '/' + latest, 'Latest edition')
                + card('doc', 'Annual', 'Report 2026', 'Seven key findings, the operator pulse, Glasgow&rsquo;s dining landscape and the opportunities, produced with Dunns Food &amp; Drinks.', '/report', 'Read the report')
                + card('doc', f'{n_rep} reports', 'Insight Series', 'Deep dives on seafood, steak, dessert, drinks, neighbourhoods and the forecasts to 2031. Free to read; partners see the charts.', '/case-studies', 'Browse the series')
                + card('lock', 'Partners', 'Partner briefing', 'Clear movers, a call for every category, the venues to call and a score for every dish. Charts unlock at sign-in.', '/analysis/partner', 'Open the briefing')
                + '</div>', alt=True)
    main += sec('need', 'By what you need', 'Start from <em>your question</em>',
                'Pick a topic and we&rsquo;ll list the pages that answer it, best first.', '<div data-interest="home"></div>')
    main += sec('work', 'Put it to work', 'Tools and <em>ways to work with us</em>', '',
                '<div class="hb-grid hb-4">'
                + card('tool', 'For venues', 'Check my menu', 'Tick the dishes you serve and see how much of what guests want you cover.', '/menu-check', 'Check mine')
                + card('tool', 'For venues', 'Operator toolkit and tested ideas', 'Calculators, a menu matrix, checklists and 20 ideas scored against the research.', '/operators', 'Open the toolkit')
                + card('hand', 'For suppliers and sponsors', 'Ways to work with us', 'A quarterly partner briefing, commissioned reports on your own question, sponsorship or a Restaurant MOT.', '/for-business', 'See the options')
                + card('quote', 'For press', 'Press kit', 'Figures to quote, how to credit them, the method and logos.', '/press', 'Open the press kit')
                + '</div>', alt=True)
    return shell('/findings', 'Trends and insights for hospitality',
                 f'UK hospitality trends from {N_ALL} Dream Menu interviews: what guests want, what is changing, where it differs, how it compares, and what to do.',
                 main, '\n<script src="/interest.js" defer></script>')


# ------------------------------------------------------------------ /forecasts
def _answer(fn):
    """The one-sentence answer and the three headline numbers from an Insight Series report."""
    h = open(fn, encoding='utf-8').read()
    a = re.search(r'<div class="cs-answer"><small>[^<]*</small><p>(.*?)</p>', h, re.S)
    msgs = re.findall(r'<li><span class="n">(.*?)<small>(.*?)</small></span><h3>(.*?)</h3><p>(.*?)</p></li>', h[h.find('cs-msgs'):h.find('</ul>', h.find('cs-msgs'))], re.S)
    return (a.group(1) if a else ''), msgs


def _fc_card(slug, tag, title, more):
    ans, msgs = _answer(f'case-studies/{slug}.html')
    nums = ''.join(f'<li><b>{n}</b><small>{u}</small><span>{t}</span></li>' for n, u, t, _ in msgs[:3])
    return (f'<article class="fc-card"><p class="hb-tag">{tag}</p><h3><a href="/case-studies/{slug}">{title}</a></h3>'
            f'<p class="fc-ans">{ans}</p><ul class="fc-nums">{nums}</ul><a class="hb-more" href="/case-studies/{slug}">{more} {ARR}</a></article>')


def forecasts():
    rep = open('report/opportunities.html', encoding='utf-8').read()
    i = rep.find('id="forecasts"')
    cols = re.findall(r'<div class="card"><div class="eyebrow">(.*?)</div><ul class="plain">(.*?)</ul>', rep[i:i + 6000], re.S)
    rcols = ''.join(f'<article class="hb-list"><h3>{E(html.unescape(t))}</h3><ul class="fc-list">'
                    + ''.join(f'<li>{li}</li>' for li in re.findall(r'<li>(.*?)</li>', body, re.S)[:6]) + '</ul></article>' for t, body in cols[:3])
    main = hero('Trends &amp; insights &middot; Forecasts', 'Forecasts: <em>what guests will order next</em>',
                'Every forward look on Dream Menu in one place: which dishes are heading up or down, what Glasgow and Edinburgh will order by 2030, '
                'the ten forces reshaping eating out to 2031 and the niche items most likely to cross over. Each forecast says how it was made and what would change it.',
                '<a class="btn gold" href="#dishes">Dish forecasts</a><a class="btn ghost" href="#cities">City forecasts to 2030</a>')
    main += sec('dishes', 'Dish forecasts', 'Which dishes are <em>heading up or down</em>',
        'Built from the quarterly interviews. A dish only counts as rising or falling when its move passes a test against chance; the projection then runs the recent trend forward three quarters, damped, with a planning range that widens the further out it looks.',
        '<div class="hb-grid hb-3">'
        + card('up', 'Partners &middot; projections', 'Dish projections, three quarters ahead', 'Where each clear mover is heading, with its planning range, and which moves are real (the 95% range for every dish). Text free to read; the charts unlock at sign-in.', '/analysis/partner#confidence-sec', 'Open the projections')
        + card('chart', 'Free &middot; life cycle', 'Dish life cycle: emerging to fading', 'Every course&rsquo;s top dishes sorted into emerging, growing, established and fading, plus the staples that hold their share every quarter.', '/analysis/demand#life', 'See the life cycle')
        + card('menu', 'Free &middot; one page per dish', 'Is it rising? Dish by dish', 'Every dish and drink has its own page: its share, where guests go for it and which markets name it most. Partners also see its quarterly trend and score.', '/trends', 'Look up a dish')
        + '</div>')
    main += sec('cities', 'City forecasts', 'Glasgow and Edinburgh <em>to 2030</em>',
        'Two city forecasts from the Insight Series: what each city orders next, where the scene is moving, and three ways it could go.',
        '<div class="hb-grid hb-2">' + _fc_card('glasgow-2030', 'Insight Series &middot; city forecast', 'Glasgow to 2030', 'Read the Glasgow forecast')
        + _fc_card('edinburgh-2030', 'Insight Series &middot; city forecast', 'Edinburgh and Scotland to 2030', 'Read the Edinburgh forecast') + '</div>', alt=True)
    main += sec('forces', 'Long-range forecasts', 'The forces and <em>the next wave</em>',
        'The bigger picture: what will reshape eating out by 2031, and which niche items are most likely to reach mainstream menus, and when.',
        '<div class="hb-grid hb-2">' + _fc_card('ten-forces', 'Insight Series &middot; to 2031', 'Ten forces to 2031', 'Read the ten forces')
        + _fc_card('edge-of-the-menu', 'Insight Series &middot; adoption curve', 'The edge of the menu: 26 items to watch', 'See all 26 items') + '</div>')
    if rcols:
        main += sec('report', 'Report 2026', 'Trend forecasts: <em>now, next and later</em>',
            'From the 2026 report: the trends already here, the ones expected between 2027 and 2030, and the longer shifts. The first six of each list are shown.',
            f'<div class="hb-grid hb-3">{rcols}</div><p class="hb-foot"><a class="btn dark" href="/report/opportunities#forecasts">The full forecast lists</a></p>', alt=True)
    main += sec('method', 'How we forecast', 'How the forecasts <em>are made</em>', '',
        '<div class="fc-method"><p><b>Dish projections</b> use a recency-weighted trend on each dish&rsquo;s quarterly share, damped so it flattens over time, with a planning range that widens each quarter. They are for sizing orders and planning menus, not promises.</p>'
        '<p><b>City and long-range forecasts</b> combine the interview trend with dated outside events (levies, licensing, costs, new openings) and set out three scenarios. Each report ends with &ldquo;What would change our view&rdquo;.</p>'
        '<p><b>Every forecast is re-run each quarter</b> as new interviews come in. See <a href="/analysis/trust">Can we trust it?</a> for how Dream Menu compares with outside research.</p></div>')
    return shell('/forecasts', 'Forecasts: what guests will order next',
                 'Dish projections, city forecasts to 2030, ten forces to 2031 and the niche items to watch, from Dream Menu interviews.', main)


# ------------------------------------------------------------------ /explore
def explore():
    out = [hero('Site index', 'Everything on <em>Dream Menu</em>',
                'Every page on the site, grouped the same way as the menus at the top. Looking for one thing? Press / to search.', '')]
    out[0] = out[0].replace('<div class="h-ctas"></div>', '')
    out.append('<section class="h-sec"><div class="wrap hb-index">')
    for g, lab, land, summ in N.GROUPS:
        if g not in N.SUB:
            continue
        out.append(f'<div class="hb-ig" id="i-{g}"><h2><a href="{land}">{E(lab)}</a></h2><p class="lede">{E(summ)}</p>')
        for sub, ids in N.SUB[g]:
            out.append(f'<h3>{E(sub)}</h3><ul>')
            for i in ids:
                it = N.IT[i]
                kids = [c for c in N.children(i)]
                out.append(f'<li><a href="{it["u"]}"><b>{E(it["t"] if it["t"] != "Overview" else lab + ": overview")}{N.lk(it)}</b></a><span>{E(it["d"])}</span>'
                           + ('<ul>' + ''.join(f'<li><a href="{c["u"]}">{E(c["t"])}{N.lk(c)}</a></li>' for c in kids) + '</ul>' if kids else '') + '</li>')
            out.append('</ul>')
        out.append('</div>')
    cities = []
    for fn in sorted(glob.glob('city/*.html')):
        h = re.search(r'<h1[^>]*>(.*?)</h1>', open(fn, encoding='utf-8').read(), re.S)
        cities.append(f'<a href="/{fn[:-5]}">{E(html.unescape(re.sub(r"<[^>]+>", "", h.group(1))).strip()) if h else fn}</a>')
    out.append(f'<div class="hb-ig"><h2>Every city guide</h2><p class="hb-flat">{"".join(cities)}</p>'
               f'<h2>Every dish</h2><p><a href="/trends">All {len(glob.glob("trends/*.html"))} dish and drink pages {ARR}</a></p></div>')
    out.append('</div></section>\n')
    return shell('/explore', 'Site index: every page on Dream Menu', 'Every page on Dream Menu in one place, grouped by section.', ''.join(out))


CSS = """/* hubs */
.hub .hb-hero{padding-bottom:8px}
.hub .hb-hero .h-ctas .btn.ghost{color:var(--ink)}
.hb-jump{display:flex;flex-wrap:wrap;gap:8px 18px;padding-top:10px;padding-bottom:18px;font-size:14px;font-weight:600}
.hb-jump a{color:var(--muted);text-decoration:none;border-bottom:2px solid var(--gold)}
.hb-jump a:hover{color:var(--ink)}
.hb-grid{display:grid;gap:16px;margin-top:8px}
.hb-own{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 32px}.hb-own li{display:grid;grid-template-columns:170px 1fr;gap:12px;padding:10px 0;border-bottom:1px solid var(--line,#e5e5e5);font-size:15px}.hb-own li>a{font-weight:700}.hb-own small{color:var(--muted,#666)}.hb-own b{display:inline-block;font-size:11px;letter-spacing:.05em;text-transform:uppercase;padding:2px 7px;border-radius:3px;margin-right:6px}.ow-y{background:var(--navy,#1d2b53);color:#fff}.ow-n{background:var(--gold,#e5b80b);color:var(--ink,#111)}@media(max-width:860px){.hb-own{grid-template-columns:1fr}.hb-own li{grid-template-columns:1fr;gap:2px}}
.hb-ans{font-size:15px;color:var(--ink,#111);border-left:3px solid var(--gold,#e5b80b);padding-left:10px;margin:6px 0 8px}.hb-ans b{font-size:12px;letter-spacing:.05em;text-transform:uppercase;display:block;color:var(--muted,#666)}
.hb-2{grid-template-columns:repeat(2,1fr)}.hb-3{grid-template-columns:repeat(3,1fr)}.hb-4{grid-template-columns:repeat(4,1fr)}.hb-5{grid-template-columns:repeat(5,1fr)}
@media (max-width:1100px){.hb-4,.hb-5{grid-template-columns:repeat(2,1fr)}}
@media (max-width:760px){.hb-2,.hb-3,.hb-4,.hb-5{grid-template-columns:1fr}}
.hb-card{background:var(--card);border:1px solid var(--rule);border-top:4px solid var(--navy-band,#1c2152);border-radius:10px;padding:18px;display:flex;flex-direction:column;position:relative}
.hb-card h3{font-size:19px;line-height:1.25;margin:4px 0 8px}
.hb-card h3 a{color:inherit;text-decoration:none}
.hb-card h3 a::after{content:"";position:absolute;inset:0}
.hb-card:hover{border-color:var(--rule-strong)}
.hb-card:hover h3 a{text-decoration:underline}
.hb-card p{font-size:15px;line-height:1.5;margin:0 0 12px}
.hb-tag{font-size:12px!important;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:8px 0 0!important}
.hb-more{margin-top:auto;font-size:14px;font-weight:700}
.hb-ic{display:inline-flex;width:38px;height:38px;border-radius:9px;background:var(--accent-soft,#eceefa);align-items:center;justify-content:center}
.hb-ic svg{width:20px;height:20px;fill:none;stroke:var(--navy);stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.hb-pic{display:block;margin:0 0 12px;border-radius:8px;overflow:hidden;position:relative;z-index:1}
.hb-pic img{display:block;width:100%;height:150px;object-fit:cover}
.hub h2 em,.hub h1 em{font-style:normal;color:var(--navy)}
.hub .ct-grid{margin-bottom:8px}
.hb-diet{display:flex;gap:16px;align-items:flex-start;margin-top:22px;padding:20px;border:1px solid var(--rule);border-left:4px solid var(--gold);border-radius:10px;background:var(--card)}
.hb-diet h3{margin:0 0 6px;font-size:19px}.hb-diet p{margin:0 0 10px}
.hb-chips{display:flex;flex-wrap:wrap;gap:8px}
.hb-chip{display:inline-block;padding:8px 14px;border-radius:999px;border:1px solid var(--rule-strong);font-weight:600;font-size:14px;text-decoration:none;color:var(--ink);background:var(--paper)}
.hb-chip:hover{background:var(--navy-band,#1c2152);color:#fff;border-color:transparent}
.hb-rk{max-width:760px}.hb-rk .t a{color:inherit}.hb-rk .t small{display:block;font-weight:400;color:var(--muted);font-size:13px}
.hb-rk .v{font-size:14px;color:var(--muted);white-space:nowrap}
.hb-foot{margin-top:20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.hb-h3{margin:34px 0 10px;font-size:20px}
.hb-areas{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:baseline;margin:0 0 10px}
.hb-areas b{min-width:90px}
.hb-lists{margin-top:22px}
.hb-list{background:var(--card);border:1px solid var(--rule);border-radius:10px;padding:20px}
.hb-list h3{margin:0 0 4px}.hb-list .sub{color:var(--muted);font-size:14px;margin:0 0 8px}
.hb-brief{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;counter-reset:b}
@media (max-width:900px){.hb-brief{grid-template-columns:1fr}}
.hb-brief li{counter-increment:b}
.hb-brief a{display:block;height:100%;box-sizing:border-box;padding:16px 18px 16px 52px;border:1px solid var(--rule);border-radius:10px;background:var(--card);text-decoration:none;color:var(--ink);position:relative}
.hb-brief a::before{content:counter(b);position:absolute;left:16px;top:14px;font:800 24px/1 var(--display);color:var(--gold)}
.hb-brief li.ext a{background:var(--panel)}.hb-brief li.ext a::before{content:"\\2713";color:var(--muted)}
.hb-brief a:hover{border-color:var(--rule-strong)}.hb-brief a:hover b{text-decoration:underline}
.hb-brief small{display:block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.hb-brief b{display:block;font-size:17px;line-height:1.3;margin-bottom:6px}
.hb-brief span{display:block;font-size:14px;line-height:1.45;color:var(--muted)}
.hb-q h3{font-size:18px}
.hb-band{display:grid;grid-template-columns:auto 1fr minmax(260px,380px);gap:16px;align-items:center;margin-top:22px;padding:20px;border:1px solid var(--rule);border-left:4px solid var(--gold);border-radius:10px;background:var(--card)}
@media (max-width:860px){.hb-band{grid-template-columns:1fr}}
.hb-band h3{margin:0 0 4px}.hb-band p{margin:0}
.hb-search input{width:100%;box-sizing:border-box;padding:13px 16px;border-radius:999px;border:1px solid var(--rule-strong);font:inherit;background:var(--paper);color:var(--ink)}
.hb-index{display:grid;grid-template-columns:repeat(2,1fr);gap:28px 48px}
@media (max-width:860px){.hb-index{grid-template-columns:1fr}}
.hb-ig h2{font-size:26px;margin:0 0 4px}.hb-ig h2 a{color:inherit;text-decoration:none}
.hb-ig h3{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:18px 0 6px}
.hb-ig ul{list-style:none;margin:0;padding:0}
.hb-ig>ul>li{padding:8px 0;border-bottom:1px solid var(--rule)}
.hb-ig li span{display:block;font-size:14px;color:var(--muted)}
.hb-ig li ul{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:4px;font-size:14px}
.hb-flat{display:flex;flex-wrap:wrap;gap:6px 16px}
.fc-card{background:var(--card);border:1px solid var(--rule);border-top:4px solid var(--gold);border-radius:10px;padding:20px;display:flex;flex-direction:column}
.fc-card h3{font-size:21px;margin:6px 0 8px}.fc-card h3 a{color:inherit}
.fc-ans{font-size:17px;line-height:1.45;margin:0 0 14px}
.fc-nums{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
@media (max-width:620px){.fc-nums{grid-template-columns:1fr}}
.fc-nums li{border-top:1px solid var(--rule);padding-top:10px}
.fc-nums b{display:block;font:800 26px/1 var(--display);color:var(--navy)}
.fc-nums small{display:block;font-size:12px;color:var(--muted);margin:2px 0 4px}
.fc-nums span{display:block;font-size:14px;font-weight:600;line-height:1.3}
.fc-list{margin:8px 0 0;padding-left:18px}.fc-list li{margin:0 0 6px;font-size:15px}
.fc-method{max-width:760px}.fc-method p{font-size:16px;line-height:1.55}
/* /hubs */
"""


def main():
    written = [eat(), findings(), forecasts(), explore()]
    css = open('pages.css', encoding='utf-8').read()
    css = re.sub(r'/\* hubs \*/.*?/\* /hubs \*/\n', '', css, flags=re.S) + CSS
    open('pages.css', 'w', encoding='utf-8').write(css)
    # sitemap
    sm = open('sitemap.xml', encoding='utf-8').read()
    for p in ('/eat', '/findings', '/forecasts', '/explore'):
        loc = f'<loc>https://www.dream-menu.com{p}</loc>'
        if loc not in sm:
            sm = sm.replace('</urlset>', f'<url>{loc}</url>\n</urlset>', 1)
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    print('hubs:', ', '.join(written))


if __name__ == '__main__':
    main()
