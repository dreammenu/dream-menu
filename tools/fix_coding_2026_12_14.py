#!/usr/bin/env python3
"""Coding consistency audit (11 Dec 2026, Gordon: "I need consistency at all levels of grouping and categorising").

Every coded answer was checked against its text by tools/check_coding.py (each code's keyword pattern in
tools/dish_keywords.py, plus a check for a decisive dish word such as soup, pizza or burger that belongs to another
family) and every flagged answer was read. Rules applied, the same everywhere:
  * an answer is coded to the dish the guest chose: the first one named, unless they say another is the one
    ("I should say fries but I have to pick the burnt ends"); two people in one answer keep the first person's dish;
  * one dish in different versions is one dish (the 4 Dec rules): a pasta dish is pasta whatever is in it (crab
    linguine, lamb raviolo, duck lasagne), a noodle dish is noodles, every soup is soup;
  * the most precise code that fits ("prime rib" is ribeye, as elsewhere; crab ravioli is ravioli; steak frites);
  * a venue credited for an answer that names one venue takes the answer's code; where an answer names several
    venues each venue keeps the dish it is named for, coded from the same course list.

Run once, before build_weights.py; safe to rerun (recorded in static-counts.json 'applied').
  * FOOD: recodes tools/data/respondent-rows.json (and the hand-coded new-interviews-*.json batches the rows came
    from); build_weights.py recounts every food trend from the rows.
  * DRINKS: recodes tools/data/drinks-new-series.json rows, applies each recode to the published drink totals in
    partner-data.js (n, shares, quarterly lines for answers to the original question, early/recent pools and test)
    and to the drink card in static-counts.json.
  * VENUES: rewrites the dish on tools/data/venue-ledger.json records to match, and writes
    tools/data/venue-mention-fixes-2026-12-13e.json (move ops) for fix_venue_mentions.py.
"""
import glob, json, math, os, re, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools/data')
import category_recodes_2026_11_26 as CR  # noqa: E402

TAG = 'fix_coding_2026_12_14'
SC_FN = 'tools/data/static-counts.json'
SC = json.load(open(SC_FN, encoding='utf-8'))
if TAG in SC['applied']:
    print('already applied'); sys.exit(0)

