#!/usr/bin/env python3
"""Question four of the analysis: where are the openings? (6 Dec 2026)

A consultant's read of the data the site already holds, looking for the gaps a venue, a supplier or a foodie can act
on. Every figure is computed here at each build, from:
  partner-data.js            dish shares by course, guilty pleasures, respondent groups
  dm-data.js / dm-cat.js     venue mentions, and which dish each venue was named for (via build_venue_pages.venues_for,
                             so the counts match the dish pages exactly)
  tools/data/menu-audit.json the 45 published menus read on 13 Nov 2026 (prices and how many lines each course prints)

build_pages.py imports section() for the page and writes tools/data/openings.json, which build_home.py and
build_hubs.py read for their cards. Charts sit in .dmv-card, so nav.js greys them for signed-out visitors (the words
stay open, as on every analysis page).
"""
import collections, html, json, math, os, re, statistics as st
import pb_lens

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape


def _load(fn):
    t = open(os.path.join(ROOT, fn), encoding='utf-8').read()
    m = re.search(r'window\.\w+\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t[m.end():])[0]


def _venue_ns():
    """The data half of build_venue_pages.py (everything above the side box), so venues_for() is the same function
    the dish pages use."""
    fn = os.path.join(ROOT, 'tools', 'build_venue_pages.py')
    src = open(fn, encoding='utf-8').read()
    ns = {'__file__': fn, '__name__': 'bvp_data'}
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        exec(compile(src[:src.index('# ---------------------------------------------------------------- "Worth knowing" side box')], fn, 'exec'), ns)
    finally:
        os.chdir(cwd)
    return ns


def day(iso):
    import datetime
    try:
        return datetime.date.fromisoformat(iso).strftime('%-d %b %Y')
    except (TypeError, ValueError):
        return iso or ''


def pct(x, d=0):
    return f'{x:.{d}f}%'


def money(x):
    return f'£{x:.2f}'.replace('.00', '')


# sharing cuts and platters are priced for two or more, so they stay out of the single-dish medians
SHARED = re.compile(r'chateau|c[oô]te de b|t-bone|tomahawk|porterhouse|platter|flight|for two|for 2|sharing|\b(500|600|800|1000)g|\b2[0-9]oz', re.I)
COURSE = {'s': 'starter', 'm': 'main', 'd': 'side', 'p': 'dessert'}
# guilty pleasures (partner-data extra.guilty) that have a dream-menu counterpart on the main course
GUILTY_TO_MAIN = {'Pizza': ['Takeaway pizza', "Domino's"], 'Pasta': ['Spag bol and tomato pasta'],
                  'Noodles and ramen': ['Super Noodles and Pot Noodles'], 'Curry': ['Indian takeaway'],
                  'Fried chicken and tenders': ['Fried chicken']}


def compute():
    PD = _load('partner-data.js')
    D = _load('dm-data.js')
    ns = _venue_ns()
    venues_for = ns['venues_for']
    N_ALL = PD['n_all']
    out = {'built': PD['last'], 'n_all': N_ALL}

    # ---- 1. how often a dream answer names a venue, by course (venue mentions by course / answers to that course)
    cs = collections.Counter()
    for v in D['venues']:
        for k, n in (v.get('cs') or {}).items():
            cs[k] += n
    tie_course = {k: dict(n=PD['trends'][k]['n'], v=cs.get(k, 0), p=100 * cs.get(k, 0) / PD['trends'][k]['n']) for k in 'smdp'}
    # one count per answer from the Responses sheet when it has been exported (tools/build_menu_pairs.py): the venue file
    # can hold two venues for one answer, which put these rates one or two points high
    try:
        _mp = json.load(open(os.path.join(ROOT, 'tools', 'data', 'menu-pairs.json'), encoding='utf-8'))
    except (OSError, ValueError):
        _mp = {}
    if _mp.get('venue_tie'):
        tie_course = {k: dict(n=v['n'], v=v['named'], p=v['p']) for k, v in _mp['venue_tie'].items()}
    out['tie_course'] = tie_course
    DT = _mp.get('dish_tie') or {}

    # ---- 2. dish ownership: for every dish with 40+ answers, how many name a venue, how many venues, and the leader's share
    dishes, seen = [], set()
    for k in 'smdp':
        for c in PD['trends'][k]['all']:
            l = c.get('l') or c['c']
            if l in seen or c['n'] < 40:
                continue
            seen.add(l)
            vs = venues_for(c['c'], limit=999)
            vm = sum(n for n, _ in vs)
            if vm < 10:
                continue
            gl = [(n, v) for n, v in vs if v['c'] == 'Glasgow']
            glt = sum(n for n, _ in gl)
            dishes.append(dict(k=k, l=l, slug=None, share=c['pct'], ans=c['n'], vm=vm, nv=len(vs),
                               tie=DT[l]['p'] if l in DT else min(100.0, 100 * vm / c['n']), lead=vs[0][1]['n'], lead_c=vs[0][1]['c'] or vs[0][1].get('co') or '',
                               lead_s=100 * vs[0][0] / vm, glt=glt, gl_lead=gl[0][1]['n'] if gl else '', gl_s=100 * gl[0][0] / glt if glt else 0))
    # by city (6 Dec 2026): who owns each favourite in Glasgow and in Edinburgh, from 8 venue mentions in that city
    city = {}
    for cname in ('Glasgow', 'Edinburgh'):
        rows = []
        for d in sorted(dishes, key=lambda x: -x['ans'])[:16]:
            k_ = next(c for c in PD['trends'][d['k']]['all'] if (c.get('l') or c['c']) == d['l'])['c']
            vs = [(n, v) for n, v in venues_for(k_, limit=999) if v['c'] == cname]
            T = sum(n for n, _ in vs)
            if T >= 8:
                rows.append(dict(l=d['l'], T=T, nv=len(vs), lead=vs[0][1]['n'], s=100 * vs[0][0] / T))
        city[cname] = rows
    out['city'] = city
    for d in dishes:
        # an open field: lots of dreamers, few of them naming a place, and no venue holding the ones who do
        d['open'] = d['ans'] * (1 - d['tie'] / 100) * (1 - d['lead_s'] / 100)
    dishes.sort(key=lambda d: -d['ans'])
    out['dishes'] = dishes
    owned = [d for d in dishes[:10] if d['lead_s'] >= 20]
    out['owned'] = owned
    out['open'] = sorted(dishes, key=lambda d: -d['open'])[:6]

    # ---- 3. the menus: how many lines each course prints, who prints no dessert, and what the dream dishes cost
    A = json.load(open(os.path.join(ROOT, 'tools', 'data', 'menu-audit.json'), encoding='utf-8'))
    per, prices, dish_p = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for v in A['venues']:
        c = collections.Counter(d['course'] for d in v['dishes'])
        for k in 'smdp':
            if c[k]:
                per[k].append(c[k])
        for d in v['dishes']:
            if d.get('price') and d['price'] > 0:
                prices[d['course']].append(d['price'])
                if d.get('dish') and not SHARED.search(d['name']):
                    dish_p[(d['course'], d['dish'])].append(d['price'])
    nm = len(A['venues'])
    out['menus'] = dict(n=nm, collected=A.get('collected'), no_dessert=nm - len(per['p']),
                        lines={k: st.median(per[k]) for k in 'smdp' if per[k]}, med={k: st.median(prices[k]) for k in 'smdp' if prices[k]})
    dream = []
    for k in 'smdp':
        top = PD['trends'][k]['all'][0]
        ps = dish_p.get((k, top['l']), [])
        dream.append(dict(k=k, l=top['l'], share=top['pct'], n=len(ps), price=st.median(ps) if len(ps) >= 5 else None))
    out['dream'] = dream
    if all(d['price'] for d in dream):
        out['dream_total'] = sum(d['price'] for d in dream)
        out['median_total'] = sum(out['menus']['med'][k] for k in 'smdp')

    # ---- 4. comfort against dream: guilty pleasures (share of all interviews) against the same dish as a dream main
    g = dict(PD['extra']['guilty'])
    main = {c['l']: c['pct'] for c in PD['trends']['m']['all']}
    comfort = []
    for dish, keys in GUILTY_TO_MAIN.items():
        gn = sum(g.get(x, 0) for x in keys)
        if gn and dish in main:
            comfort.append(dict(l=dish, guilty=100 * gn / N_ALL, dream=main[dish]))
    comfort.sort(key=lambda c: -(c['guilty'] + c['dream']))
    out['comfort'] = comfort

    # ---- 5. trade against everyone else: each group's share of all its food and drink answers, by food group
    G = {x['g']: dict(x['top_groups']) for x in PD['groups']}
    gn = {x['g']: x['n'] for x in PD['groups']}
    trade = []
    for grp in ('Fish and shellfish (all)', 'Potatoes and fries', 'Steak and beef', 'Cocktails', 'Vegetables and salad'):
        row = {k: G[k].get(grp) for k in G}
        if all(v is not None for v in row.values()):
            trade.append(dict(l=grp, **row))
    out['trade'] = trade
    out['groups_n'] = gn

    # ---- 5b and 7. respondent-level results (tools/build_menu_pairs.py, from the Responses sheet)
    try:
        MP = json.load(open(os.path.join(ROOT, 'tools', 'data', 'menu-pairs.json'), encoding='utf-8'))
    except (OSError, ValueError):
        MP = None
    out['mp'] = MP

    # ---- 6. how solid it is
    hl = []
    for k in 'smdp':
        t = PD['trends'][k]; top = t['all'][0]; p = top['pct'] / 100
        hl.append(dict(k=k, l=top['l'], p=top['pct'], moe=196 * math.sqrt(p * (1 - p) / t['n']), n=t['n']))
    V = [v for v in D['venues'] if v.get('m')]
    ms = sorted((v['m'] for v in V), reverse=True); T = sum(ms)
    out['health'] = dict(top=hl, once=100 * sum(1 for m in ms if m == 1) / len(ms), venues=len(ms), top20=100 * sum(ms[:20]) / T,
                         glasgow=100 * sum(v['m'] for v in V if v['c'] == 'Glasgow') / T, trade=100 * gn.get('Industry', 0) / sum(gn.values()),
                         q_last=PD['extra']['interviews_q'][-1], quarters=PD['extra']['interviews_q'])
    out['concepts'], out['not_backed'] = concepts(PD, out, venues_for)
    return out


# ---------------------------------------------------------------- concept gaps, scored live (8 Dec 2026)
# Gordon: fold the 2026 report into the live analysis and expand the concept gaps. The report's gaps were written once in
# spring 2026; here each one is rebuilt from today's data and scored the same way, so a gap that closes, or a claim the
# data stops backing, shows up at the next refresh.
def _it(PD, k, label):
    for it in PD['trends'][k]['all'] + PD['trends'][k].get('few', []) + PD['trends'][k]['groups']:
        if (it.get('l') or it['c']) == label or it['c'] == label:
            return it
    return None


def _lead(venues_for, PD, k, label):
    it = _it(PD, k, label)
    if not it:
        return None
    vs = venues_for(it['c'], limit=999)
    T = sum(n for n, _ in vs)
    return dict(lead=vs[0][1]['n'], c=vs[0][1].get('c') or '', s=100 * vs[0][0] / T, nv=len(vs), vm=T) if vs and T >= 5 else None


def _score(demand, supply, lead, move):
    """Signal out of 5: demand 35%, menu gap 30%, open field 20%, momentum 15%. Each part 0 to 1:
    demand = guests on that course naming the concept's dishes / 15%; gap = 1 - share of menus listing it / 30%;
    open field = 1 - leading venue's share of mentions / 40%; momentum = 1 for a clear rise, 0.5 for no clear move,
    0 for a clear fall (weighted to the same respondent mix). A part with no data counts 0.5."""
    d = min(1, demand / 15) if demand is not None else .5
    g = 1 - min(1, supply / 30) if supply is not None else .5
    o = 1 - min(1, lead / 40) if lead is not None else .5
    m = move if move is not None else .5
    sc = .35 * d + .3 * g + .2 * o + .15 * m
    return max(1, min(5, round(sc * 5 + 0.5 - 1e-9))), sc


def _mom(it):
    if not it:
        return None
    return 1.0 if it.get('sig') and it['move'] > 0 else 0.0 if it.get('sig') and it['move'] < 0 else 0.5


def concepts(PD, out, venues_for):
    A = _load('menu-audit-public.js')
    au = {(r['course'], r['l']): r for r in A['rows']}
    sup = lambda course, l: (au.get((course, l)) or {}).get('menus')
    pos = json.load(open(os.path.join(ROOT, 'tools', 'data', 'positive-trends-2026.json'), encoding='utf-8'))
    tags, n_pos = pos['tags'], pos['answers']
    bins, guilty = dict(PD['extra']['bin']), dict(PD['extra']['guilty'])
    NS = json.load(open(os.path.join(ROOT, 'tools', 'data', 'next-stop-categories.json'), encoding='utf-8'))
    ns, ns_n = NS['counts'], NS['answered']
    sg = lambda x: f'{x:+.1f}'.replace('-', '\u2212')
    tc = out['tie_course']
    C = []

    def add(cid, name, concept, dishes, k, course, evidence, risk, who, extra_demand=None, lead_dish=None):
        its = [_it(PD, k, d) for d in dishes]
        its = [x for x in its if x]
        demand = sum(x['pct'] for x in its) if its else extra_demand
        sups = [v for v in (sup(course, d) for d in dishes) if v is not None]
        supply = sum(sups) / len(sups) if sups else None
        ld = _lead(venues_for, PD, k, lead_dish or dishes[0])
        mom = _mom(its[0]) if its else None
        stars, sc = _score(demand, supply, ld['s'] if ld else None, mom)
        C.append(dict(id=cid, name=name, concept=concept, demand=demand, supply=supply, lead=ld, move=its[0]['move'] if its else None,
                      sig=bool(its and its[0].get('sig')), stars=stars, score=round(sc, 3), evidence=evidence(its, supply, ld), risk=risk, who=who))

    # 1. the dessert destination (the report's late-night dessert, now scored)
    tir, stp, chs = _it(PD, 'p', 'Tiramisu'), _it(PD, 'p', 'Sticky toffee pudding'), _it(PD, 'p', 'Cheesecake')
    add('dessert-destination', 'A dessert destination', 'Open late, walk-in, eight to ten desserts with one signature, good coffee and a short wine list.',
        ['Tiramisu', 'Sticky toffee pudding', 'Cheesecake'], 'p', 'Dessert',
        lambda its, s, ld: (f'{sum(x["n"] for x in its):,} guests name tiramisu, sticky toffee pudding or cheesecake as their dream dessert, yet each is on about {s:.0f}% of the menus we read. '
                            f'Only {tc["p"]["p"]:.1f}% of dream desserts name a venue, against {tc["s"]["p"]:.1f}% of starters' + (f'; the most-named place for tiramisu has {ld["s"]:.0f}% of mentions.' if ld else '.')),
        'Dessert is the course guests cut first when money is tight, so the format has to work as a second stop after dinner.', 'Operators, investors')
    # 2. the noodle bowl
    add('noodle-bowl', 'The noodle bowl, done properly', 'A short noodle and ramen menu at lunch and dinner, counter seating, quick turns.',
        ['Noodles and ramen'], 'm', 'Main',
        lambda its, s, ld: (f'Noodles and ramen are {its[0]["pct"]:.1f}% of dream mains ({its[0]["n"]} guests) but on {s:.0f}% of menus. '
                            + (f'{ld["lead"]} leads with {ld["s"]:.0f}% of venue mentions; the field is open. ' if ld else '')
                            + f'Pot Noodles and Super Noodles are the second most-admitted guilty pleasure ({guilty.get("Super Noodles and Pot Noodles", 0)} guests).') if its else '',
        'Ramen specialists are expanding in Glasgow and Edinburgh; the gap is quality and speed together, not ramen alone.', 'Operators, suppliers')
    # 3. comfort classics (the report's elevated comfort, widened to what the data shows)
    add('comfort-classics', 'Comfort classics, made properly', 'Mac and cheese, curry and pizza at restaurant quality: the dishes guests admit to ordering in.',
        ['Mac and cheese', 'Curry', 'Pizza'], 'd', 'Side',
        lambda its, s, ld: (f'Mac and cheese is {(_it(PD, "d", "Mac and cheese") or {}).get("pct", 0):.1f}% of dream sides and on {sup("Side", "Mac and cheese") or 0:.0f}% of menus; '
                            f'curry ({(_it(PD, "m", "Curry") or {}).get("pct", 0):.1f}% of mains, {sup("Main", "Curry") or 0:.0f}% of menus) and pizza '
                            f'({(_it(PD, "m", "Pizza") or {}).get("pct", 0):.1f}%, {sup("Main", "Pizza") or 0:.0f}%) are gaps too. Takeaway pizza ({guilty.get("Takeaway pizza", 0)}) '
                            f'and Indian takeaway ({guilty.get("Indian takeaway", 0)}) lead the guilty pleasures.'),
        'Comfort food sells on price as much as quality; the margin is in sides and drinks.', 'Operators, suppliers', lead_dish='Mac and cheese')
    # 4. soup, named and all year (the one clear riser on the food courses)
    sp = _it(PD, 's', 'Soup')
    add('named-soup', 'A named soup, all year', 'A soup-and-bread lunch counter, or one named soup on every menu rather than a soup of the day.',
        ['Soup'], 's', 'Starter',
        lambda its, s, ld: (f'Soup went from {its[0]["early"]:.1f}% of dream starters in late 2025 to {its[0]["late"]:.1f}% since April 2026, '
                            + ('a clear move with the respondent mix held constant' if its[0].get('sig') else 'not yet a clear move')
                            + (f', and it holds season for season ({its[0]["ss"]["s0"]:.1f}% to {its[0]["ss"]["s1"]:.1f}%, September to December both years).' if its[0].get('ss') else '.')) if its else '',
        'A soup is cheap to make and hold; the risk is that it reads as a filler unless it is named and made well.', 'Operators, suppliers')
    # 5. the pub that takes its drinks seriously (the report's quality gastropub, re-read against the drink data)
    A_ = {(x.get('l') or x['c']): x for x in PD['trends']['a']['groups'] + PD['trends']['a']['cats']}
    spi, whi, beer, ck, gu, spr = (A_.get(x) for x in ('Spirits', 'Whisky', 'Lager and beer', 'Cocktails', 'Guinness and stout', 'Spritz'))
    if spi and ck:
        st_, sc_ = _score(spi['pct'], None, None, 1.0 if spi.get('sig') and spi['move'] > 0 else .5)
        C.append(dict(id='serious-pub', name='A pub that takes its drinks seriously', concept='Whisky by the dram, good lager and beer, a short classic list, and a kitchen that does the pie and the roast well.',
                      demand=spi['pct'], supply=None, lead=None, move=spi['move'], sig=spi.get('sig'), stars=st_, score=round(sc_, 3),
                      evidence=(f'On the original drink question, spirits rose {sg(spi["move"])} points and whisky {sg(whi["move"])}, lager and beer {sg(beer["move"])}, '
                                f'while cocktails fell {sg(ck["move"])} (all clear moves, before the question was split in August 2026). '
                                f'A pub or gastropub is the next stop for {ns.get("Pub / gastropub", 0)} guests. '
                                + (f'Guinness and stout ({gu["pct"]:.1f}% of alcoholic picks) now sit just below spritz ({spr["pct"]:.1f}%), so the earlier read that Guinness out-polls the spritz no longer holds.' if gu and spr and gu['pct'] < spr['pct'] else '')).replace('+-', '−').replace(' -', ' −'),
                      risk='Drink trends are not weighted for the respondent mix, and the question changed in August 2026.', who='Operators, drinks suppliers'))
    # 6. shellfish beyond the one owner
    add('shellfish-bar', 'A shellfish bar beyond the market leader', 'Oysters, mussels and crab with a martini or a glass of white, outside the West End.',
        ['Oysters', 'Mussels and clams', 'Crab'], 's', 'Starter',
        lambda its, s, ld: (f'Shellfish and squid are {(_it(PD, "s", "Shellfish and squid") or {}).get("pct", 0):.1f}% of dream starters. Oysters ({its[0]["pct"]:.1f}%), '
                            f'mussels and crab are each on fewer than a fifth of menus. Scallops have one clear owner, so the opening is the rest of the shellfish list.') if its else '',
        'Shellfish supply and price swing with the season; the concept needs a short, flexible list.', 'Operators, seafood suppliers', lead_dish='Oysters')
    # 7. Scottish produce, named (what guests most want more of)
    loc = tags.get('Local, seasonal and Scottish produce', 0) + tags.get('Scottish food identity (morning rolls, macaroni pie)', 0)
    hb = _it(PD, 's', 'Haggis bon bons')
    add('local-named', 'Local produce, named on the menu', 'A menu built on named local suppliers, with regional classics done well (in Scotland: haggis bon bons, Cullen skink, the macaroni pie).',
        ['Haggis bon bons'], 's', 'Starter',
        lambda its, s, ld: (f'Local, seasonal and Scottish produce is the trend guests most want more of ({loc} of {n_pos} tagged answers). '
                            + (f'Haggis bon bons are {its[0]["pct"]:.1f}% of dream starters and on {s:.0f}% of menus.' if its and s is not None else '')),
        'Provenance costs more; it works where the menu says who grew or caught it.', 'Operators, suppliers')
    # 8. the Sunday roast destination (the report's "most documented gap", re-read)
    add('sunday-roast', 'A Sunday roast destination', 'A roast worth travelling for, booked like a restaurant, with the pub around it.',
        ['Sunday roast'], 'm', 'Main',
        lambda its, s, ld: (f'Sunday roast is {its[0]["pct"]:.1f}% of dream mains ({its[0]["n"]} guests) and on {s:.0f}% of menus' + (f'; {ld["lead"]} leads with {ld["s"]:.0f}% of mentions' if ld else '')
                            + f'. It has eased from {its[0]["early"]:.1f}% to {its[0]["late"]:.1f}% ' + ('(a clear fall)' if its[0].get('sig') else '(not a clear move once the respondent mix is weighted)') + ', and the early quarters were autumn and winter.') if its else '',
        'Seasonal: demand peaks in winter. One day a week carries the concept.', 'Operators')
    # 9. brunch and the café (the report's "brunch with real ambition": the dream dish is rare, the next stop is not)
    br = _it(PD, 'm', 'Breakfast and brunch')
    cafe = ns.get('Cafe / brunch spot', 0) + ns.get('Bakery', 0)
    st_, sc_ = _score(100 * cafe / ns_n, None, None, .5)
    C.append(dict(id='brunch', name='Brunch and the café, with real ambition', concept='Six excellent dishes, serious coffee and in-house pastry: a weekend destination that also works on a weekday morning.',
                  demand=100 * cafe / ns_n, supply=None, lead=None, move=None, sig=False, stars=st_, score=round(sc_, 3),
                  evidence=(f'A café, brunch spot or bakery is the next stop for {cafe} of the {ns_n:,} guests who named one ({100 * cafe / ns_n:.0f}%), the most of any kind of venue. '
                            + (f'Brunch is rarely a dream main ({br["n"]} guests), so the pull is the place and the habit, not one dish.' if br else '')),
                  risk='Low spend per head; it pays on repeat visits, coffee and pastry margins.', who='Operators, bakery and coffee suppliers'))
    C.sort(key=lambda c: -c['score'])

    # report claims the data does not back now
    nb = []
    sc = _it(PD, 'd', 'Salt and chilli')
    nb.append(('Elevated Glasgow-Chinese comfort', f'Salt and chilli is {sc["pct"]:.1f}% of dream sides ({sc["n"]} guests); the spice bag is one guest&rsquo;s dream dish and one guest&rsquo;s guilty pleasure. A niche, not a gap.' if sc else 'Not visible in the dream answers.'))
    afr = sum(1 for r in json.load(open(os.path.join(ROOT, 'tools', 'data', 'respondent-rows.json'), encoding='utf-8'))['rows'] for k in 'smdp' if (r.get(k) or '').startswith('Ethiopian'))
    nb.append(('West African', f'{afr} dream dishes are African (Ethiopian and West African) and {ns.get("African / Caribbean", 0)} guests name an African or Caribbean venue as their next stop. '
                               'A real but small signal: keep it on the watch list until it grows.'))
    if spr:
        nb.append(('Premium aperitivo bar', f'Spritz is {spr["pct"]:.1f}% of alcoholic picks and moved {sg(spr["move"])} points, not a clear move; wine bars are the next stop for only {ns.get("Wine bar / natural wine", 0)} guests.'))
    sc_ch = ns.get('Chinese', 0)
    nb[0] = (nb[0][0], nb[0][1] + f' Chinese venues are the next stop for {sc_ch} guests.')
    return C, nb


# ------------------------------------------------------------------------------------------------ words
def headline(O):
    return 'Dessert is the course nobody owns, and most favourite dishes are still up for grabs'


def findings(O):
    """One line per finding, for the hubs and the home page."""
    tc, H = O['tie_course'], O['health']
    stp = next((d for d in O['dishes'] if d['l'] == 'Sticky toffee pudding'), None)
    f = []
    f.append(dict(id='dessert', t='Dessert is the course nobody owns',
                  s=f"{pct(tc['s']['p'], 1)} of dream starters name a venue, only {pct(tc['p']['p'], 1)} of desserts. "
                    + (f"{stp['ans']} guests dream of sticky toffee pudding; {pct(stp['tie'], 1)} say where." if stp else '')))
    sc = O['owned'][0] if O['owned'] else None
    st_ = next((d for d in O['dishes'] if d['l'] == 'Steak'), None)
    f.append(dict(id='owners', t='Only one favourite has a clear owner' if len(O['owned']) == 1 else f"{len(O['owned'])} favourites have a clear owner",
                  s=(f"{E(sc['lead'])} takes {pct(sc['lead_s'])} of venue mentions for {sc['l'].lower()}. " if sc else '')
                    + (f"Steak is spread over {st_['nv']} venues; the leader has {pct(st_['lead_s'])}." if st_ else '')))
    if O['comfort']:
        top = max(O['comfort'], key=lambda c: c['guilty'] - c['dream'])
        br = max(O['comfort'], key=lambda c: c['dream'] - c['guilty'])
        f.append(dict(id='comfort', t='Comfort food and dream food are different dishes',
                      s=f"{top['l']} is a guilty pleasure for {pct(top['guilty'], 1)} but a dream main for {pct(top['dream'], 1)}. {br['l']} crosses over: {pct(br['dream'], 1)} dream of it."))
    if O.get('dream_total'):
        f.append(dict(id='price', t=f"The dream menu costs {money(O['dream_total'])} where guests eat",
                      s=f"Against {money(O['median_total'])} for four median-priced courses on the same menus. Steak is most of the gap."))
    td = _trade_dish(O)
    if td:
        up, dn = td
        f.append(dict(id='trade', t=f"The trade dreams of {up[0]['l'].lower()}; everyone else of {dn[0]['l'].lower()}",
                      s=f"{up[0]['l']} take {pct(up[0]['trade'], 1)} of the trade's {COURSE[up[0]['k']]} answers against {pct(up[0]['others'], 1)} for other guests; {dn[0]['l'].lower()} {pct(dn[0]['others'], 1)} of other guests' {COURSE[dn[0]['k']]}s against {pct(dn[0]['trade'], 1)}."))
    pr = _pairs(O)
    if pr:
        f.append(dict(id='pairs', t=pr['title'], s=pr['line']))
    dk = _drinks(O)
    if dk:
        f.append(dict(id='with-drinks', t=dk['title'], s=dk['line']))
    return f


FAMS = ['Cocktails', 'Wine and fizz', 'Beer and cider', 'Spirits', 'No and low alcohol']


def _drinks(O):
    """What guests drink with each main (menu-pairs.json drinks block)."""
    MP = O.get('mp') or {}
    dr = MP.get('drinks')
    if not dr:
        return None
    grp = collections.defaultdict(dict)
    for r in dr['rows']:
        if r['level'] == 'group':
            grp[r['main']][r['fam']] = r
    grp = {g: v for g, v in grp.items() if len(v) == len(FAMS)}
    lead = all(max(v.values(), key=lambda r: r['share'])['fam'] == 'Cocktails' for v in grp.values())
    st_ = {r['fam']: r for r in dr['rows'] if r['level'] == 'dish' and r['main'] == 'Steak'}
    if not st_:
        return None
    lean = sorted((r for r in dr['rows'] if r['level'] == 'group' and r['p'] < 0.05 and r['share'] > r['rest']), key=lambda r: r['p'])
    t = 'The drink ignores the dish'
    line = (f"Steak guests choose a cocktail as their dream drink as often as anyone ({pct(st_['Cocktails']['share'], 1)} against {pct(st_['Cocktails']['rest'], 1)}); "
            f"{pct(st_['Wine and fizz']['share'], 1)} choose wine.")
    return dict(title=t, line=line, grp=grp, lead=lead, steak=st_, lean=lean, n=dr['n'], base=dr['base'])


def _trade_dish(O):
    """Dishes the trade names clearly more (or less) than creators and enthusiasts, p < 0.05."""
    MP = O.get('mp')
    if not MP:
        return None
    clear = [t for t in MP['trade'] if t['p'] < 0.05 and t['l'] not in ('Chocolate, any style', 'Potatoes, any style')]
    up = sorted([t for t in clear if t['trade'] > t['others']], key=lambda t: -t['trade'] / max(t['others'], 0.1))
    dn = sorted([t for t in clear if t['trade'] < t['others']], key=lambda t: -(t['others'] - t['trade']))
    return (up, dn) if up and dn else None


def _sea_line(MP, sea_pasta):
    """Seafood starters: what they lead to beyond chance (lift), not just the most popular main, which is steak for everyone."""
    g = MP['pairs']['sm']['group']['pairs']
    FS = 'Fish and shellfish (all)'
    ups = [p for p in g if p['a'] == FS and p['lift'] > 1]
    if not ups:
        return ''
    best = max(ups, key=lambda p: p['n'])
    seq = sorted(ups, key=lambda p: -p['lift'])
    t = (f'<p>Fish and shellfish, taken together, are the most-chosen starters, and they shape what follows. Guests who start with fish or shellfish pick a fish or shellfish main {best["lift"]:.1f} times as often as chance '
         f'({pct(best["within"], 1)} against {pct(best["base"], 1)} of all guests who named both courses)' if best['b'] == FS else f'<p>Guests who start with fish or shellfish pick {best["b"].lower()} {best["lift"]:.1f} times as often as chance')
    other = [p for p in seq if p is not best]
    if other:
        t += f', and {other[0]["b"].lower()} {other[0]["lift"]:.1f} times'
    if sea_pasta:
        t += f'; they are less likely to follow with pasta ({pct(sea_pasta["within"], 1)} against {pct(sea_pasta["base"], 1)})'
    return t + '.'


def _pairs(O):
    """The strongest, best-supported course pairings (p < 0.01 and the most answers)."""
    MP = O.get('mp')
    if not MP:
        return None
    mp = [p for p in MP['pairs']['mp']['dish']['pairs'] if p['n'] >= 20]
    md = [p for p in MP['pairs']['md']['dish']['pairs'] if p['n'] >= 12]
    if not mp:
        return None
    a = max(mp, key=lambda p: p['n'])
    t = f"{a['a']} guests finish on {a['b'].lower()}"
    line = f"{pct(a['within'], 1)} of guests who choose {a['a'].lower()} pick {a['b'].lower()} for dessert, against {pct(a['base'], 1)} of all guests who named both courses"
    if md:
        b = max(md, key=lambda p: p['n'])
        line += f"; {b['b'].lower()} is their side {b['lift']:.1f} times as often as chance."
    else:
        line += '.'
    return dict(title=t, line=line, top=a)


def _and(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def _bars(rows, mx=None, fmt=lambda v: pct(v)):
    mx = mx or max(v for _, v, *_ in rows) or 1
    return '<div class="bm-bars who-bars op-bars">' + ''.join(
        f'<div><span>{l}</span><i style="width:{100 * v / mx:.1f}%" class="bm-dmbar"></i><b>{fmt(v)}</b></div>' for l, v, *_ in rows) + '</div>'


def _card(title, sub, body, note):
    return (f'<div class="dmv-card op-card"><div class="dmv-head"><h3>{title}</h3></div><p class="who-s">{sub}</p>{body}'
            f'<p class="op-src">{note}</p></div>')


def section(O, chap):
    """The whole Question four section, built with build_pages.chap()."""
    tc, M, H = O['tie_course'], O['menus'], O['health']
    N = O['n_all']
    dsh = {d['l']: d for d in O['dishes']}
    stp, tir, chips = dsh.get('Sticky toffee pudding'), dsh.get('Tiramisu'), dsh.get('Chips and fries')
    src_v = f'Source: Dream Menu interviews to {day(O["built"])}, venue answers matched to {H["venues"]:,} venues.'
    body = []

    LENS_X = {'owners': 'Only one favourite here is owned: most venues are one signature dish away from being recommended.',
              'trade': 'The trade&rsquo;s dream menu is not the guest&rsquo;s.'}

    def finding(i, fid, kick, title, text, do, chart=''):
        lk = (pb_lens.data().get('lens') or {}).get(fid)
        lens = pb_lens.note(lk, LENS_X.get(fid, '')) if lk else ''
        body.append(f'<div class="op-f" id="{fid}"><p class="op-k"><span>{i}</span>{kick}</p><h3 class="iv-h3">{title}</h3>'
                    f'<div class="op-txt">{text}</div><div class="op-do"><b>What to do</b><ul>{do}</ul></div>{lens}{chart}</div>')

    # 1. dessert
    t1 = (f'<p>Half of all dream starters and mains come with a place attached: {pct(tc["s"]["p"], 1)} of starter answers and {pct(tc["m"]["p"], 1)} of main answers name a venue. '
          f'Sides drop to {pct(tc["d"]["p"], 1)} and desserts to {pct(tc["p"]["p"], 1)}. Guests love dessert in general, but few can say where theirs comes from.</p>'
          + (f'<p>Sticky toffee pudding is the clearest case. {stp["ans"]} guests named it as their dream dessert, the second most of any, yet only {pct(stp["tie"], 1)} said where, '
             f'and the most-named venue holds {pct(stp["lead_s"])} of those few. ' if stp else '')
          + (f'Tiramisu, the top dessert, is tied to a venue {pct(tir["tie"], 1)} of the time.</p>' if tir else '</p>')
          + f'<p>The menus explain part of it. For {M["no_dessert"]} of the {M["n"]} menus we read, there was no dessert list we could find or read online: '
            f'some keep desserts on a separate card or as a picture, which a guest searching on a phone cannot read either. '
            f'Those that do list desserts print a median of {M["lines"]["p"]:.0f}, against {M["lines"]["m"]:.0f} mains.</p>')
    d1 = ('<li><b>Venues:</b> make one dessert famous. Name it, photograph it and put it on the online menu; the field is open in every city.</li>'
          '<li><b>Suppliers:</b> sell dessert as a range with a story (one signature, one classic, one light), not as a freezer line.</li>'
          '<li><b>Foodies:</b> the <a href="/trends/sticky-toffee-pudding">sticky toffee pudding</a> and <a href="/trends/tiramisu">tiramisu</a> pages list where guests do go.</li>')
    c1 = _card('Dream answers that name a venue, by course', f'Share of each course&rsquo;s answers that came with a named venue.',
               _bars([(COURSE[k].capitalize() + 's', tc[k]['p']) for k in 'smdp'], 100, fmt=lambda v: pct(v, 1)),
               f'{src_v} Answers per course: ' + ', '.join(f'{COURSE[k]}s {tc[k]["n"]:,}' for k in 'smdp') + '.')
    finding(1, 'dessert', 'The unclaimed course', 'Dessert is the course nobody owns', t1, d1, c1)

    # 2. owners and open fields
    sc = O['owned'][0] if O['owned'] else None
    st_ = dsh.get('Steak')
    op = [d for d in O['open'] if d['l'] not in ('Chips and fries',)][:3]
    t2 = ((f'<p>Ask guests where the best {sc["l"].lower()} are and a clear answer comes back: {E(sc["lead"])} takes {pct(sc["lead_s"])} of every venue mention for the dish'
           + (f', and {pct(sc["gl_s"])} in Glasgow' if sc['gl_lead'] == sc['lead'] and sc['gl_s'] > sc['lead_s'] else '') + '. ' if sc else '<p>')
          + (f'It is the only one of the ten most-wanted dishes where one venue holds more than a fifth of mentions. ' if len(O['owned']) == 1 else '')
          + (f'Steak, the most-wanted main, is spread over {st_["nv"]} venues and the leader has {pct(st_["lead_s"])}.</p>' if st_ else '</p>')
          + '<p>That makes most favourites open fields: many guests want them, few name a place, and nobody holds the ones who do. '
          + 'The widest open, weighing all three: ' + ', '.join(f'<a href="/trends/{re.sub(r"[^a-z0-9]+", "-", d["l"].lower()).strip("-")}">{d["l"].lower()}</a>' for d in op) + '.</p>')
    d2 = ('<li><b>Venues:</b> pick one open-field dish your kitchen does well and set out to be the answer in your city. It is cheaper reputation than a new concept.</li>'
          '<li><b>Suppliers:</b> back the venues already named for a dish; they are the accounts other venues copy.</li>'
          '<li><b>Foodies:</b> where there is a clear winner, go there; where there is not, every dish page lists the places guests named.</li>')
    rows = ''.join(f'<tr><td>{d["l"]}</td><td>{d["ans"]}</td><td>{pct(d["tie"])}</td><td>{d["nv"]}</td><td>{E(d["lead"])}</td><td>{pct(d["lead_s"])}</td></tr>' for d in O['dishes'][:12])
    c2 = _card('Who owns the favourite dishes', 'The twelve most-wanted dishes: how many guests chose each, how many said where, and the leading venue&rsquo;s share.',
               '<div class="op-tab"><table><thead><tr><th>Dish</th><th>Guests</th><th>Name a venue</th><th>Venues named</th><th>Leading venue</th><th>Its share</th></tr></thead>'
               f'<tbody>{rows}</tbody></table></div>',
               f'{src_v} A dish answered on more than one course counts its venues once. Leading share = the venue&rsquo;s share of all venue mentions for the dish.')
    cty = O.get('city') or {}
    if cty.get('Glasgow') and cty.get('Edinburgh'):
        def _cl(c):
            own = sorted([r for r in cty[c] if r['s'] >= 20 and r['T'] >= 12], key=lambda r: -r['T'])
            opn = [r for r in cty[c] if r['s'] < 20]
            t = f'In {c}, ' + (_and(f'{E(r["lead"])} holds {r["l"].lower()} ({pct(r["s"])})' for r in own[:3]) if own else 'no venue holds a fifth of the mentions for any favourite')
            if opn:
                t += f'; {_and(r["l"].lower() for r in sorted(opn, key=lambda r: -r["T"])[:3])} are still open'
            return t + '.'
        t2 += '<p>' + ' '.join(_cl(c) for c in ('Glasgow', 'Edinburgh')) + '</p>'
        crow = lambda c: ''.join(f'<tr><td>{r["l"]}</td><td>{r["T"]}</td><td>{r["nv"]}</td><td>{E(r["lead"])}</td><td>{pct(r["s"])}</td><td>{("Owned" if r["s"] >= 20 else "Open") + (" (few mentions)" if r["T"] < 12 else "")}</td></tr>' for r in cty[c])
        c2 += _card('Who owns each favourite, city by city', 'The most-wanted dishes with at least 8 venue mentions in the city: how many places are named, the leader and its share.',
                    ''.join(f'<h4 class="op-city">{c}</h4><div class="op-tab"><table><thead><tr><th>Dish</th><th>Mentions</th><th>Venues</th><th>Leader</th><th>Its share</th><th>Field</th></tr></thead><tbody>{crow(c)}</tbody></table></div>'
                            for c in ('Glasgow', 'Edinburgh')),
                    f'{src_v} Owned: one venue holds a fifth or more of the dish&rsquo;s mentions in that city.')
    finding(2, 'owners', 'Signature dishes', 'Only one favourite has a clear owner' if len(O['owned']) == 1 else f'{len(O["owned"])} favourites have a clear owner', t2, d2, c2)

    # 3. comfort against dream
    if O['comfort']:
        cf = O['comfort']
        cmx = 1.25 * max(max(c['guilty'], c['dream']) for c in cf)
        top = max(cf, key=lambda c: c['guilty'] - c['dream'])
        br = max(cf, key=lambda c: c['dream'] - c['guilty'])
        t3 = (f'<p>We ask every guest for their guilty pleasure as well as their dream. The two lists barely meet. {top["l"]} is the guilty pleasure of {pct(top["guilty"], 1)} of guests, '
              f'mostly as a takeaway, but only {pct(top["dream"], 1)} choose it as a dream main. {br["l"]} goes the other way: {pct(br["guilty"], 1)} name it as a guilty pleasure '
              f'and {pct(br["dream"], 1)} as the main they would go out for.</p><p>Comfort food is what people already get at home or by delivery. '
              f'The night out is for what they cannot easily make: steak, seafood, and pasta done properly.</p>')
        d3 = (f'<li><b>Venues:</b> if your menu leads on a dish people eat at home, add the version they cannot get there; {br["l"].lower()} shows the dish can make that jump.</li>'
              '<li><b>Suppliers:</b> the home and delivery lines and the dine-out lines are different ranges, even for the same dish.</li>')
        c3 = _card('Guilty pleasure against dream main', 'Each dish as a guilty pleasure (share of all interviews) and as a dream main (share of main answers).',
                   '<div class="op-pairs">' + ''.join(
                       f'<div><span>{c["l"]}</span><p><i class="op-g" style="width:{100 * c["guilty"] / cmx:.1f}%"></i><b>{pct(c["guilty"], 1)} guilty</b></p>'
                       f'<p><i class="op-d" style="width:{100 * c["dream"] / cmx:.1f}%"></i><b>{pct(c["dream"], 1)} dream</b></p></div>' for c in cf) + '</div>',
                   f'Source: Dream Menu interviews to {day(O["built"])}, {N:,} interviews. Guilty pleasures are coded from free answers; pizza joins takeaway pizza and Domino&rsquo;s.')
        finding(3, 'comfort', 'Home against out', 'Comfort food and dream food are different dishes', t3, d3, c3)

    # 4. price
    if O.get('dream_total'):
        dr = O['dream']; md = M['med']
        gap = {d['k']: d['price'] - md[d['k']] for d in dr}
        big = max(gap, key=gap.get)
        t4 = (f'<p>Price the most-wanted dish on each course at the venues whose menus we read and the dream comes to <b>{money(O["dream_total"])}</b>: '
              + ', '.join(f'{d["l"].lower()} {money(d["price"])}' for d in dr)
              + f'. Four median-priced courses on the same menus come to {money(O["median_total"])}.</p>'
              f'<p>Almost all of the gap is the {COURSE[big]}: {dr["smdp".index(big)]["l"].lower()} at {money(dr["smdp".index(big)]["price"])} against a median {COURSE[big]} of {money(md[big])}. '
              + (f'The dream dessert, at {money(dr[3]["price"])}, costs less than the median dessert ({money(md["p"])}): the most-loved course is also the cheapest place to add value.</p>' if dr[3]['price'] <= md['p'] else '</p>'))
        d4 = ('<li><b>Venues:</b> price the hero dish honestly and keep the rest of the menu at everyday prices; guests expect to pay for the one thing they came for.</li>'
              '<li><b>Venues:</b> a signature dessert at the median price is the cheapest way to lift the bill.</li>')
        c4 = _card('The dream menu against the median menu', 'Median price of the most-wanted dish on each course, against the median dish on that course, at the same venues.',
                   _bars([(f'{COURSE[d["k"]].capitalize()}: {d["l"].lower()}', d['price']) for d in dr] + [(f'Median {COURSE[k]}', md[k]) for k in 'smdp'], fmt=money),
                   f'Source: {M["n"]} published menus of venues guests name most, read on {day(M["collected"])}. Medians of {", ".join(str(d["n"]) for d in dr)} prices for the four dishes; sharing cuts and platters are left out. Small samples: read as a guide.')
        finding(4, 'price', 'The cost of a dream', f'The dream menu costs {money(O["dream_total"])} where guests eat', t4, d4, c4)

    # 5. trade against creators and enthusiasts: food groups (partner-data.js) and single dishes (menu-pairs.json)
    td = _trade_dish(O)
    gn = O['groups_n']
    if td or O['trade']:
        tr = {t['l']: t for t in O['trade']}
        sea, pot = tr.get('Fish and shellfish (all)'), tr.get('Potatoes and fries')
        t5 = (f'<p>The panel has three kinds of guest: {gn.get("Industry", 0)} in the trade, {gn.get("Creators", 0)} food creators and {gn.get("Enthusiasts", 0)} enthusiasts. '
              + (f'At the level of food groups, fish and shellfish together are {pct(sea["Industry"], 1)} of trade answers but {pct(sea["Creators"], 1)} of creators&rsquo;, and potatoes and fries '
                 f'{pct(pot["Creators"], 1)} of creators&rsquo; answers against {pct(pot["Industry"], 1)} for the trade.</p>' if sea and pot else '</p>'))
        if td:
            up, dn = td
            t5 += (f'<p>Dish by dish the gap is sharper. The trade names {_and(f"{t["l"].lower()} ({pct(t["trade"], 1)} against {pct(t["others"], 1)})" for t in up[:3])} '
                   f'far more than other guests. Everyone else names {_and(f"{t["l"].lower()} ({pct(t["others"], 1)} against {pct(t["trade"], 1)})" for t in dn[:4])} more. '
                   f'{_and(t["l"] for t in up[:2]).capitalize()}: the cook&rsquo;s order. {_and(t["l"].lower() for t in dn[:3]).capitalize()}: the guest&rsquo;s.</p>')
        d5 = ('<li><b>Venues:</b> test a new menu on guests, not just the team: the trade&rsquo;s favourites are not the public&rsquo;s. Keep the oysters, but never at the expense of the chips.</li>'
              '<li><b>Suppliers:</b> a chef buying for the kitchen and a guest ordering from the menu want different things; sell to both.</li>'
              '<li><b>Marketing:</b> creators drive reach, and they post the comfort sides. Make the chips worth a photo.</li>')
        rows5 = ''
        if td:
            rows5 = ''.join(f'<tr><td>{t["l"]}</td><td>{COURSE[t["k"]]}</td><td>{pct(t["trade"], 1)}</td><td>{pct(t["others"], 1)}</td><td>{"Trade" if t["trade"] > t["others"] else "Other guests"}</td><td>{"Strong" if t["p"] < 0.01 else "Indicative"}</td></tr>'
                            for t in sorted(td[0] + td[1], key=lambda t: -abs(t['trade'] - t['others'])))
        c5 = _card('What the trade names more, and less, than other guests', 'Dishes where the trade&rsquo;s share differs from creators&rsquo; and enthusiasts&rsquo; beyond chance (p &lt; 0.05), on each course.',
                   '<div class="op-tab"><table><thead><tr><th>Dish</th><th>Course</th><th>Trade</th><th>Other guests</th><th>Named more by</th><th>Evidence</th></tr></thead><tbody>'
                   + rows5 + '</tbody></table></div>',
                   f'Source: the Responses sheet, the {gn.get("Industry", 0)} trade guests against the {gn.get("Creators", 0) + gn.get("Enthusiasts", 0)} creators and enthusiasts who answered the dish questions, '
                   f'recoded as the published shares. Shares are of each group&rsquo;s answers to that course. '
                   f'{len(O["mp"]["trade"]) if O.get("mp") else ""} dishes were compared, so one or two &ldquo;indicative&rdquo; rows (p &lt; 0.05) could be chance; &ldquo;strong&rdquo; rows pass p &lt; 0.01.')
        title5 = f'The trade dreams of {td[0][0]["l"].lower()}; everyone else of {td[1][0]["l"].lower()}' if td else 'Chefs dream of fish and shellfish; creators dream of chips'
        finding(5, 'trade', 'Who is asking', title5, t5, d5, c5)

    # 6. how guests build the meal: course pairings from the Responses sheet
    pr = _pairs(O)
    if pr:
        MP = O['mp']
        ss, sg = MP['seafood_starter'], MP['same_group']
        stp = pr['top']
        md = MP['pairs']['md']['dish']['pairs']; mpg = MP['pairs']['mp']['dish']['pairs']
        side_bits = [f'{p["b"].lower()} ({p["lift"]:.1f}&times;)' for p in md if p['a'] == stp['a']]
        piz = next((p for p in mpg if p['a'] == 'Pizza'), None)
        sm_g = MP['pairs']['sm']['group']['pairs']
        sea_pasta = next((p for p in sm_g if p['a'] == 'Fish and shellfish (all)' and p['b'] == 'Pasta and Italian'), None)
        t6 = (f'<p>Every guest names a whole menu, so we can see which dishes travel together. Steak is the clearest case. {pct(stp["within"], 1)} of the {stp["na"]} guests whose dream main is '
              f'{stp["a"].lower()} finish with {stp["b"].lower()}, against {pct(stp["base"], 1)} of all guests who named both courses'
              + (f', and they pick {" and ".join(side_bits)} as their side far more than chance would give.' if side_bits else '.') + ' The steakhouse menu writes itself.</p>'
              + _sea_line(MP, sea_pasta)
              + (f' On smaller numbers, {piz["a"].lower()} guests pick {piz["b"].lower()} for dessert {piz["lift"]:.1f} times as often as everyone else ({piz["n"]} guests).' if piz else '')
              + f'</p><p>Most guests mix, helped by naming dishes from different venues: only {pct(100 * sg["same"] / sg["n"])} keep their starter and main in the same food group, '
              f'though that is more than the {pct(100 * sg["expected"] / sg["n"])} chance would give.</p>')
        d6 = ('<li><b>Venues:</b> build set menus and bundles from pairings guests already make: steak, a gratin or mac and cheese, sticky toffee pudding. Put the dessert on the table before the bill.</li>'
              '<li><b>Venues:</b> a shellfish starter is the natural opener for a steak menu; pair the two on a tasting or Sunday menu.</li>'
              '<li><b>Suppliers:</b> sell the meal, not the line: range the side and the pudding with the steak.</li>')
        prs = ([dict(p, c='Main and side') for p in md] + [dict(p, c='Main and dessert') for p in mpg])
        rows6 = ''.join(f'<tr><td>{p["a"]}</td><td>{p["b"]}</td><td>{p["c"]}</td><td>{p["n"]}</td><td>{pct(p["within"], 1)}</td><td>{pct(p["base"], 1)}</td><td>{p["lift"]:.1f}&times;</td></tr>'
                        for p in sorted(prs, key=lambda p: -p['n']))
        c6 = _card('Dishes guests put together', 'Pairings that turn up far more often than chance (p &lt; 0.01), from guests who answered both courses.',
                   '<div class="op-tab"><table><thead><tr><th>If they choose</th><th>They also choose</th><th>Courses</th><th>Guests</th><th>Of them</th><th>Of all who named both</th><th>Lift</th></tr></thead><tbody>'
                   + rows6 + '</tbody></table></div>',
                   f'Source: the Responses sheet, {MP["pairs"]["mp"]["dish"]["n"]:,} guests with a main and a dessert, recoded as the published shares. Many pairs are tested at once, '
                   'so only those at p &lt; 0.01 are shown; pairs with fewer than 20 guests are a lead, not a rule.')
        finding(6, 'pairs', 'The whole meal', pr['title'], t6, d6, c6)

    # 7. what guests drink with it (drinks block of menu-pairs.json)
    dk = _drinks(O)
    if dk:
        st_ = dk['steak']
        lean = dk['lean']
        t7 = (f'<p>We also asked {dk["n"]:,} of these guests for their dream alcoholic drink, or an alcohol-free one. You might expect the drink to follow the food: wine with steak, '
              f'beer with curry. Mostly it does not. Cocktails are the first choice with {"every" if dk["lead"] else "almost every"} kind of main, and steak guests choose one '
              f'as often as anyone ({pct(st_["Cocktails"]["share"], 1)} against {pct(st_["Cocktails"]["rest"], 1)}). Only {pct(st_["Wine and fizz"]["share"], 1)} of steak guests choose wine, '
              f'close to the {pct(st_["Wine and fizz"]["rest"], 1)} of everyone else.</p>')
        if lean:
            t7 += ('<p>A few leanings stand out, on smaller numbers: '
                   + _and(f'{r["fam"].lower()} with {r["main"]} mains ({pct(r["share"], 1)} against {pct(r["rest"], 1)})' for r in lean[:3]) + '.</p>')
        t7 += '<p>The dream drink is chosen for itself, not to go with the meal.</p>'
        d7 = ('<li><b>Venues:</b> sell the drinks list on its own merits; a wine pairing will not carry it. Put a signature cocktail next to the steak, not just a red.</li>'
              '<li><b>Suppliers:</b> cocktail ingredients sell across every kind of menu, steakhouse included; wine and beer ride on the occasion more than the dish.</li>'
              '<li><b>Venues:</b> where there is a leaning (cocktails with Mexican food, beer with curry), make that pairing the default offer.</li>')
        order = sorted(dk['grp'].items(), key=lambda kv: -next(iter(kv[1].values()))['n'])
        rows7 = ''.join('<tr><td>' + g + f'</td><td>{next(iter(v.values()))["n"]}</td>' + ''.join(f'<td>{pct(v[f]["share"], 1)}</td>' for f in FAMS) + '</tr>' for g, v in order)
        rows7 += '<tr class="op-all"><td>All guests</td><td>' + f'{dk["n"]:,}</td>' + ''.join(f'<td>{pct(dk["base"][f], 1)}</td>' for f in FAMS) + '</tr>'
        c7 = _card('Dream drink by dream main', 'Share of guests choosing each kind of alcoholic or alcohol-free drink, by the food group of their main.',
                   '<div class="op-tab"><table><thead><tr><th>Main</th><th>Guests</th><th>Cocktails</th><th>Wine and fizz</th><th>Beer and cider</th><th>Spirits</th><th>Alcohol-free</th></tr></thead><tbody>'
                   + rows7 + '</tbody></table></div>',
                   'Source: the Responses sheet. The alcoholic drink question since 23 August 2026, and before that the single drink question where the answer was an alcoholic or alcohol-free drink; '
                   'guests who chose a soft drink on the single question are left out. Mains with 30 or more such guests.')
        finding(7, 'with-drinks', 'With the meal', dk['title'], t7, d7, c7)

    # 8. concept gaps, scored live
    cg = O.get('concepts') or []
    if cg:
        star = lambda n: '<span class="cg-st" aria-label="' + str(n) + ' of 5">' + '★' * n + '<i>' + '★' * (5 - n) + '</i></span>'
        rows = ''.join(f'<tr id="gap-{c["id"]}"><td><b>{c["name"]}</b><small>{c["concept"]}</small></td><td>{star(c["stars"])}</td>'
                       f'<td>{c["evidence"]}<small class="cg-risk"><b>Watch:</b> {c["risk"]}</small></td><td>{c["who"]}</td></tr>' for c in cg)
        t8 = ('<p>Concept gaps are where the dream answers, the menus and the venue mentions line up: guests want it, few menus list it, nobody owns it, and it is not falling. '
              'Each gap below is rebuilt from the data at every refresh and scored the same way, so a gap that closes drops down the list.</p>'
              f'<div class="tablewrap"><table class="cg-table"><thead><tr><th>Concept</th><th>Signal</th><th>The evidence, today</th><th>For</th></tr></thead><tbody>{rows}</tbody></table></div>'
              '<p class="cg-how"><b>How the signal is scored:</b> demand (the share of the course naming the concept&rsquo;s dishes) 35%, the menu gap (how few of the '
              f'{M["n"]} menus we read list them) 30%, an open field (how little the leading venue holds) 20%, and momentum (a clear rise, weighted to the same respondent mix) 15%. '
              'Five stars is the full mark on every part.</p>'
              '<h4 class="iv-h4">Checked against the data and not backed now</h4><ul class="cg-not">'
              + ''.join(f'<li><b>{a}.</b> {b}</li>' for a, b in O.get('not_backed', [])) + '</ul>')
        d8 = (f'<li><b>Venues:</b> the top {min(3, len(cg))} gaps ({_and([c["name"].lower() for c in cg[:3]])}) are the ones with demand, an empty menu line and no owner at the same time.</li>'
              '<li><b>Suppliers:</b> each gap is a range story: the dishes, the menus that lack them and the venues guests already name.</li>'
              '<li><b>Investors:</b> read the stars with the watch line; a five-star gap with a seasonal risk needs a format that works all year.</li>')
        finding(8, 'concept-gaps', 'Concept gaps', f'{len(cg)} concept gaps, scored from today&rsquo;s data', t8, d8)

    # 9 to 11: occasions, formats, investable theses and the questions to ask first (from the 2026 report, counts live)
    import r26
    body.append(r26.openings_more(O))

    # how solid
    hq = H['quarters']
    hb = ('<div class="op-health" id="solid"><h3 class="iv-h3">How solid is this?</h3><ul>'
          + ''.join(f'<li>The top {COURSE[t["k"]]} share ({t["l"].lower()}, {pct(t["p"], 1)}) is accurate to about &plusmn;{t["moe"]:.1f} points, from {t["n"]:,} answers.</li>' for t in H['top'][:2])
          + f'<li>{pct(H["trade"])} of the panel work in the trade and {pct(H["glasgow"])} of venue mentions are in Glasgow. Shares, not counts, are used so smaller cities compare fairly, and the trade split above shows where it matters.</li>'
          + f'<li>{pct(H["once"])} of the {H["venues"]:,} venues are named by one guest only, so a single mention is normal. The top 20 venues hold {pct(H["top20"])} of all mentions; no venue dominates.</li>'
          + f'<li>The current quarter has {hq[-1]} interviews so far against {max(hq)} in the busiest; quarter-on-quarter moves are only called when they pass a significance test.</li>'
          + f'<li>Menu prices come from {M["n"]} menus, enough for a guide, not a price index.</li>'
          + ('<li>Pairings and the trade split read each guest&rsquo;s whole answer from the Responses sheet. Many pairs are tested at once, so a pairing is only reported at p &lt; 0.01.</li>' if O.get('mp') else '')
          + '</ul>'
          + '<p>More on the method and outside checks: <a href="/analysis/trust">Can we trust it?</a></p></div>')
    sub = ('A consultant&rsquo;s read of the same answers: not what is popular, but where demand is not yet met. Seven findings, each with what a venue, a supplier '
           'or a foodie can do about it, then how solid the evidence is.')
    fl = findings(O)
    if O.get('concepts'):
        fl.append(dict(id='concept-gaps', t='Concept gaps, scored live', s=f"Top: {O['concepts'][0]['name'].lower()} ({O['concepts'][0]['stars']} of 5). {len(O['concepts'])} gaps rebuilt from today&rsquo;s data."))
    fl += [dict(id='occasions', t='Seven dining occasions, and the gap in each', s='The celebration, the first date, the work lunch, the treat, the group, the regular and the walk-in.'),
           dict(id='theses', t='Five investable theses', s='Independent groups, the dessert destination, district formation, hotel partnerships and brunch.'),
           dict(id='before-you-invest', t='Five questions before you invest', s='A reason to visit, a signature, digital basics, modelled economics and a clear occasion.')]
    glance = ('<ol class="op-glance">' + ''.join(
        f'<li><a href="#{x["id"]}"><span>{i}</span><b>{x["t"]}</b><em>{re.sub(r"<[^>]+>", "", x["s"])}</em></a></li>' for i, x in enumerate(fl, 1))
        + '</ol>')
    return chap(4, 'Where are the openings?', headline(O), sub, glance + ''.join(body) + hb, 'openings', part='Question four')


CSS = ('.cg-table td{vertical-align:top}.cg-table td small{display:block;color:var(--muted,#666);margin-top:4px;font-size:13px;line-height:1.45}'
       '.cg-st{color:var(--gold,#e5b80b);letter-spacing:1px;white-space:nowrap;font-size:16px}.cg-st i{font-style:normal;color:var(--line,#ddd)}'
       '.cg-how{font-size:14px;color:var(--muted,#555)}.cg-not li{margin:6px 0}.iv-h4{font-size:16px;margin:18px 0 6px}'
       '.op-glance{list-style:none;margin:18px 0 8px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}'
       '.op-glance a{display:block;height:100%;padding:14px 16px;background:#fff;border:1px solid var(--line,#ddd);border-top:3px solid var(--gold,#e5b80b);border-radius:4px;text-decoration:none;color:inherit}'
       '.op-glance a:hover{border-color:var(--navy,#1d2b53)}.op-glance span{font:700 12px/1 var(--sans,inherit);color:var(--muted,#666)}'
       '.op-glance b{display:block;margin:6px 0 4px;font-size:16px;line-height:1.3}.op-glance em{display:block;font-style:normal;font-size:13px;line-height:1.45;color:var(--muted,#555)}'
       '.op-f{scroll-margin-top:120px}'
       '.op-f{border-top:1px solid var(--line,#ddd);padding:28px 0 8px;margin-top:8px}'
       '.op-k{font:700 12px/1 var(--sans,inherit);letter-spacing:.08em;text-transform:uppercase;color:var(--muted,#666);display:flex;align-items:center;gap:10px;margin:0 0 6px}'
       '.op-k span{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--gold,#e5b80b);color:var(--ink,#111);font-size:12px;letter-spacing:0}'
       '.op-f h3.iv-h3{margin:0 0 10px;font-size:clamp(20px,2.4vw,26px)}'
       '.op-txt{max-width:72ch}.op-txt p{margin:0 0 10px}'
       '.op-do{border-left:4px solid var(--gold,#e5b80b);background:var(--paper,#f7f5ef);padding:12px 16px;margin:12px 0 18px;max-width:72ch}'
       '.op-do>b{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}.op-do ul{margin:0;padding-left:18px}.op-do li{margin:4px 0}'
       '.op-card{max-width:900px}.op-src{font-size:12px;color:var(--muted,#666);margin:10px 0 0}'
       '.op-tab{overflow-x:auto}.op-tab table{border-collapse:collapse;width:100%;font-size:14px}.op-tab th,.op-tab td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line,#e5e5e5);white-space:nowrap}'
       '.op-city{margin:14px 0 4px;font-size:15px}.op-all td{font-weight:700;border-top:2px solid var(--ink,#111)}.op-tab th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted,#666)}.op-tab td:nth-child(n+2){font-variant-numeric:tabular-nums}'
       '.op-pairs>div{display:grid;grid-template-columns:150px 1fr;gap:4px 12px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line,#eee)}'
       '.op-pairs>div>span{grid-row:span 2;font-weight:600}.op-pairs p{margin:0;display:flex;align-items:center;gap:8px;font-size:13px}'
       '.op-pairs i{display:block;height:10px;border-radius:2px;flex:none;max-width:calc(100% - 96px)}.op-pairs p b{white-space:nowrap;flex:none}'
       '.op-g{background:#b9b3a3}.op-d{background:var(--navy,#1d2b53)}'
       '.op-health{background:var(--paper,#f7f5ef);padding:18px 22px;margin:24px 0 0;max-width:820px}.op-health ul{margin:6px 0 10px;padding-left:18px}.op-health li{margin:5px 0}'
       '@media(max-width:640px){.op-pairs>div{grid-template-columns:1fr}.op-pairs>div>span{grid-row:auto}}')


if __name__ == '__main__':
    O = compute()
    for f in findings(O):
        print('-', f['t'], '|', re.sub('<[^>]+>', '', f['s']))
    print(json.dumps({k: O[k] for k in ('tie_course', 'menus', 'dream', 'comfort', 'trade', 'health')}, default=str)[:1500])
    print([(d['l'], round(d['open'])) for d in O['open']])
