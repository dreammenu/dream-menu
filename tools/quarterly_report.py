"""State of the Menu as a consultancy report (6 Dec 2026).

Called by build_quarterly.py with its prepared data (namespace G). Returns the page body. Layout, exhibits and text
blocks follow the Insight Series (case.css, case.js, tools/cs_kit.py), so the open copy keeps every caption and source
line and swaps the chart itself for the partner placeholder (tools/build_gate.py).

Rules kept here:
- Every figure is read live from the same files every other page reads, with one decimal for shares.
- Public text names only the two moves already public (soup up, cocktails down on the original drink question, with the
  groups that gained, as /analysis/change says). Every other riser or faller appears only inside an exhibit, which is
  partner-only, and exhibit titles never name one (Heads of Terms 3.3 and 3.4).
"""
import math, re
from cs_kit import Ex, hbar, dumbbell, stack, cols, heat, matrix, small_multiples, diverge, sowhat, esc, num
import pb_lens


def build(G):
    P, D, SC, AU, OPJ, MP, AN = G['P'], G['D'], G['SC'], G['AU'], G['OPJ'], G['MP'], G['AN']
    fmt, pct1, dish_link, _and = G['fmt'], G['pct1'], G['dish_link'], G['_and']
    LAST_H, Q_H, n_q = G['LAST_H'], G['Q_H'], G['n_q']
    T = P['trends']
    ex = Ex()
    SRC = f'Dream Menu interviews, {fmt(P["n_all"])} to {LAST_H}'
    SRC_AU = f'Dream Menu menu audit, {AU["n"]} published menus of the venues guests name most, read in November 2026'
    CL = {'s': 'Starter', 'm': 'Main', 'd': 'Side', 'p': 'Dessert'}
    item = lambda k, l: next((x for x in (T[k].get('all') or []) + T[k]['cats'] + T[k]['groups'] if (x.get('l') or x['c']) == l), None)
    lab = lambda x: x.get('l') or x['c']
    aurow = {(r['course'], r['l']): r for r in AU['rows']}
    auprice = {r['course']: r for r in AU['prices']}
    tie = MP.get('venue_tie') or {}
    soup, ck = G['soup'], G['ck']
    stp = G['stp']
    FIND = G['FIND']

    # ------------------------------------------------------------ derived measures
    def need50(k):
        cum = 0
        for i, x in enumerate(sorted(T[k].get('all') or T[k]['cats'], key=lambda x: -x['pct'])):
            cum += x['pct']
            if cum >= 50:
                return i + 1
        return None
    _W = P.get('weighting') or {'ref': {'Industry': 0, 'Creators': 0, 'Enthusiasts': 0}}
    NEED = {k: need50(k) for k in 'smdp'}
    LIST = {k: auprice.get(CL[k], {}).get('count') for k in 'smdp'}
    lead = {k: T[k]['cats'][0] for k in 'smdp'}
    g1 = {k: T[k]['groups'][0] for k in 'smdpa'}
    menu_of = lambda k, l: (aurow.get((CL[k], l)) or {}).get('menus')
    gaps_p = sorted([r for r in AU['rows'] if r['read'] == 'Opportunity' and r['course'] == 'Dessert'], key=lambda r: -r['demand'])
    gaps_all = sorted([r for r in AU['rows'] if r['read'] == 'Opportunity'], key=lambda r: -r['demand'])
    trade = [r for r in MP.get('trade', []) if r['p'] < 0.05]
    oy = next((r for r in trade if r['l'] == 'Oysters'), None)
    chips_t = next((r for r in trade if r['l'] == 'Chips and fries'), None)
    LK = P['look']
    sup = dict(LK['supplier'])
    sup_n = sum(sup.values())
    rising = sum(v for k, v in sup.items() if k.startswith('Rising'))
    press = dict(LK['pressures'])
    four = sum(auprice[c]['median'] for c in ('Starter', 'Main', 'Side', 'Dessert') if c in auprice)
    dream_cost = None
    if FIND.get('price'):
        m = re.search(r'£[\d.]+', FIND['price']['t'])
        dream_cost = m.group(0) if m else None
    owners = OPJ.get('owners', [])
    owned = [o for o in owners if o['lead_s'] >= 20]
    pasta, noodle = item('m', 'Pasta'), item('m', 'Noodles and ramen')
    # 8 Dec 2026: seafood is split; shellfish carries the starter, fish the main
    seafood_s = (T['s'].get('seafood') or {}).get('Shellfish and squid')
    seafood_m = (T['m'].get('seafood') or {}).get('Fish')
    sea_m_menus = next((g['menus'] for g in AU.get('groups', []) if g['course'] == 'Main' and g['l'] == 'Fish'), None)
    sea_s_menus = next((g['menus'] for g in AU.get('groups', []) if g['course'] == 'Starter' and g['l'] == 'Shellfish and squid'), None)
    gain = [g for g in T['a']['groups'] if g.get('sig') and g['move'] > 0]
    qlab = lambda q: f'Q{q.split("-Q")[1]} {q[2:4]}'
    QL = [qlab(q) for q in T['s']['q']]
    groups = P['groups']
    trade_n = next((g['n'] for g in groups if g['g'] == 'Industry'), 0)

    def low_set(k):
        return {i for i, lo in enumerate(T[k].get('low') or []) if lo}

    # ------------------------------------------------------------ 02 the market and the evidence
    iq = P['extra']['interviews_q']
    e_q = ex(f'{fmt(sum(iq))} coded interviews over six quarters',
             'Interviews with a coded dream menu, by quarter. The current quarter is still open.',
             cols([(QL[i], v) for i, v in enumerate(iq)], on=(QL[-1],), note=f'{fmt(P["n_all"])} interviews in all; {fmt(P["n"])} are coded dish by dish.'),
             SRC, data=(['Quarter', 'Interviews'], [[QL[i], fmt(v)] for i, v in enumerate(iq)]))
    gs = sum(g['n'] for g in groups)
    e_who = ex('Who is answering: the trade, creators and enthusiasts',
               'Share of coded interviews by who the guest is.',
               stack([('All guests', f'{fmt(gs)} interviews', [(g['g'], g['n'], k) for g, k in zip(groups, ('k1', 'k2', 'k3'))])],
                     [(g['g'] if g['g'] != 'Industry' else 'Industry (the trade)', k) for g, k in zip(groups, ('k1', 'k2', 'k3'))], named=True),
               SRC, data=(['Group', 'Interviews', 'Share'], [[g['g'], fmt(g['n']), pct1(100 * g['n'] / gs)] for g in groups]))
    cov = G['cov']
    covt = sum(c for _, c in cov) or 1
    e_cov = ex('Where the venue evidence comes from',
               'Share of all venue mentions, by city. Glasgow and Edinburgh are each deep markets.',
               hbar([(n, 100 * c / covt) for n, c in cov], on={cov[0][0], cov[1][0]}, unit='%', dec=1), SRC,
               data=(['City', 'Venue mentions', 'Share'], [[n, fmt(c), pct1(100 * c / covt)] for n, c in cov]))
    ch_market = ('market', 'The evidence', 'A large, food-literate base, deepest in Glasgow and Edinburgh',
                 f'{fmt(P["n_all"])} interviews since September 2025, {fmt(D["meta"]["venues"])} venues named in {D["meta"]["countries"]} countries. '
                 'Every guest gives a full dream menu: a starter, main, side, dessert and drink, and the place that does each best.',
                 f'<div class="prose"><p>This is qualitative fieldwork with a large base, not a representative survey. Its strength is depth: each answer is a whole meal with a venue attached, '
                 f'so the report can say not just what guests want but where they go for it, what they pair it with and whether menus carry it. '
                 f'The trade (chefs, owners and front of house) is {pct1(100 * trade_n / gs)} of the base, which lets us test where the people who write menus and the people who order from them disagree.</p></div>'
                 f'<div class="ex-pair"><div>{e_q}</div><div>{e_who}</div></div>{e_cov}'
                 + sowhat('readers', f'Read the shares as the voice of food-literate diners and the trade; most answers come from Scotland, Glasgow most of all. A dish&rsquo;s share is the share of answers to its course; a move is only called when it passes a significance test between late 2025 and April 2026 onward.'))

    # ------------------------------------------------------------ 03 the shape of demand
    conc = {c['course']: c for c in AN.get('conc', [])}
    srow = []
    for k in 'smdp':
        gg = T[k]['groups']
        top3 = gg[:3]
        rest = 100 - sum(g['pct'] for g in top3)
        srow.append((CL[k] + 's', ' · '.join(g['c'] for g in top3),
                     [(top3[0]['c'], top3[0]['pct'], 'k1'), (top3[1]['c'], top3[1]['pct'], 'k2'), (top3[2]['c'], top3[2]['pct'], 'k3'), ('All other answers', rest, 'k0')]))
    e_conc = ex('Sides and starters are each led by one category; mains are the most evenly spread',
                'Share of each course&rsquo;s answers taken by its three biggest categories, and everything else.',
                stack(srow, [('Leading category', 'k1'), ('Second', 'k2'), ('Third', 'k3'), ('All other answers', 'k0')]), SRC,
                data=(['Course', 'First', 'Second', 'Third', 'Top three'], [[r[0]] + [f'{s[0]} {s[1]:.1f}%' for s in r[2][:3]] + [pct1(sum(s[1] for s in r[2][:3]))] for r in srow]))
    brows = []
    for k in 'smdp':
        brows.append((f'{CL[k]}s: dishes that cover half of answers', NEED[k]))
        if LIST[k]:
            brows.append((f'{CL[k]}s: dishes on the average list', LIST[k]))
    e_breadth = ex('Menus are longest at the main, where guests need least choice',
                   'How many of the most-named dishes it takes to cover half of each course&rsquo;s dream answers, against the number of dishes the average menu lists for that course.',
                   dumbbell([(f'{CL[k]}s', NEED[k], LIST[k]) for k in 'smdp' if LIST[k]], unit='', dec=1, mx=max(LIST[k] or 0 for k in 'smdp') * 1.1,
                            a_lab='Dishes that cover half of guests’ answers', b_lab='Dishes on the average menu', up_lab='more than guests need', down_lab='fewer than guests spread over', diff_lab='dishes'),   # 8 Dec 2026: one row per course, the gap is the finding
                   f'{SRC}; {SRC_AU}', data=(['Course', 'Dishes that cover half of guests’ choices', 'Dishes on the average list'],
                                              [[CL[k], NEED[k], num(LIST[k], 1)] for k in 'smdp']),
                   info='The ring: how many of the most-named dishes it takes, in order, to account for half of that course&rsquo;s dream answers. The dot: how many dishes the average menu we read lists on that course.\nA dot far to the right of the ring means menus offer more choice than guests spread over; a dot to the left, fewer.',
                   act=False)   # 8 Dec 2026: the automatic reads ranked the first column ("Starter leads with 14"), which misread the chart; the chapter text and so-what carry the reading
    ch_shape = ('shape', 'The shape of demand', 'Guests want breadth at the starter and the dessert; menus put it at the main',
                f'Two numbers explain most of the opportunity in this report: how spread out guests&rsquo; choices are on each course, and how many dishes menus offer there.',
                f'<div class="prose"><p>Starters are the most open course. It takes the {NEED["s"]} most-named starters to cover half of all answers, yet one category holds it together: '
                f'shellfish and squid are {pct1(seafood_s["pct"])} of every dream starter. Sides are the opposite, a course of one dish: chips and fries alone take {pct1(item("d", "Chips and fries")["pct"])} and potatoes in every form {pct1(g1["d"]["pct"])}.</p>'
                f'<p>The mismatch is at the two ends of the meal. Menus list {num(LIST["m"], 1)} mains on average, though {NEED["m"]} dishes cover half of dream mains. They list only {num(LIST["p"], 1)} desserts, '
                f'though guests need {NEED["p"]} to cover half of theirs. The dessert list is the shortest on the menu and the one guests most want to be longer.</p></div>'
                f'{e_conc}{e_breadth}'
                + sowhat('operators', f'Move breadth from the main to the dessert. A tighter main list ({_and([lab(x).lower().replace("sunday", "Sunday").replace("cod, hake and white fish", "white fish") for x in sorted(T["m"]["all"], key=lambda x: -x["pct"])[:7]])} together cover {pct1(sum(x["pct"] for x in sorted(T["m"]["all"], key=lambda x: -x["pct"])[:7]))} of dream mains) frees the kitchen to carry two or three more desserts.')
                + sowhat('suppliers', 'The range that wins is deep where guests spread out (shellfish for starters, a dessert programme) and simple where they converge (one excellent chip, one steak specification).'))

    # ------------------------------------------------------------ 04 the dream menu, course by course
    def course_ex(k, title, sub):
        rows = []
        for x in T[k]['cats'][:10]:
            mm = menu_of(k, lab(x)) if (aurow.get((CL[k], lab(x))) or {}).get('read') != 'Not comparable' else None
            rows.append((lab(x), x['pct'], f'on {mm:.1f}% of menus' if mm is not None else ''))
        return ex(title, sub, hbar(rows, on={r[0] for r in rows[:3]}, unit='%', dec=1), f'{SRC}; {SRC_AU}',
                  data=(['Dish', 'Share of answers', 'On menus'], [[r[0], pct1(r[1]), r[2].replace('on ', '').replace(' of menus', '')] for r in rows]))

    sc, pr = lead['s'], T['s']['cats'][1]
    s_tie, m_tie, d_tie, p_tie = (tie.get(k, {}).get('p') for k in 'smdp')
    e_s = course_ex('s', f'{lab(sc)} lead a starter course with no runaway favourite', f'Top ten dream starters, share of starter answers, with the share of menus that list each.')
    e_m = course_ex('m', 'Steak is the one main that dominates its course', 'Top ten dream mains, share of main answers, with the share of menus that list each.')
    e_d = course_ex('d', 'One side dish, then a long tail', 'Top ten dream sides, share of side answers, with the share of menus that list each.')
    e_p = course_ex('p', 'Two desserts lead, and the most-wanted are the least listed', 'Top ten dream desserts, share of dessert answers, with the share of menus that list each.')
    rows1 = ''.join(f'<li>{e}</li>' for e in G['one_dish'])
    sm = lambda h, t: f'<h3 class="qr-h3">{h}</h3><div class="prose"><p>{t}</p></div>'
    ch_menu = ('menu', 'The dream menu', 'Settled at the main and the side, a close race at the start and the finish',
               G['menu_words'],
               f'<div class="card qr-card"><div class="tablewrap" style="border:0"><table class="q-table"><thead><tr><th>Course</th><th>Leads</th><th>Runner-up</th><th>How settled</th><th>Where guests go for the leader</th></tr></thead><tbody>{G["mrows"]}</tbody></table></div>'
               '<p class="pg-mut">Share of each course&rsquo;s answers, all interviews. A close race is under 2 points between first and second. &ldquo;Up for grabs&rdquo;: no venue holds a fifth of the mentions for the dish. <a href="/trends">Every dish</a></p></div>'
               + sm('Starters', f'{lab(sc)} ({pct1(sc["pct"])}) and {lab(pr).lower()} ({pct1(pr["pct"])}) lead, but no starter reaches a tenth of answers. Shellfish is the thread: scallops, prawns and langoustines, oysters, crab, mussels and squid together make up {pct1(seafood_s["pct"])} of dream starters, and it is on {pct1(sea_s_menus)} of the menus we read. '
                    f'Guests name a venue for {pct1(s_tie)} of their starters, the highest of any course: this is where reputations are made.' if s_tie and sea_s_menus is not None else '')
               + e_s
               + sm('Mains', f'Steak is {pct1(lead["m"]["pct"])} of dream mains, more than any other dish on any course except chips. Pasta, counted as one dish, is second at {pct1(pasta["pct"])}, and noodles and ramen third at {pct1(noodle["pct"])}. '
                    f'Fish is {pct1(seafood_m["pct"])} of dream mains and on {pct1(sea_m_menus)} of menus, led by white fish; shellfish, so strong at the start, falls to {pct1(T["m"]["seafood"]["Shellfish and squid"]["pct"])} of mains.' if sea_m_menus is not None else '')
               + e_m + (f'<div class="qr-note"><b>Counted as one dish</b><ul>{rows1}</ul></div>' if rows1 else '')
               + sm('Sides', f'Chips and fries take {pct1(item("d", "Chips and fries")["pct"])} of dream sides and are on {pct1(menu_of("d", "Chips and fries"))} of menus. Green vegetables ({pct1(item("d", "Green vegetables")["pct"])}) and mac and cheese ({pct1(item("d", "Mac and cheese")["pct"])}) follow; mac and cheese is on only {pct1(menu_of("d", "Mac and cheese"))} of menus, the clearest gap on the side list.')
               + e_d
               + sm('Desserts', f'Tiramisu ({pct1(lead["p"]["pct"])}) and sticky toffee pudding ({pct1(item("p", "Sticky toffee pudding")["pct"])}) are a close race, with ice cream third. Tiramisu is on only {pct1(menu_of("p", "Tiramisu"))} of the dessert lists we read, sticky toffee pudding on {pct1(menu_of("p", "Sticky toffee pudding"))} and cheesecake on {pct1(menu_of("p", "Cheesecake"))}. '
                    f'Guests name a venue for only {pct1(p_tie)} of their dream desserts, the lowest of any course.' if p_tie else '')
               + e_p
               + sowhat('operators', 'Treat the leaders as expected dishes and compete where the race is close: the starter and the dessert. A named starter and a named dessert are the two places a menu can still own a dish.'))

    # ------------------------------------------------------------ 05 momentum (partner exhibits; public text names only the public moves)
    short = {'s': 'starters', 'm': 'mains', 'd': 'sides', 'p': 'desserts'}
    panels = [(f'{g1[k]["c"]}, {short[k]}' if short[k] not in g1[k]['c'] and len(g1[k]['c']) < 22 else g1[k]['c'], g1[k]['share'], 'k1') for k in 'smdp']
    e_lines = ex('Each food course&rsquo;s leading category, quarter by quarter',
                 'Share of each course&rsquo;s answers taken by its leading category in each quarter, on one scale. Partner view.',
                 small_multiples(panels, QL, faded=low_set('s'), ymax=50), SRC,
                 data=(['Category'] + QL, [[t] + [('' if v is None else f'{v:.1f}%') for v in vs] for t, vs, _ in panels]),
                 act=False)   # 8 Dec 2026: first-to-last reads started from the 53-answer opening quarter and misread the lines
    _seen, mv = set(), []
    for m in sorted(P['movers'], key=lambda m: (m['level'] != 'Group')):   # soup is both a group and its one dish: list it once
        if (m['l'], m['course'], m['move']) not in _seen:
            _seen.add((m['l'], m['course'], m['move'])); mv.append(m)
    mv.sort(key=lambda m: m['move'])
    mv_rows = [(f'{m["l"]} ({m["course"].lower()}{", group" if m["level"] == "Group" else ""})', m['move']) for m in mv]
    e_mv = ex('Every clear move in the archive, ranked by size',
              'Change in share of the course&rsquo;s answers, July to December 2025 against April 2026 onward, in percentage points. Only moves that pass the significance test. Partner view.',
              diverge(mv_rows, left='Less often chosen', right='More often chosen'), SRC,
              data=(['Item', 'Course', 'Change, points', 'p'], [[m['l'], m['course'], f'{m["move"]:+.1f}', f'{m["p"]:.3f}'] for m in mv]))
    n_up, n_dn = sum(1 for m in mv if m['move'] > 0), sum(1 for m in mv if m['move'] < 0)
    drx = ''
    if ck and ck.get('sig'):
        drx = (f'On the original single drink question, cocktails fell from {pct1(ck["early"])} of picks to {pct1(ck["late"])}, a move beyond chance'
               + (f', while {" as well as ".join(g["c"].lower() for g in gain)} gained.' if gain else '.'))
    ch_move = ('momentum', 'What is moving', 'Two public moves, and the full list for partners',
               'Most of the dream menu is stable from quarter to quarter. Two moves are big enough, and public, to report here.',
               f'<div class="prose"><p><b>Soup has {"more than" if soup["late"] >= 2 * soup["early"] else "nearly"} doubled.</b> Counted as one dish, soup went from {pct1(soup["early"])} of starters in late 2025 to {pct1(soup["late"])} since April 2026, and is now {__import__("starter_rank").since_april(P).replace(" since April 2026", " in that period")}. Across every interview it is {pct1(soup["pct"])} of starters, {__import__("starter_rank").ordinal(__import__("starter_rank").rank(P)[0])} behind {__import__("starter_rank").rank(P)[1].lower()}. It was lowest last winter, so this is not the season.</p>'
               f'<p><b>The drink is moving away from the cocktail.</b> {drx} Cocktails still lead every kind of main, but the gap to wine, beer and spirits is narrowing.</p>'
               f'<p>In all, {len(mv)} dishes and categories pass the significance test, {n_up} chosen more often and {n_dn} less.{__import__("season_check").sentence(__import__("season_check").compute(P))} Partners see each one below with its 95% range and a three-quarter projection, after the quarter-by-quarter line for each course&rsquo;s leader.</p></div>'
               if soup and soup.get('sig') else '<div class="prose"><p>The full list of clear moves is in the partner exhibits below.</p></div>')
    # 8 Dec 2026: the partner briefing's confidence ranges and projections live here now (drawn live by partner/intel.js
    # and trend-charts.js); they replace the static list of clear moves, which showed the same moves without their ranges
    live_mv = ('<div class="qr-live" data-live="partner"><div id="c-forest"></div><span id="next-q"></span><div id="th-fan"></div></div>')
    ch_move = ch_move[:4] + (ch_move[4] + e_lines + live_mv
                             + sowhat('suppliers', 'Plan range changes on clear moves only. A dish that moves a point in one quarter is usually noise; the partner view marks which moves have held for two periods and passed the test.'),)

    # ------------------------------------------------------------ 06 demand against supply
    def scatter(rows):
        return scatter1(rows) + scatter1(rows, True)

    def scatter1(rows, phone=False):
        w, h, pl, pr_, pt, pb = (360, 430, 54, 10, 18, 46) if phone else (660, 400, 66, 18, 18, 46)
        iw, ih = w - pl - pr_, h - pt - pb
        xmax = max(r['demand'] for r in rows) * 1.08
        X = lambda v: pl + iw * math.sqrt(max(v, 0.25)) / math.sqrt(xmax)
        ymax = 75
        Y = lambda v: pt + ih * (1 - v / ymax)
        g = ''.join(f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{pt}" y2="{h - pb}"/><text x="{X(t):.1f}" y="{h - pb + 17}" text-anchor="middle">{t}%</text>' for t in (1, 2, 5, 10, 20) if t <= xmax)
        g += ''.join(f'<line class="grid" x1="{pl}" x2="{w - pr_}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/><text x="{pl - 6}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}%</text>' for t in (0, 25, 50, 75))
        g += f'<line class="axis" x1="{pl}" x2="{w - pr_}" y1="{Y(25):.1f}" y2="{Y(25):.1f}" stroke-dasharray="4 4"/><text class="tv" x="{w - pr_}" y="{Y(25) - 6:.1f}" text-anchor="end">a quarter of menus</text>'
        sty = {'Opportunity': ('k2', 6.5, 1), 'Expected': ('k1', 5.5, 1), 'Crowded': ('k3', 5.5, 1), 'Specialist': ('k0', 3.6, .55)}
        dots, labs = '', ''
        placed = [(X(r['demand']) - 7, X(r['demand']) + 7, Y(r['menus']) + 4) for r in rows if r['l'] in LABEL.get(r['course'], ())]   # labelled dots stay visible
        placed.append((w - pr_ - 112, w, Y(25) - 6))   # the 'a quarter of menus' label keeps its space
        for r in sorted(rows, key=lambda r: r['read'] != 'Specialist', reverse=False):
            k, rad, op = sty[r['read']]
            x, y = X(r['demand']), Y(r['menus'])
            tip = f'<b>{esc(r["l"])}</b> ({r["course"].lower()})<br>{r["demand"]:.1f}% of {r["course"].lower()} answers<br>on {r["menus"]:.1f}% of menus<br>{r["read"]}'
            dots += f'<circle class="{k} ring" cx="{x:.1f}" cy="{y:.1f}" r="{rad}" opacity="{op}" tabindex="0" data-tip="{esc(tip)}"/>'
            if r['l'] in LABEL.get(r['course'], ()):
                first = 'end' if x > w * .7 else 'start'
                tries = [(dy, first) for dy in (4, -9, 17)] + [(dy, 'start' if first == 'end' else 'end') for dy in (4, -9, 17)]
                for dy, anchor in tries:
                    ly, dx = y + dy, (-9 if anchor == 'end' else 9)
                    bx0, bx1 = (x - 7.2 * len(r['l']) - 9, x) if anchor == 'end' else (x, x + 7.2 * len(r['l']) + 9)
                    if bx0 < pl or bx1 > w:
                        continue
                    if not any(abs(ly - py) < 13 and bx0 < px1 and px0 < bx1 and not (px0 < x < px1 and abs(py - y - 4) < 1) for px0, px1, py in placed):
                        placed.append((bx0, bx1, ly))
                        labs += f'<text class="lbl2" x="{x + dx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{esc(r["l"])}</text>'
                        break
        axes = (f'<text x="{pl + iw / 2:.1f}" y="{h - 6}" text-anchor="middle">{"Share of answers (square-root scale)" if phone else "Share of the course&rsquo;s dream answers (square-root scale)"}</text>'
                f'<text x="16" y="{pt + ih / 2:.1f}" text-anchor="middle" transform="rotate(-90 16 {pt + ih / 2:.1f})">Share of menus that list it</text>')
        return f'<svg class="svgc qr-scatter {"sv-phone" if phone else "sv-wide"}" viewBox="0 0 {w} {h}" role="img" aria-label="Dream demand against menu listings, by dish">{g}{dots}{labs}{axes}</svg>'
    pts_rows = [r for r in AU['rows'] if r['read'] != 'Not comparable']
    LABEL = {}
    for r in sorted(pts_rows, key=lambda r: -r['demand']):   # label the dishes the text names: the biggest gaps and the leaders
        if (r['read'] == 'Opportunity' and r['demand'] >= 4) or (r['read'] == 'Expected' and r['demand'] >= 6.5) or r['read'] == 'Crowded':
            LABEL.setdefault(r['course'], set()).add(r['l'])
    e_sc = ex('Demand and supply: what guests dream of against what menus list',
              f'Every dish in the audit, by its share of dream answers on its course and the share of menus that list it ({AU["n"]} menus).',
              scatter(pts_rows), f'{SRC}; {SRC_AU}',
              legend=[('Opportunity: many guests want it, few menus list it', '', 'background:var(--c2)'), ('Expected: many want it, most menus have it', '', 'background:var(--c1)'),
                      ('Crowded: on many menus, fewer guests want it', '', 'background:var(--c3)'), ('Specialist: few want it, few list it', '', 'background:var(--cm)')],
              data=(['Dish', 'Course', 'Demand', 'On menus', 'Grade'], [[r['l'], r['course'], pct1(r['demand']), pct1(r['menus']), r['read']] for r in sorted(pts_rows, key=lambda r: -r['demand'])]),
              info='Each dot is one dish. Further right: more guests dream of it (square-root scale, so small dishes stay readable). Higher: more of the menus we read list it. The dashed line is a quarter of menus.\nAmber dots, low and right, are the gaps: dishes in the top quarter of demand on their course that fewer than a quarter of menus carry. Hover or tap a dot for its figures.')
    e_gap = ex('The biggest gaps on the menu',
               'Dishes in the top quarter of demand on their course that fewer than a quarter of menus list, by share of dream answers.',
               hbar([(f'{r["l"]} ({r["course"].lower()})', r['demand'], f'on {r["menus"]:.1f}% of menus') for r in gaps_all[:10]], on=None, unit='%', dec=1), f'{SRC}; {SRC_AU}',
               data=(['Dish', 'Course', 'Demand', 'On menus'], [[r['l'], r['course'], pct1(r['demand']), pct1(r['menus'])] for r in gaps_all[:10]]))
    over = [r for r in AU['rows'] if r['read'] == 'Crowded']
    pl_rows = [(f'{c}s', auprice[c]['median'], f'middle half £{auprice[c]["lo"]:.2f} to £{auprice[c]["hi"]:.2f}') for c in ('Starter', 'Main', 'Side', 'Dessert') if c in auprice]
    e_price = ex('What each course costs on the menus guests name',
                 'Median menu price by course, in pounds, with the range of the middle half of prices.',
                 hbar(pl_rows, unit='', dec=2, pre='£'), SRC_AU,
                 data=(['Course', 'Median', 'Lower quarter', 'Upper quarter', 'Prices read'], [[c, f'£{auprice[c]["median"]:.2f}', f'£{auprice[c]["lo"]:.2f}', f'£{auprice[c]["hi"]:.2f}', auprice[c]['n']] for c in ('Starter', 'Main', 'Side', 'Dessert') if c in auprice]))
    ch_supply = ('supply', 'Demand against supply', 'The menu gaps are in dessert, comfort sides and the noodle bowl',
                 f'We read {AU["n"]} published menus of the venues guests name most and checked every tracked dish against them. Four grades come out: expected dishes, opportunities, over-supply and niche.',
                 f'<div class="prose"><p>The gaps cluster. Three of the four most-wanted desserts are gaps: {_and([g["l"].lower() for g in gaps_p[:3]])}, each on only {pct1(max(g["menus"] for g in gaps_p[:3]))} or fewer of the dessert lists we read. '
                 f'On the main, noodles and ramen ({pct1(noodle["pct"])} of dream mains) are on {pct1(menu_of("m", "Noodles and ramen"))} of menus, and the Sunday roast on {pct1(menu_of("m", "Sunday roast"))}. '
                 f'On the side, mac and cheese and crispy potatoes are both wanted far more than they are listed.</p>'
                 + (f'<p>Over-supply is rarer and smaller: {_and([o["l"].lower() for o in over])} {"are" if len(over) > 1 else "is"} on a quarter or more of menus but named by few guests. These are not mistakes, since they are easy to prep and share, but they are not what guests dream of.</p>' if over else '')
                 + (f'<p>Price is where the dream parts company with the menu. Four median-priced courses on these menus come to £{four:.2f}; the dream menu, priced at the venues guests name, comes to {dream_cost}. Steak is most of the gap.</p>' if dream_cost else '')
                 + f'</div>{e_sc}{e_gap}{e_price}'
                 + sowhat('suppliers', 'The gaps are a sales list. A premium dessert range (tiramisu, sticky toffee pudding, cheesecake), mac and cheese and crispy potato lines, and a ramen or noodle kit each answer a gap that guests have already named.')
                 + sowhat('operators', 'Before adding a dish, check the gap list: a gap dish has demand waiting for it. Before cutting one, check over-supply: a widely listed dish that few guests dream of is the safest to drop.'))

    # ------------------------------------------------------------ 07 who owns the favourites
    order = [('s', 'Starters'), ('m', 'Mains'), ('d', 'Sides'), ('p', 'Desserts')]
    e_tie = ex('Guests can name a place for half their mains and starters, a third of their desserts',
               'Share of dream answers on each course that come with a venue named.',
               hbar([(l, tie[k]['p'], f'{fmt(tie[k]["named"])} of {fmt(tie[k]["n"])}') for k, l in order if k in tie], on={'Desserts'}, unit='%', dec=1), SRC,
               data=(['Course', 'Venue named', 'Answers', 'Share'], [[l, fmt(tie[k]['named']), fmt(tie[k]['n']), pct1(tie[k]['p'])] for k, l in order if k in tie]))
    e_own = ex('Only one favourite has a clear owner',
               'For each favourite dish, the share of its venue mentions taken by the single most-named venue.',
               hbar([(o['l'], o['lead_s'], f'{o["lead"]}, {o["nv"]} places named') for o in sorted(owners, key=lambda o: -o['lead_s'])], on={o['l'] for o in owned}, unit='%', dec=0), SRC,
               data=(['Dish', 'Leading venue', 'Its share', 'Places named'], [[o['l'], o['lead'], f'{o["lead_s"]}%', o['nv']] for o in owners]))
    gl, ed = G['gl_rows'], G['ed_rows']
    e_ven = ex('The most-named venues in the two deep markets',
               'Share of all venue mentions in each city.',
               f'<div class="ex-pair"><div><h4>Glasgow</h4>{hbar(gl, unit="%", dec=1)}</div><div><h4>Edinburgh</h4>{hbar(ed, unit="%", dec=1)}</div></div>', SRC,
               data=(['City', 'Venue', 'Share'], [['Glasgow', n, pct1(v)] for n, v in gl] + [['Edinburgh', n, pct1(v)] for n, v in ed]))
    sc_o = next((o for o in owners if o['l'] == 'Scallops'), None)
    stk_o = next((o for o in owners if o['l'] == 'Steak'), None)
    ch_own = ('ownership', 'Who owns the favourites', 'Most favourite dishes are still up for grabs',
              'A dish is owned when guests go to one place for it. We measure that two ways: how often guests name a venue at all, and how much of the naming the leading venue takes.',
              f'<div class="prose"><p>Guests name a venue for {pct1(tie["s"]["p"])} of starters and {pct1(tie["m"]["p"])} of mains but only {pct1(tie["p"]["p"])} of desserts: the dessert is remembered as a dish, not as a place. '
              + (f'Of the twelve favourites, only scallops has a clear owner: {sc_o["lead"]} takes {sc_o["lead_s"]}% of scallop mentions. ' if sc_o and sc_o['lead_s'] >= 20 else '')
              + (f'Steak, the biggest main, is spread over {stk_o["nv"]} venues and the leader has {stk_o["lead_s"]}%. ' if stk_o else '')
              + 'That is the opening: a venue that makes a favourite dish its own, by name, on the menu and online, can take a share no one else holds.</p></div>'
              f'{e_tie}{e_own}{e_ven}'
              + sowhat('operators', 'Pick the favourite you already do well and claim it: name it, photograph it, put it on the online menu, and ask guests to say where they had it. Ownership is measured in mentions, and mentions follow names.'))

    # ------------------------------------------------------------ 08 who and where
    dv = sorted(trade, key=lambda r: r['trade'] - r['others'])
    e_tr = ex('Where the trade and other guests disagree',
              'Share of each course&rsquo;s answers from the trade minus the share from other guests, in percentage points. Dishes where the difference passes the test at p &lt; 0.05; faded rows at p &lt; 0.05 but not p &lt; 0.01.',
              diverge([(f'{r["l"]} ({CL[r["k"]].lower()})', r['trade'] - r['others']) for r in dv], dim={f'{r["l"]} ({CL[r["k"]].lower()})' for r in dv if r['p'] >= 0.01},
                      left='Other guests choose it more', right='The trade chooses it more'), SRC,
              data=(['Dish', 'Course', 'Trade', 'Other guests', 'p'], [[r['l'], CL[r['k']], pct1(r['trade']), pct1(r['others']), f'{r["p"]:.4f}'] for r in dv]))
    cats = []
    for g in groups:
        for c, _ in g['top_groups']:
            if c not in cats:
                cats.append(c)
    e_gr = ex('The three groups want the same categories in a different order',
              'Each group&rsquo;s share of all its food and drink answers, by category. Only each group&rsquo;s six biggest categories are shown.',
              heat(['Category'] + [g['g'] for g in groups], [(c, [dict(g['top_groups']).get(c) for g in groups]) for c in cats], fmt=lambda v: f'{v:.1f}%'), SRC)
    rows_c = [r for r in AN['cities']['rows']]
    mk = AN['cities']['markets']
    e_city = ex('Each market has its own signature order',
                'How much more or less often each Scottish market names a dish than all markets together, including outside Scotland (100 = the average). n/a: too few answers to read.',
                heat(['Dish'] + mk[:3], [(r['l'], [None if c['thin'] else c['idx'] for c in r['cells'][:3]]) for r in rows_c if sum(1 for c in r['cells'][:3] if not c['thin']) >= 2], fmt=lambda v: f'{v:.0f}', key=('Named less', 'Named more')), SRC,
                info='Each cell compares a market with all markets together: 100 means the dish takes the same share of that market&rsquo;s venue mentions as everywhere, 200 twice the share. Darker cells are higher.\nBlank cells rest on too few answers to read.')
    sig = [x for x in AN['cities'].get('signature', []) if x.get('c')]
    ch_seg = ('segments', 'Who is asking, and where', 'The trade dreams of oysters; everyone else of chips and fries',
              'The people who write menus and the people who order from them want different things, and so do the cities.',
              '<div class="prose">'
              + (f'<p>The trade picks oysters for {pct1(oy["trade"])} of starters, other guests for {pct1(oy["others"])}. Other guests pick chips and fries for {pct1(chips_t["others"])} of sides, the trade for {pct1(chips_t["trade"])}. '
                 'Pasta, curry and mac and cheese all lean to guests; house salad and oysters to the trade. A menu tested only on the kitchen team will lean the wrong way on exactly these dishes.</p>' if oy and chips_t else '')
              + (f'<p>Glasgow&rsquo;s signature order is the {sig[0]["c"].lower()}, named {sig[0]["idx"] / 100:.1f} times as often as across all markets; Edinburgh&rsquo;s is the {sig[1]["c"].lower()}, {sig[1]["idx"] / 100:.1f} times. '
                 'Edinburgh over-indexes on classic cocktails and on steak; Glasgow on scallops, tiramisu and the margarita.</p>' if len(sig) > 1 else '')
              + f'</div>{e_tr}{e_gr}{e_city}'
              + sowhat('suppliers', 'Sell by market. The same national range needs a different lead in each city: shellfish and Italian desserts in Glasgow, steak and the cocktail bar in Edinburgh.'))

    # ------------------------------------------------------------ 09 drinks and the table
    ag, kg = T['a']['groups'], T['k']['groups']
    e_dr = ex('What guests drink with the dream meal',
              'Share of alcoholic and of soft drink answers, by family.',
              f'<div class="ex-pair"><div><h4>Alcoholic drink, {fmt(T["a"]["n"])} answers</h4>{hbar([(g["c"], g["pct"]) for g in ag], on={ag[0]["c"]}, unit="%", dec=1)}</div>'
              f'<div><h4>Soft drink, {fmt(T["k"]["n"])} answers</h4>{hbar([(g["c"], g["pct"]) for g in kg], on={kg[0]["c"]}, unit="%", dec=1)}</div></div>', SRC,
              data=(['Question', 'Family', 'Share'], [['Alcoholic', g['c'], pct1(g['pct'])] for g in ag] + [['Soft', g['c'], pct1(g['pct'])] for g in kg]))
    drows = [r for r in (MP.get('drinks') or {}).get('rows', []) if r['fam'] == 'Cocktails' and r['level'] == 'group' and r['n'] >= 30]
    base_ck = (MP.get('drinks') or {}).get('base', {}).get('Cocktails')
    e_dm = ex('Cocktails lead with every kind of main',
              f'Share of guests choosing a cocktail as their dream drink, by the category of their dream main (categories with 30 or more guests). Across the {fmt(MP["drinks"]["n"])} guests who named both a main and a drink: {pct1(base_ck)}.' if base_ck else 'Share of guests choosing a cocktail, by the category of their main.',
              hbar([(r['main'], r['share'], f'{r["n"]} guests') for r in sorted(drows, key=lambda r: -r['share'])], unit='%', dec=1), SRC,
              data=(['Main category', 'Guests', 'Cocktail share', 'p against the rest'], [[r['main'], r['n'], pct1(r['share']), f'{r["p"]:.3f}'] for r in drows]))
    deb, pc, tap = G['deb'], G['pc'], G['tap']
    bins = ''.join(f'<li>{esc(t)} <b>{n}</b></li>' for t, n in P['extra']['bin'][:5])
    ch_drink = ('drinks', 'Drinks and the table', 'The drink is chosen for itself, not for the dish',
                f'Cocktails are {pct1(g1["a"]["pct"])} of alcoholic drink picks, and they lead whatever the main.',
                '<div class="prose">'
                + (f'<p>{FIND["with-drinks"]["t"]}. {re.sub("<[^>]+>", "", FIND["with-drinks"]["s"])} Wine pairing is a trade habit more than a guest one.</p>' if FIND.get('with-drinks') else '')
                + f'<p>{drx}</p></div>{e_dr}{e_dm}'
                f'<div class="qr-two"><div class="qr-note"><b>The debates, settled for now</b><ul><li>Irn-Bru beats Coca-Cola, {pc(deb["coke"]["c"]["Irn Bru"], deb["coke"]["n"])} to {pc(deb["coke"]["c"]["Coca Cola"], deb["coke"]["n"])}</li><li>Coffee over tea, {pc(deb["tea"]["c"]["Coffee"], deb["tea"]["n"])} to {pc(deb["tea"]["c"]["Tea"], deb["tea"]["n"])}</li><li>Pineapple on pizza: {pc(deb["pineapple"]["c"]["No"], deb["pineapple"]["n"])} say no</li><li>Water: still {pc(deb["water"]["c"]["Still"], deb["water"]["n"])}, tap {pc(tap, deb["water"]["n"])}</li></ul><p><a href="/eat#fun">All the debates</a></p></div>'
                f'<div class="qr-note"><b>What guests want gone</b><ol>{bins}</ol><p>Guests naming each trend they are tired of. <a href="/case-studies/trend-fatigue">Trend fatigue</a></p></div></div>'
                + G['season']
                + sowhat('suppliers', 'Sell the drinks list on its own merits. A signature cocktail placed beside the steak does more than a wine suggestion, and the alcohol-free line is worth a place on every list.'))

    # ------------------------------------------------------------ 10 the operator view
    PL = {'Energy/utilities': 'Energy and utilities', 'Rent/rates/property costs': 'Rent, rates and property costs', 'Consumer demand / footfall': 'Consumer demand and footfall',
          'Debt / cashflow / financing': 'Debt, cashflow and financing', 'Weather/seasonality': 'Weather and seasonality'}
    pr_rows = [(PL.get(k, k), v) for k, v in LK['pressures'][:8]]
    e_pr = ex(f'Food input costs and energy are the pressures operators name most',
              f'Number of the {LK["n"]} operators in the 2026 Look Ahead survey naming each pressure (more than one allowed).',
              hbar(pr_rows, on={'Food input costs'}, unit='', dec=0), f'2026 Look Ahead survey, {LK["n"]} operators',
              data=(['Pressure', 'Operators'], [[k, v] for k, v in pr_rows]))
    sp_order = [k for k in ('Rising fast ⬆️⬆️', 'Rising slowly ⬆️', 'Stable', 'Unsure') if k in sup]
    e_sp = ex(f'{rising} of {sup_n} operators see supplier prices rising',
              'How operators describe their supplier prices.',
              stack([('Supplier prices', f'{sup_n} operators', [(k.replace(' ⬆️⬆️', '').replace(' ⬆️', ''), sup[k], kk) for k, kk in zip(sp_order, ('k2', 'k1', 'k3', 'k0'))])],
                    [(k.replace(' ⬆️⬆️', '').replace(' ⬆️', ''), kk) for k, kk in zip(sp_order, ('k2', 'k1', 'k3', 'k0'))], named=True),
              f'2026 Look Ahead survey, {LK["n"]} operators', data=(['Answer', 'Operators'], [[k.replace(' ⬆️⬆️', '').replace(' ⬆️', ''), sup[k]] for k in sp_order]))
    acts = dict(LK['actions'])
    ch_ops = ('operators', 'The operator view', 'The menu has to earn its place on every line',
              f'The demand side is only half the picture. In the 2026 Look Ahead survey, {LK["n"]} operators described the costs they are carrying into 2027.',
              f'<div class="prose"><p>{rising} of {sup_n} operators see their supplier prices rising, {sup.get("Rising fast ⬆️⬆️", 0)} of them fast. Food input costs and energy are each named by {press.get("Food input costs", 0)} of {LK["n"]}. '
              f'The responses are on the menu: {acts.get("Price changes", 0)} have changed prices, {acts.get("Supplier changes / renegotiation", 0)} have changed or renegotiated suppliers and {acts.get("Menu engineering / reduced SKUs", 0)} have cut or re-engineered their menus.</p>'
              '<p>That is why the demand evidence matters now. A shorter menu is safer when it keeps the dishes guests dream of and drops the ones they do not, and a supplier is more useful when it can show which lines carry demand. '
              'A small sample, so read it as direction, not a measurement. <a href="/case-studies/operator-confidence">The confidence gap</a> has the full survey.</p></div>'
              f'{e_sp}'
              '<div class="qr-live" data-live="partner"><div id="c-ops"></div></div>'
              + __import__('r26').operator_more(LK)
              + sowhat('suppliers', 'Bring the demand evidence to the price conversation. An operator cutting lines needs to know which to keep; the gap and table-stakes lists in this report are that answer.'))

    # ------------------------------------------------------------ recommendations, watch list, method
    recs = [
        ('Make one dessert famous', f'Name it, photograph it and put it on the online menu. Dessert has the lowest venue recall ({pct1(tie["p"]["p"])}) and the most-wanted desserts are the least listed.', 'High', 'Low', 'Operators'),
        ('Lengthen the dessert list, shorten the main', f'Menus carry {num(LIST["m"], 1)} mains and {num(LIST["p"], 1)} desserts; guests need about {NEED["m"]} and {NEED["p"]}. Move two lines from one to the other.', 'High', 'Medium', 'Operators'),
        ('Build a premium dessert range for short lists', f'Tiramisu, sticky toffee pudding and cheesecake are gaps on most dessert lists. A ready-to-finish range answers them without a pastry section.', 'High', 'Medium', 'Suppliers'),
        ('Lead the starter list with shellfish', f'Shellfish and squid are {pct1(seafood_s["pct"])} of dream starters; scallops, prawns and oysters are the three favourites. Keep shellfish supply steady through the winter.', 'High', 'Medium', 'Operators and suppliers'),
        ('Keep a named soup all year', f'Soup is now {__import__("starter_rank").since_april(P)} ({pct1(soup["late"])}). A named soup, not a soup of the day, is cheap to make, easy to hold and gives the starter list a dish guests remember.', 'Medium', 'Low', 'Operators'),
        ('Cover pasta and noodles as categories', f'One good pasta and one noodle bowl cover {pct1(pasta["pct"] + noodle["pct"])} of dream mains; noodles are on only {pct1(menu_of("m", "Noodles and ramen"))} of menus.', 'Medium', 'Medium', 'Operators and suppliers'),
        ('Test menus on guests, not only the kitchen', 'The trade over-picks oysters and salad and under-picks chips, pasta and curry. A guest panel catches it before print.', 'Medium', 'Low', 'Operators'),
        ('Sell by market', 'Shellfish and Italian desserts lead in Glasgow; steak and the cocktail bar in Edinburgh. Put a different lead line in front of each city.', 'Medium', 'Medium', 'Suppliers'),
    ]
    POS = [(.9, .12), (.8, .64), (.86, .82), (.72, .52), (.8, .1), (.62, .5), (.6, .1), (.52, .66)]   # impact, effort: spread so no two points sit on each other
    e_mx = ex('Where to start: impact against effort', 'Each recommendation placed by its expected impact and the effort to deliver it.',
              matrix([(i + 1, r[0], POS[i][0], POS[i][1]) for i, r in enumerate(recs)]), 'Dream Menu assessment of the recommendations in this report')
    recl = ''.join(f'<li><span class="rn">{i + 1:02d}</span><div><h3>{esc(r[0])}</h3><p>{r[1]}</p><div class="tags"><span class="tg{" hi" if r[2] == "High" else ""}">Impact: {r[2]}</span><span class="tg">Effort: {r[3]}</span><span class="tg">{esc(r[4])}</span></div></div></li>' for i, r in enumerate(recs))
    watch = [
        ('Soup through the winter', f'Soup was at its lowest last October to December. If it holds near {pct1(soup["late"])} this winter, it is a structural change, not a summer one.'),
        ('Dessert listings', f'{OPJ.get("no_dessert", 0)} of the {OPJ.get("menus", 0)} menus we read had no dessert list we could find online. A rise in listed desserts is the first sign venues are acting on the gap.'),
        ('The drink mix', 'Whether wine, beer and spirits keep gaining on the cocktail on the new alcoholic drink question, once two quarters each hold 100 answers.'),
        ('The alcohol-free line', f'No and low alcohol drinks are {pct1(next((g["pct"] for g in T["k"]["groups"] if g["c"] == "No and low alcohol"), 0))} of soft drink picks; the share needs two full quarters each with 100 answers before a move is called.'),
        ('Supplier prices', f'{rising} of {sup_n} operators see prices rising. The next pulse shows whether menus are being cut in response, and which lines go.'),
        ('The quarter&rsquo;s own sample', f'{fmt(n_q)} interviews so far this quarter against {fmt(G["q_prev"])} last quarter. Quarter-on-quarter moves are only called when they pass a significance test.'),
    ]
    ms = [(fmt(P['n_all']), 'interviews'), (fmt(D['meta']['venues']), 'venues named'), (str(AU['n']), 'menus read'), (str(LK['n']), 'operators surveyed'), ('6', 'quarters tracked'), ('p < 0.05', 'test for a clear move')]

    # ------------------------------------------------------------ executive summary
    msgs = [
        (pct1(lead['m']['pct']), 'of dream mains', 'Steak and chips anchor the plate',
         f'Steak leads the mains and chips and fries ({pct1(lead["d"]["pct"])}) the sides. Both are on most menus: expected dishes that must be right but will not set a venue apart.'),
        (str(NEED['s']), 'starters cover half the answers', 'The starter is the most open course',
         f'No starter reaches a tenth of answers, but shellfish and squid hold {pct1(seafood_s["pct"])} of them. Guests name a venue for {pct1(tie["s"]["p"])} of starters: reputations are made here.'),
        (num(LIST['p'], 1), 'desserts on the average list', 'Dessert is the under-served course',
         f'Against {num(LIST["m"], 1)} mains. Tiramisu and sticky toffee pudding lead but are each on only {pct1(menu_of("p", "Tiramisu"))} of dessert lists, and only {pct1(tie["p"]["p"])} of dream desserts come with a venue.'),
        (pct1(soup['late']), 'of starters are soup since April', 'Soup has ' + ('more than' if soup['late'] >= 2 * soup['early'] else 'nearly') + ' doubled',
         f'From {pct1(soup["early"])} in late 2025: a move beyond chance, and not the season, since it was lowest last winter.'),
        (pct1(ck['late']) if ck else '', f'of drinks are cocktails, from {pct1(ck["early"])}' if ck else '', 'The drink is chosen for itself',
         'Cocktails lead with every kind of main but are losing ground on the original drink question, as wine, beer and spirits gain.'),
        (f'{rising} of {sup_n}', 'operators see supplier prices rising', 'The menu has to earn every line',
         'Operators are cutting and re-pricing. The demand evidence shows which lines to keep: the gaps and expected dishes in this report.'),
    ]
    msgs_html = ''.join(f'<li><span class="n">{esc(n)}<small>{esc(u)}</small></span><h3>{h}</h3><p>{t}</p></li>' for n, u, h, t in msgs if n)
    answer = (f'The dream menu is settled where it is easiest to supply, steak and chips, and open where menus are thinnest, the starter and the dessert. '
              f'The next year&rsquo;s gains sit there: a named dessert, a seafood starter range, a soup that stays on all year and a noodle bowl, at a time when operators are cutting lines and need to know which to keep.')
    summary = (f'<section id="summary"><p class="cs-kicker">01 · Executive summary</p><h2>The answer</h2>'
               f'<div class="cs-answer"><small>In one sentence</small><p>{answer}</p></div><ul class="cs-msgs">{msgs_html}</ul>'
               f'<h3 style="margin:26px 0 4px;font-size:17px">What we recommend</h3><ol class="cs-todo">{"".join(f"<li data-n={i + 1}>{esc(r[0])}</li>" for i, r in enumerate(recs))}</ol></section>')

    chapters = [ch_market, ch_shape, ch_menu, ch_move, ch_supply, ch_own, ch_seg, ch_drink, ch_ops]
    secs = [('summary', 'Executive summary')] + [(c[0], c[1]) for c in chapters] + [('recommendations', 'What to do'), ('watch', 'What to watch'), ('method', 'Method and sources')]
    toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
    chap = ''.join(f'<section id="{cid}"><p class="cs-kicker">{k + 2:02d} · {esc(kick)}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>' for k, (cid, kick, h2, lede, body) in enumerate(chapters))
    n0 = len(chapters) + 2
    recs_s = f'<section id="recommendations"><p class="cs-kicker">{n0:02d} · Recommendations</p><h2>What to do</h2><p class="cs-lede">Ranked by impact, for operators and for suppliers. The matrix shows where to start; the list says why.</p>{e_mx}<ol class="recs">{recl}</ol></section>'
    # the hospitality playbooks, read against this quarter (tools/data/playbooks.json, written by the Insight Series report)
    PB = pb_lens.data()
    if PB.get('lessons_by_id'):
        vc = {'Strong': 'ok', 'Mixed': 'mid', 'Gap': 'gap', 'Emerging': 'mid'}
        li = ''.join(f'<li><a href="{L["href"]}">{L["name"]}</a> <small>({L["who"]})</small>'
                     + (f' <span class="pb-v {vc.get(L["verdict"], "mid")}">{L["verdict"]}</span>' if L.get('verdict') else '') + f'<br>{L["line"]}</li>'
                     for L in PB['lessons_by_id'].values())
        recs_s = recs_s.replace('</section>', f'<h3 style="margin:30px 0 6px;font-size:18px">Through the hospitality playbooks</h3>'
                                f'<p class="pg-mut" style="max-width:72ch">The recommendations above follow the lessons of {PB["books"]} hospitality playbooks, from Danny Meyer&rsquo;s Setting the Table to Ray Kroc&rsquo;s Grinding It Out, '
                                f'benchmarked against Dream Menu data in <a href="{PB["url"]}">a report of their own</a>. How the Scottish market reads against each:</p>'
                                f'<ul class="qr-pb">{li}</ul></section>', 1)
    watch_s = (f'<section id="watch"><p class="cs-kicker">{n0 + 1:02d} · Risks and signals</p><h2>What we are watching next quarter</h2><p class="cs-lede">The signals that would change the recommendations, and what each would mean.</p>'
               f'<div class="watch">{"".join(f"<div><h4>{h}</h4><p>{t}</p></div>" for h, t in watch)}</div></section>')
    method_s = (f'<section id="method"><p class="cs-kicker">{n0 + 2:02d} · Appendix</p><h2>Method and sources</h2><div class="method-grid">{"".join(f"<div><b>{esc(v)}</b><span>{esc(l)}</span></div>" for v, l in ms)}</div>'
                f'<div class="prose"><p>Source: Dream Menu, {fmt(P["n_all"])} interviews, September 2025 to {LAST_H}; {AU["n"]} published menus read in November 2026; pairings and venue naming from each guest&rsquo;s full answer; operator figures from the 2026 Look Ahead survey ({LK["n"]} operators). '
                f'Every soup, pasta shape and noodle dish counts once, as guests think of them. A <b>clear move</b> means a two-proportion test between July to December 2025 and April 2026 onward came out at p &lt; 0.05; on drinks the test uses the original single drink question only. '
                f'<b>Weighting:</b> the mix of people interviewed changed (creators were about half of interviews in late 2025, a quarter by late 2026), so food trend figures are weighted to the whole-survey mix of respondent groups ({_W["ref"]["Industry"]:.0f}% trade, {_W["ref"]["Creators"]:.0f}% creators, {_W["ref"]["Enthusiasts"]:.0f}% enthusiasts), with tests on the effective sample size. All-time shares and counts are unweighted. Drink trends are not weighted. '
                'Dream Menu is qualitative fieldwork with food-literate guests, chefs and hospitality staff, not a statistically representative survey. Credit: Dream Menu (dream-menu.com).</p>'
                f'<p><a href="/analysis/trust">How the numbers are made</a> · <a href="/press">Press kit</a> · <a href="/analysis/openings">Where the openings are</a> · <a href="/analysis/demand">Demand against menus</a></p>'
                f'<p class="pg-mut">Editions: {G["editions"]}</p></div></section>')
    nxt = ('<section id="next"><div class="cs-next"><h2>The partner edition</h2><p>Partners see every chart and table in this report, every dish that is clearly rising or falling by course and market, '
           'and a quarterly briefing for their own range or venue.</p><a class="cs-btn" href="#partner">Partner sections</a> <a class="cs-btn" href="/for-business#work">Become a partner</a></div></section>')

    kpis = [(fmt(P['n_all']), 'interviews'), (fmt(D['meta']['venues']), 'venues named'), (str(D['meta']['countries']), 'countries'),
            (str(AU['n']), 'menus read against demand')] + ([(dream_cost, 'the dream menu, priced where guests eat')] if dream_cost else [])
    cover = (f'<div class="cs-strip"><div class="wrap"><b>State of the Menu, {Q_H}.</b> The quarterly market report from Dream Menu, with data to {LAST_H}. Free to read; the charts and data tables are for partners. <a href="/quarterly#signup">Get it by email</a></div></div>'
             f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">{esc(Q_H)}</span><span>Dream Menu · State of the Menu · Quarterly market report</span></div>'
             f'<h1>The quarter <em>in food</em></h1><p class="cs-stand">{G["summary"]}</p>'
             f'<dl class="cs-meta"><div><dt>Written for</dt><dd>Operators, suppliers, the press and foodies and the trade</dd></div><div><dt>The question</dt><dd>What do guests want on the menu, and where are menus missing it?</dd></div>'
             f'<div><dt>Evidence</dt><dd>{fmt(P["n_all"])} interviews, {AU["n"]} menus, {LK["n"]} operators</dd></div><div><dt>For</dt><dd>Operators, suppliers, investors and the trade press</dd></div></dl>'
             f'<div class="cs-kpis">{"".join(f"<div class=cs-kpi><b>{esc(v)}</b><span>{esc(l)}</span></div>" for v, l in kpis)}</div>'
             f'<div class="cs-actions"><button class="cs-btn" type="button" data-print>Save as PDF</button><a class="cs-btn" href="#partner">Partner sections</a></div></div></section>')
    return cover + f'<div class="wrap cs-body">{toc}<article class="cs-art">{summary}{chap}{recs_s}{watch_s}{method_s}{nxt}</article></div>'