# ---------------------------------------------------------------- food: (course, sheet row) -> code
FOOD = {
    ('d', 18): "Meat on the side (steak, venison, bone marrow)",
    ('s', 22): "Fried Italian bites (suppli, fritti)",
    ('s', 30): "Vegetable starters (other)",
    ('s', 33): "Fried Italian bites (suppli, fritti)",
    ('m', 38): "Smash burger",
    ('p', 39): "Sticky toffee pudding",
    ('m', 40): "Tapas / small plates",
    ('s', 40): "Squid / calamari / octopus",
    ('m', 44): "Burger (other)",
    ('m', 57): "Vegetarian / vegan main",
    ('m', 60): "Burger (other)",
    ('p', 64): "Basque cheesecake",
    ('p', 68): "Tiramisu",
    ('s', 72): "Lentil / pea / veg soup",
    ('s', 74): "Corn ribs / elote",
    ('m', 103): "Thai dishes (other)",
    ('p', 106): "Cheese board",
    ('p', 113): "Basque cheesecake",
    ('s', 117): "Empanadas",
    ('m', 120): "Pasta (other)",
    ('m', 134): "Burger (other)",
    ('m', 158): "Thai dishes (other)",
    ('d', 165): "Fried pickles (frickles)",
    ('d', 173): "Other",
    ('m', 193): "Sunday roast / roast dinner",
    ('d', 222): "Chaat",
    ('s', 222): "Fish (other)",
    ('s', 233): "Fish (other)",
    ('m', 237): "Ravioli / filled pasta",
    ('s', 237): "Lentil / pea / veg soup",
    ('m', 246): "Korean (bibimbap, bulgogi, KFC)",
    ('p', 267): "Tiramisu",
    ('d', 271): "Spring rolls",
    ('p', 288): "Lemon tart",
    ('s', 290): "Steak tartare / carpaccio",
    ('m', 301): "Fish (other)",
    ('m', 308): "Ethiopian / African",
    ('s', 316): "Lentil / pea / veg soup",
    ('p', 359): "Ice cream (other)",
    ('d', 415): "Other",
    ('m', 433): "Chinese dishes (other)",
    ('s', 435): "Salad (other)",
    ('m', 437): "Burger (other)",
    ('m', 442): "Rack of lamb / lamb chops",
    ('d', 443): "Chaat",
    ('s', 450): "Soup (other)",
    ('m', 454): "Soup / stew",
    ('d', 472): "Other",
    ('m', 482): "Donburi / teriyaki / Japanese",
    ('s', 487): "Sourdough / bread and butter",
    ('d', 519): "Chaat",
    ('d', 520): "Creamed spinach / greens",
    ('d', 544): "Pasta",
    ('m', 548): "Pizza (other)",
    ('p', 550): "Ice cream (other)",
    ('s', 556): "Lentil / pea / veg soup",
    ('p', 558): "Ice cream (other)",
    ('m', 592): "Cod / hake / white fish",
    ('s', 598): "Vegetable starters (other)",
    ('m', 609): "Sunday roast / roast dinner",
    ('m', 615): "Burger (other)",
    ('d', 628): "Chunky / triple-cooked chips",
    ('m', 635): "Steak (unspecified cut)",
    ('p', 643): "Ice cream (other)",
    ('s', 644): "Lentil / pea / veg soup",
    ('s', 670): "Lentil / pea / veg soup",
    ('d', 672): "Chaat",
    ('p', 690): "Sundae / knickerbocker glory",
    ('s', 690): "Lentil / pea / veg soup",
    ('m', 698): "Pizza (other)",
    ('s', 711): "Pakora / bhaji",
    ('m', 717): "Seafood pasta",
    ('d', 734): "Cheese (other)",
    ('s', 735): "Soup (other)",
    ('s', 739): "Soup (other)",
    ('m', 756): "Pizza (other)",
    ('m', 757): "Pizza (other)",
    ('m', 769): "Tapas / small plates",
    ('d', 772): "Potatoes (other)",
    ('p', 782): "Ice cream (other)",
    ('p', 787): "Ice cream (other)",
    ('m', 793): "Tapas / small plates",
    ('m', 801): "Pizza (other)",
    ('s', 802): "Other",
    ('m', 811): "Mac and cheese",
    ('s', 811): "Lentil / pea / veg soup",
    ('s', 827): "Smoked salmon / cured fish",
    ('s', 839): "Seafood soup / chowder / bisque",
    ('m', 841): "Sushi / sashimi",
    ('p', 844): "Chocolate (other)",
    ('m', 846): "Chicken (other)",
    ('s', 846): "Lentil / pea / veg soup",
    ('m', 857): "Pizza (other)",
    ('m', 872): "Pork (other)",
    ('p', 879): "Tiramisu",
    ('m', 885): "Pizza (other)",
    ('d', 900): "Other",
    ('s', 904): "Fish (other)",
    ('m', 938): "Tapas / small plates",
    ('s', 940): "Chicken (other)",
    ('d', 950): "Potatoes (other)",
    ('m', 953): "Ravioli / filled pasta",
    ('d', 954): "Caesar salad",
    ('d', 967): "Hummus / dips",
    ('m', 967): "Tacos",
    ('p', 979): "Tart (other)",
    ('s', 982): "Tomato soup",
    ('d', 984): "Onion rings",
    ('m', 999): "Duck",
    ('s', 999): "Oysters",
    ('m', 1001): "Caribbean",
    ('s', 1003): "Tomato soup",
    ('m', 1013): "Pork (other)",
    ('m', 1018): "Chinese dishes (other)",
    ('p', 1042): "Tiramisu",
    ('m', 1043): "Pizza (other)",
    ('s', 1064): "Cheese (other)",
    ('m', 1067): "Ramen",
    ('p', 1067): "Doughnuts / bomboloni",
    ('d', 1068): "Mash / pomme puree",
    ('m', 1068): "Fried chicken",
    ('p', 1077): "Croissants / pastries / cinnamon buns",
    ('p', 1079): "Ice cream (other)",
    ('d', 1081): "Hummus / dips",
    ('s', 1095): "Oysters",
    ('s', 1113): "Cheese (other)",
    ('p', 1115): "Cannoli / Italian pastries",
    ('m', 1123): "Pizza (other)",
    ('p', 1127): "Ice cream (other)",
    ('m', 1129): "Burger (other)",
    ('m', 1160): "Vegetarian / vegan main",
    ('m', 1176): "Chinese dishes (other)",
    ('m', 1178): "Sushi / sashimi",
    ('m', 1184): "Other",
    ('m', 1192): "Lamb (other)",
    ('p', 1204): "Drink instead of dessert",
    ('s', 1207): "Salad (other)",
    ('s', 1211): "Croquettes / croquetas",
    ('p', 1223): "Ice cream (other)",
    ('s', 1282): "Corn ribs / elote",
    ('m', 1283): "Other",
    ('m', 1284): "Steak frites / steak and chips",
    ('m', 1286): "Ramen",
    ('m', 1290): "Ribeye steak",
    ('m', 1294): "Ravioli / filled pasta",
    ('d', 1295): "Loaded / dirty fries",
    ('m', 1295): "Margherita pizza",
    ('m', 1299): "Wagyu",
    ('p', 1299): "Other",
    ('s', 1300): "Pork belly / pork bites",
    ('d', 1307): "Truffle fries",
    ('m', 1307): "Fillet steak",
    ('s', 1311): "French onion soup",
}

