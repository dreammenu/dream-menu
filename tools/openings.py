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
    out['tie_course'] = tie_course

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
                               tie=min(100.0, 100 * vm / c['n']), lead=vs[0][1]['n'], lead_c=vs[0][1]['c'] or vs[0][1].get('co') or '',
                               lead_s=100 * vs[0][0] / vm, glt=glt, gl_lead=gl[0][1]['n'] if gl else '', gl_s=100 * gl[0][0] / glt if glt else 0))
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
    for grp in ('Seafood', 'Potatoes and fries', 'Steak and beef', 'Cocktails', 'Vegetables and salad'):
        row = {k: G[k].get(grp) for k in G}
        if all(v is not None for v in row.values()):
            trade.append(dict(l=grp, **row))
    out['trade'] = trade
    out['groups_n'] = gn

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
    return out


# ------------------------------------------------------------------------------------------------ words
def headline(O):
    return 'Dessert is the course nobody owns, and most favourite dishes are still up for grabs'


def findings(O):
    """One line per finding, for the hubs and the home page."""
    tc, H = O['tie_course'], O['health']
    stp = next((d for d in O['dishes'] if d['l'] == 'Sticky toffee pudding'), None)
    f = []
    f.append(dict(id='dessert', t='Dessert is the course nobody owns',
                  s=f"{pct(tc['s']['p'])} of dream starters name a venue, only {pct(tc['p']['p'])} of desserts. "
                    + (f"{stp['ans']} guests dream of sticky toffee pudding; {pct(stp['tie'])} say where." if stp else '')))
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
    if O['trade']:
        sea = next((t for t in O['trade'] if t['l'] == 'Seafood'), None)
        pot = next((t for t in O['trade'] if t['l'] == 'Potatoes and fries'), None)
        if sea and pot:
            f.append(dict(id='trade', t='Chefs dream of seafood; creators dream of chips',
                          s=f"Seafood is {pct(sea['Industry'], 1)} of trade answers against {pct(sea['Creators'], 1)} for creators; potatoes and fries {pct(pot['Creators'], 1)} against {pct(pot['Industry'], 1)}."))
    return f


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

    def finding(i, fid, kick, title, text, do, chart=''):
        body.append(f'<div class="op-f" id="{fid}"><p class="op-k"><span>{i}</span>{kick}</p><h3 class="iv-h3">{title}</h3>'
                    f'<div class="op-txt">{text}</div><div class="op-do"><b>What to do</b><ul>{do}</ul></div>{chart}</div>')

    # 1. dessert
    t1 = (f'<p>Half of all dream starters and mains come with a place attached: {pct(tc["s"]["p"])} of starter answers and {pct(tc["m"]["p"])} of main answers name a venue. '
          f'Sides drop to {pct(tc["d"]["p"])} and desserts to {pct(tc["p"]["p"])}. Guests love dessert in general, but few can say where theirs comes from.</p>'
          + (f'<p>Sticky toffee pudding is the clearest case. {stp["ans"]} guests named it as their dream dessert, the second most of any, yet only {pct(stp["tie"])} said where, '
             f'and the most-named venue holds {pct(stp["lead_s"])} of those few. ' if stp else '')
          + (f'Tiramisu, the top dessert, is tied to a venue {pct(tir["tie"])} of the time.</p>' if tir else '</p>')
          + f'<p>The menus explain part of it. For {M["no_dessert"]} of the {M["n"]} menus we read, there was no dessert list we could find or read online: '
            f'some keep desserts on a separate card or as a picture, which a guest searching on a phone cannot read either. '
            f'Those that do list desserts print a median of {M["lines"]["p"]:.0f}, against {M["lines"]["m"]:.0f} mains.</p>')
    d1 = ('<li><b>Venues:</b> make one dessert famous. Name it, photograph it and put it on the online menu; the field is open in every city.</li>'
          '<li><b>Suppliers:</b> sell dessert as a range with a story (one signature, one classic, one light), not as a freezer line.</li>'
          '<li><b>Foodies:</b> the <a href="/trends/sticky-toffee-pudding">sticky toffee pudding</a> and <a href="/trends/tiramisu">tiramisu</a> pages list where guests do go.</li>')
    c1 = _card('Dream answers that name a venue, by course', f'Share of each course&rsquo;s answers that came with a named venue.',
               _bars([(COURSE[k].capitalize() + 's', tc[k]['p']) for k in 'smdp'], 100),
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

    # 5. trade against creators and enthusiasts
    if O['trade']:
        tr = {t['l']: t for t in O['trade']}
        sea, pot = tr.get('Seafood'), tr.get('Potatoes and fries')
        gn = O['groups_n']
        t5 = (f'<p>The panel has three kinds of guest: {gn.get("Industry", 0)} in the trade, {gn.get("Creators", 0)} food creators and {gn.get("Enthusiasts", 0)} enthusiasts. '
              + (f'Their dreams differ where it matters for a menu. Seafood is {pct(sea["Industry"], 1)} of trade answers but {pct(sea["Creators"], 1)} of creators&rsquo;; '
                 f'potatoes and fries are {pct(pot["Creators"], 1)} of creators&rsquo; answers against {pct(pot["Industry"], 1)} for the trade.</p>' if sea and pot else '</p>')
              + '<p>Enthusiasts sit in between. A menu written by a kitchen to please other cooks will lean further into seafood than the guests who post about it.</p>')
        d5 = ('<li><b>Venues:</b> test a new menu on guests, not just the team: the trade&rsquo;s favourites are not the public&rsquo;s.</li>'
              '<li><b>Marketing:</b> creators drive reach, and they post the comfort sides. Make the chips worth a photo.</li>')
        c5 = _card('What each group dreams of', 'Share of each group&rsquo;s food and drink answers, by food group.',
                   '<div class="op-tab"><table><thead><tr><th>Food group</th><th>Trade</th><th>Creators</th><th>Enthusiasts</th></tr></thead><tbody>'
                   + ''.join(f'<tr><td>{t["l"]}</td><td>{pct(t["Industry"], 1)}</td><td>{pct(t["Creators"], 1)}</td><td>{pct(t["Enthusiasts"], 1)}</td></tr>' for t in O['trade'])
                   + '</tbody></table></div>', f'Source: Dream Menu interviews to {day(O["built"])}, guests who answered the dish questions, by how they describe themselves.')
        finding(5, 'trade', 'Who is asking', 'Chefs dream of seafood; creators dream of chips', t5, d5, c5)

    # how solid
    hq = H['quarters']
    hb = ('<div class="op-health" id="solid"><h3 class="iv-h3">How solid is this?</h3><ul>'
          + ''.join(f'<li>The top {COURSE[t["k"]]} share ({t["l"].lower()}, {pct(t["p"], 1)}) is accurate to about &plusmn;{t["moe"]:.1f} points, from {t["n"]:,} answers.</li>' for t in H['top'][:2])
          + f'<li>{pct(H["trade"])} of the panel work in the trade and {pct(H["glasgow"])} of venue mentions are in Glasgow. Shares, not counts, are used so smaller cities compare fairly, and the trade split above shows where it matters.</li>'
          + f'<li>{pct(H["once"])} of the {H["venues"]:,} venues are named by one guest only, so a single mention is normal. The top 20 venues hold {pct(H["top20"])} of all mentions; no venue dominates.</li>'
          + f'<li>The current quarter has {hq[-1]} interviews so far against {max(hq)} in the busiest; quarter-on-quarter moves are only called when they pass a significance test.</li>'
          + f'<li>Menu prices come from {M["n"]} menus, enough for a guide, not a price index.</li></ul>'
          + '<p>More on the method and outside checks: <a href="/analysis/trust">Can we trust it?</a></p></div>')
    sub = ('A consultant&rsquo;s read of the same answers: not what is popular, but where demand is not yet met. Five findings, each with what a venue, a supplier '
           'or a foodie can do about it, then how solid the evidence is.')
    return chap(4, 'Where are the openings?', headline(O), sub, ''.join(body) + hb, 'openings', part='Question four')


CSS = ('.op-f{border-top:1px solid var(--line,#ddd);padding:28px 0 8px;margin-top:8px}'
       '.op-k{font:700 12px/1 var(--sans,inherit);letter-spacing:.08em;text-transform:uppercase;color:var(--muted,#666);display:flex;align-items:center;gap:10px;margin:0 0 6px}'
       '.op-k span{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--gold,#e5b80b);color:var(--ink,#111);font-size:12px;letter-spacing:0}'
       '.op-f h3.iv-h3{margin:0 0 10px;font-size:clamp(20px,2.4vw,26px)}'
       '.op-txt{max-width:72ch}.op-txt p{margin:0 0 10px}'
       '.op-do{border-left:4px solid var(--gold,#e5b80b);background:var(--paper,#f7f5ef);padding:12px 16px;margin:12px 0 18px;max-width:72ch}'
       '.op-do>b{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}.op-do ul{margin:0;padding-left:18px}.op-do li{margin:4px 0}'
       '.op-card{max-width:760px}.op-src{font-size:12px;color:var(--muted,#666);margin:10px 0 0}'
       '.op-tab{overflow-x:auto}.op-tab table{border-collapse:collapse;width:100%;font-size:14px}.op-tab th,.op-tab td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line,#e5e5e5);white-space:nowrap}'
       '.op-tab th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted,#666)}.op-tab td:nth-child(n+2){font-variant-numeric:tabular-nums}'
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