# ---------------------------------------------------------------- drinks: (sheet row, question) -> (old, new)
# question 'k' is the original single drink question before row 1103 and the soft drink question after it; 'a' is
# the alcoholic drink question (from row 1103)
DRINK = {
    (10, 'k'): ('Milkshake', 'Iced coffee / iced latte'),                     # dulce de leche frappe
    (37, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'Cocktail (other / named house cocktail)'),  # Tropical Bird, The Spiritualist
    (160, 'k'): ('Diet Coke / Coke Zero', 'Energy drink'),                    # sugar-free Red Bull
    (161, 'k'): ('Mocktail / alcohol-free', 'Diet Coke / Coke Zero'),         # Diet Coke
    (235, 'k'): ('Bellini / mimosa', 'French 75 / sparkling cocktails'),      # Kir Royale
    (250, 'k'): ('Gin and tonic', 'White Russian / espresso-style'),          # a minty White Russian at Tonic
    (264, 'k'): ('Lemonade / limonata', 'Soft drink (other)'),                # Lilt
    (303, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'Cocktail (other / named house cocktail)'),  # Totally Tropical, The Citizen
    (342, 'k'): ('Tiki (mai tai, zombie)', 'Cocktail (other / named house cocktail)'),  # bramble
    (394, 'k'): ('Limoncello / amaro / digestif', 'Cocktail (other / named house cocktail)'),  # sidecar
    (579, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'IPA / craft beer'),  # session IPA or Sauvignon
    (591, 'k'): ('Mocktail / alcohol-free', 'Latte / flat white / cappuccino'),  # flat white with caramel
    (602, 'k'): ('Mocktail / alcohol-free', 'Milk'),                          # chocolate milk
    (618, 'k'): ('Latte / flat white / cappuccino', 'Cocktail (other / named house cocktail)'),  # Americano cocktail
    (679, 'k'): ('Limoncello / amaro / digestif', 'Wine (other)'),            # Buckfast
    (698, 'k'): ('Cream soda / root beer', 'Italian / craft soda'),           # Club-Mate
    (863, 'k'): ('Cream soda / root beer', 'Orange soda (Fanta, Orangina, Tango)'),  # grape Fanta
    (979, 'k'): ('Limoncello / amaro / digestif', 'Bloody Mary'),             # Buckfast Bloody Mairi
    (986, 'k'): ('Limoncello / amaro / digestif', 'French 75 / sparkling cocktails'),  # Death in the Afternoon
    (1024, 'k'): ('IPA / craft beer', 'Guinness / stout'),                    # Midnight Sun porter first
    (1031, 'k'): ('Gin and tonic', 'Lager / pilsner'),                        # a lager or pale ale
    (1060, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'Juice (orange, apple, fresh)'),  # Sunny D, as row 1253
    (1072, 'k'): ('Port / sherry / dessert wine', 'Lager / pilsner'),         # a cold Messina first
    (1073, 'k'): ('Cream soda / root beer', 'Italian / craft soda'),          # Club Mate, as row 698
    (1120, 'k'): ('Italian / craft soda', 'Iced tea'),                        # peach Nestea
    (1123, 'k'): ('Italian / craft soda', 'Soft drink (other)'),              # Yakult
    (1132, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'Soft drink (other)'),  # passionfruit Rubicon
    (1155, 'k'): ('Orange soda (Fanta, Orangina, Tango)', 'Juice (orange, apple, fresh)'),  # Sunny D, as row 1253
    (1218, 'k'): ('Italian / craft soda', 'Coca-Cola'),                       # Mexican Coca-Cola
    (1158, 'a'): ('Lager / pilsner', 'Cocktail (other / named house cocktail)'),  # Lonkero (gin long drink)
    (1162, 'a'): ('Latte / flat white / cappuccino', 'Cocktail (other / named house cocktail)'),  # Paper Plane
    (1185, 'a'): ('Red wine', 'White wine'),                                  # Cotes du Rhone Blanc
    (1179, 'a'): ('Cocktail (other / named house cocktail)', 'Mocktail / alcohol-free'),  # "No", as other non-drinkers
    (1301, 'k'): ('Pepsi', 'Diet Coke / Coke Zero'),                          # Pepsi Max, as every other Pepsi Max
}

# ---------------------------------------------------------------- venue ledger: (row, course, venue) -> dish, read by hand
SET = {
    (85, 'd', 'malaga-tapas-bearsden-x'): 'Other',
    (200, 'p', 'la-lanterna-x'): 'Drink instead of dessert',
    (769, 'm', 'caffe-parma-x'): 'Seafood pasta',
    (769, 'p', 'chez-janou-paris'): 'Chocolate mousse / pot',
    (785, 'd', 'ichiban-x'): 'Sushi / sashimi / ceviche',
    (907, 's', 'goodfellow-and-steven-edinburgh'): 'Other',
    (1014, 'd', 'sugo-pasta-x'): 'Greek / tomato salad',
    (529, 's', 'ondine-oyster-grill-edinburgh'): 'Seafood soup / chowder / bisque',
    (553, 'm', 'shrimpwreck-x'): 'Sandwich / toastie',
    (1263, 's', 'wingstop-x'): 'Fried chicken / tenders / karaage',
    (520, 'd', 'ardfern-x'): 'Hash brown / rosti',
    (235, 'm', 'the-balmoral-x'): 'Chicken (other)',
    (857, 'd', 'mcdonald-s-x'): 'Chicken tenders / popcorn chicken',
    (734, 'd', 'sylvan-x'): 'Cheese (other)',
    (1089, 'd', 'sylvan-x'): 'Cheese (other)',
    # answers naming several venues: each venue's own dish, from the course's list
    (3, 's', 'el-jefes-x'): 'Other',
    (35, 'm', 'gloriosa-x'): 'Other',
    (86, 'd', 'la-vita-spuntini-city-centre-x'): 'Sourdough / bread and butter',
    (118, 'p', 'eight-coffee-co-x'): 'Drink instead of dessert',
    (247, 'm', 'chawp-pet-noi-thai-street-food-x'): 'Thai dishes (other)',
    (251, 'm', 'ka-pao-x'): 'Fried chicken',
    (265, 's', 'roya-x'): 'Hummus / dips / falafel',
    (272, 'd', 'the-loveable-rogue-x'): 'Cheese (other)',
    (272, 'd', 'salandini-s-x'): 'Pasta',
    (443, 'd', 'razzo-x'): 'Pizza (as a side)',
    (443, 'd', 'paesano-pizza-west-end-x'): 'Pizza (as a side)',
    (531, 'm', 'bistro-eleven-fifty-five-glasgow'): 'Beef (other)',
    (531, 'm', 'ox-and-finch-x'): 'Beef (other)',
    (531, 'm', 'gloriosa-x'): 'Other',
    (737, 's', 'ox-and-finch-x'): 'Hummus / dips / falafel',
    (793, 'm', 'crabshakk-finnieston-x'): 'Fish (other)',
    (838, 'd', 'rickshaw-co-x'): 'Other',
    (859, 'd', 'ardfern-x'): 'Prawns / langoustines',
    (1094, 'd', 'sugo-pasta-x'): 'Greek / tomato salad',
    (1124, 's', 'the-east-end-fox-glasgow'): 'Spring rolls / summer rolls',
    (1130, 'm', 'petit-bao-x'): 'Chinese dishes (other)',
    (1223, 'm', 'smokeys-17-stirling'): 'Nachos / loaded fries',
    (1225, 'm', 'dumpling-banquet-edinburgh'): 'Chinese dishes (other)',
}
# single-venue answers where the venue is named for a different dish from the one the answer is coded to (read by hand)
KEEP = {(14, 's'), (22, 'p'), (80, 'p'), (91, 'p'), (109, 'p'), (118, 'd'), (145, 'p'), (155, 'p'), (158, 'p'), (177, 's'),
        (181, 'p'), (197, 's'), (229, 'm'), (244, 'd'), (256, 'p'), (307, 'p'), (342, 's'), (407, 'm'), (421, 'p'), (432, 'p'),
        (443, 'p'), (448, 'd'), (468, 'p'), (479, 'm'), (520, 's'), (548, 'p'), (585, 'p'), (604, 'm'), (635, 's'), (638, 'p'),
        (654, 's'), (673, 'm'), (684, 'm'), (687, 's'), (687, 'p'), (690, 's'), (693, 'm'), (700, 'p'), (703, 'p'), (737, 'p'),
        (765, 's'), (775, 's'), (821, 'm'), (996, 'p'), (1025, 'p'), (1031, 'p'), (1054, 'm'), (1069, 'm'), (1079, 'm'),
        (1092, 'd'), (1111, 's'), (1127, 'p'), (1130, 's'), (1141, 'm'), (1273, 'm'), (1288, 's'), (1297, 'd')}

# ---------------------------------------------------------------- helpers
def load_js(fn, var):
    s = open(fn, encoding='utf-8').read(); m = re.search(r'window\.' + var + r'\s*=\s*', s)
    obj, end = json.JSONDecoder().raw_decode(s[m.end():]); return s[:m.end()], obj, s[m.end() + end:]


def ztest(c1, n1, c2, n2):
    if not n1 or not n2: return 1.0
    pp = (c1 + c2) / (n1 + n2); se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return 1.0 if se == 0 else math.erfc(abs((c2 / n2 - c1 / n1) / se) / math.sqrt(2))


# ---------------------------------------------------------------- 1. food
RR_FN = 'tools/data/respondent-rows.json'
RR = json.load(open(RR_FN, encoding='utf-8'))
byrow = {r['row']: r for r in RR['rows']}
old_food = {}
for (k, row), raw in FOOD.items():
    r = byrow[row]
    old_food[(k, row)] = r.get(k + 'r')
    c = CR.MERGE.get((k, raw), raw)
    r[k + 'r'] = raw
    r[k] = CR.FAMILY.get(k, {}).get(c, c)
json.dump(RR, open(RR_FN, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# respondent-rows.json is the master copy of coded answers (add_interviews.py appends to it), so the hand-coded
# batch files are left as they were read.

# ---------------------------------------------------------------- 2. drinks
h, P, t_ = load_js('partner-data.js', 'DM_PARTNER')
L = load_js('dm-labels.js', 'DML')[1]
GROUP = {'Iced coffee / iced latte': 'Coffee and tea', 'Latte / flat white / cappuccino': 'Coffee and tea', 'Diet Coke / Coke Zero': 'Soft drinks',
         'French 75 / sparkling cocktails': 'Cocktails', 'Soft drink (other)': 'Soft drinks', 'Pepsi': 'Soft drinks'}
grp = lambda c: GROUP.get(c) or (L.get(c) or [c, ''])[1]
TR = {g['c']: k for k in ('k', 'a') for g in P['trends'][k]['groups']}
early, late = P['method']['early'], P['method']['late']
fam = {k: dict(CR.DRINK_FAMILY[k]) for k in ('k', 'a')}


def qtr(row):
    mo = byrow[row]['mo']; return f"{mo[:4]}-Q{(int(mo[5:7]) - 1) // 3 + 1}"


def counts(t):
    """items (groups, cats, parts) as raw counts per quarter, from the stored shares"""
    out = []
    for lst in [t['groups'], t['cats']] + list(t.get('parts', {}).values()):
        for it in lst:
            it['_cq'] = [round((s or 0) * n / 100) for s, n in zip(it['share'], t['n_q'])]
            out.append(it)
    return out


def finish(t):
    q, nq, N = t['q'], t['n_q'], t['n']
    ei = [i for i, x in enumerate(q) if x in early]; li = [i for i, x in enumerate(q) if x in late]
    n1, n2 = sum(nq[i] for i in ei), sum(nq[i] for i in li)
    for lst in [t['groups'], t['cats']] + list(t.get('parts', {}).values()):
        for it in lst:
            cq = it.pop('_cq')
            it['pct'] = round(100 * it['n'] / N, 1)
            it['share'] = [round(100 * c / n, 1) if n else None for c, n in zip(cq, nq)]
            c1, c2 = sum(cq[i] for i in ei), sum(cq[i] for i in li)
            it['early'] = round(100 * c1 / n1, 1) if n1 else None; it['late'] = round(100 * c2 / n2, 1) if n2 else None
            it['move'] = round(it['late'] - it['early'], 1); it['p'] = round(ztest(c1, n1, c2, n2), 3); it['sig'] = it['p'] < 0.05
    t['cats'].sort(key=lambda x: -x['n'])


ITEMS = {k: counts(P['trends'][k]) for k in ('k', 'a')}


def bump(code, row, d, original):
    """one answer more (d=1) or fewer (d=-1) for a drink code: its group, its family total and the family part"""
    k = TR.get(grp(code))
    if not k:
        raise SystemExit(f'no trend for {code}')
    t = P['trends'][k]; qi = t['q'].index(qtr(row))
    t['n'] += d
    if original:
        t['n_q'][qi] += d
    tgt = fam[k].get(code, code)
    hits = [g for g in t['groups'] if g['c'] == grp(code)]
    hits += [c for c in t['cats'] if c['c'] == tgt]
    hits += [p for p in t.get('parts', {}).get(tgt, []) if p['c'] == code]
    for it in hits:
        it['n'] += d
        if original:
            it['_cq'][qi] += d


NS_FN = 'tools/data/drinks-new-series.json'
NS = json.load(open(NS_FN, encoding='utf-8'))
nsrow = {r['row']: r for r in NS['rows']}
dc = SC['drink_card']; dcc = dict((a, b) for a, b in dc['c'])
for (row, col), (old, new) in DRINK.items():
    original = row < 1103
    bump(old, row, -1, original); bump(new, row, +1, original)
    if not original and row in nsrow:
        r = nsrow[row]
        if r.get(col) != old:
            raise SystemExit(f'drinks-new-series row {row} {col} holds {r.get(col)}, expected {old}')
        r[col] = new
    elif not original:
        # later interviews: the hand-coded batch file the drink series reads (matched on sheet row and month)
        done = 0
        for fn in sorted(glob.glob('tools/data/new-interviews-*.json')):
            d = json.load(open(fn, encoding='utf-8'))
            for r in d.get('rows', []):
                if str(r.get('row')) == str(row) and str(r.get('date', ''))[:7] == byrow[row]['mo'][:7] and r.get(col) == old:
                    r[col] = new; done += 1
                    json.dump(d, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if done != 1:
            raise SystemExit(f'batch file for row {row} {col}: {done} matches')
    for c, d in ((old, -1), (new, +1)):
        lab = dc['map'].get(c)
        if lab:
            dcc[lab] = dcc.get(lab, 0) + d
dc['c'] = sorted([[a, b] for a, b in dcc.items() if b > 0], key=lambda x: -x[1])
for k in ('k', 'a'):
    finish(P['trends'][k])
mv = []
for k in P['order']:
    tt = P['trends'][k]
    for level, lst in (('Group', tt['groups']), ('Dish', tt['cats'])):
        for it in lst:
            if it['sig']: mv.append(dict(level=level, course=tt['label'], c=it['c'], l=it.get('l') or it['c'], move=it['move'], p=it['p']))
P['movers'] = sorted(mv, key=lambda x: -x['move'])
open('partner-data.js', 'w', encoding='utf-8').write(h + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + t_)
json.dump(NS, open(NS_FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- 3. venue ledger
LG_FN = 'tools/data/venue-ledger.json'
LG = json.load(open(LG_FN, encoding='utf-8'))
recs = [r for r in LG['records'] if r.get('venue')]
per = Counter((r['row'], r['course']) for r in recs)
food_now = {(k, r['row']): r.get(k + 'r') for r in RR['rows'] for k in 'smdp'}
have = {(r['row'], r['course'], r['venue']) for r in recs}
missing = [x for x in SET if x not in have]
if missing:
    raise SystemExit(f'venue ledger has no record for {missing}')
ops = []
for r in LG['records']:
    if not r.get('venue'):
        continue
    k, row, v, was = r['course'], r['row'], r['venue'], r['dish']
    new = was
    if (row, k, v) in SET:
        new = SET[(row, k, v)]
    elif k in 'smdp':
        fc = food_now.get((k, row))
        single = per[(row, k)] == 1 and r['source'] != 'queue+'
        if single and (row, k) not in KEEP and fc:
            new = fc
    else:
        d = DRINK.get((row, k))
        if d and was == d[0]:
            new = d[1]
    if new != was:
        r['dish'] = new
        r['dish_label'] = (L.get(new) or [new])[0]
        ops.append(dict(row=row, op='move', v=v, c=k, to_c=k, cat=was, to_cat=new, why='coding consistency audit (11 Dec 2026)'))
LG['note'] += (' Coding consistency audit (11 Dec 2026): every record\'s dish now uses the same code as the food or drink data for '
               'that answer (single-venue answers) or a code from the same course list (answers naming several venues); see tools/fix_coding_2026_12_14.py.')
open(LG_FN, 'w', encoding='utf-8').write(json.dumps(LG, ensure_ascii=False, indent=0))
json.dump(dict(note='Coding consistency audit (11 Dec 2026): venue dish links moved to the code the checked food and drink data and '
                    'venue ledger now give each answer (tools/fix_coding_2026_12_14.py). Course and mention counts are unchanged.',
               ops=ops), open('tools/data/venue-mention-fixes-2026-12-13e.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

SC['applied'].append(TAG)
json.dump(SC, open(SC_FN, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('food recodes', len(FOOD), '| drink recodes', len(DRINK), '| venue dish links moved', len(ops))
