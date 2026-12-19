#!/usr/bin/env python3
"""Ingredient layer (18 Dec 2026, Gordon: "each dish has sub components and ingredients, break these down and use them as
background data for the analysis"; then "Break it down based on best understanding and self research"). Part of the build
since 18 Dec: tools/build_ingredients.py turns the roll-ups into /analysis/ingredients (partners only).

Two layers:
  1. TYPICAL: what a dish is usually made of (a standard recipe, written by hand below: an editorial classification, not
     guest data and not checked dish by dish yet). Family dishes carry only what every version shares; a precise answer
     code (butter chicken, carbonara, Cullen skink) adds or swaps what that version is known for. "~" marks a usual
     accompaniment rather than part of the dish.
  2. STATED: the ingredient words guests actually wrote (already coded in tools/data/generator-rows.json).
Covers the dishes with 12 or more answers on a course. Unweighted counts. Writes tools/data/dish-components.json (the
table) and tools/data/components-rollup.json (the roll-ups).
"""
import json, math, os, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)

# ingredient: (wholesale range, kind, typical allergens)
V = {}
def voc(rng, kind, names, al=''):
    for n in names.split(','):
        V[n.strip()] = (rng, kind, [a for a in al.split(',') if a])
voc('Fresh meat', 'meat', 'beef,lamb,pork,game,offal,liver,roast meat')   # 'roast meat': a roast dinner whose meat the guest did not state (v148 audit)
voc('Fresh meat', 'meat', 'cured pork', 'sulphites')
voc('Poultry', 'meat', 'chicken,duck')
voc('Fish and seafood', 'fish', 'white fish,salmon,raw fish,smoked fish,cured fish', 'fish')
voc('Fish and seafood', 'fish', 'scallops,mussels,oysters,squid', 'molluscs')
voc('Fish and seafood', 'fish', 'prawns,crab,lobster', 'crustaceans')
voc('Dairy and eggs', 'dairy', 'cream,milk,butter,cheese,hard cheese,soft cheese,mascarpone,cream cheese,yoghurt', 'milk')
voc('Dairy and eggs', 'dairy', 'eggs', 'egg')
voc('Frozen', 'dairy', 'ice cream', 'milk,egg')
voc('Fruit and veg', 'plant', 'potato,sweet potato,onion,garlic,tomato,greens,salad leaves,mushrooms,sweetcorn,peppers,chillies,aubergine,root veg,cabbage,cucumber,avocado,herbs,lemon,berries,apple,banana,other fruit,peas,ginger,truffle')
voc('Bakery', 'plant', 'bread,sponge fingers,biscuits', 'gluten')
voc('Bakery', 'dairy', 'pastry', 'gluten,milk')
voc('Dry goods', 'plant', 'flour,pasta,noodles,breadcrumbs', 'gluten')
voc('Dry goods', 'plant', 'oats', 'gluten')   # the FSA lists oats with the cereals containing gluten
voc('Dry goods', 'plant', 'rice,pulses,chickpeas,sugar,coffee,spices,stock,olives,olive oil,coconut milk,corn chips,tortilla,seaweed,dates,vinegar,gelatine,vanilla')
voc('Dry goods', 'plant', 'soy sauce', 'soy,gluten'); voc('Dry goods', 'plant', 'sesame', 'sesame'); voc('Dry goods', 'plant', 'nuts', 'nuts'); voc('Dry goods', 'plant', 'peanuts', 'peanuts')
voc('Dry goods', 'plant', 'mustard', 'mustard'); voc('Dry goods', 'dairy', 'chocolate,caramel', 'milk'); voc('Dry goods', 'dairy', 'mayonnaise', 'egg')
voc('Dry goods', 'fish', 'fish sauce', 'fish'); voc('Dry goods', 'plant', 'frying oil'); voc('Drinks', 'plant', 'wine,spirits', 'sulphites')
V['gelatine'] = ('Dry goods', 'meat', [])

T = {'s': '''Scallops|scallops,butter,garlic,lemon|pan
Soup (other)|onion,stock,~bread|simmer
Prawns / langoustines|prawns,butter,garlic,lemon|grill
Oysters|oysters,lemon,vinegar|raw
Steak tartare / carpaccio|beef,eggs,mustard,~bread|raw
Haggis bon bons / haggis|offal,oats,breadcrumbs,frying oil,~cream|deep-fry
Bruschetta / toast|bread,tomato,garlic,olive oil,herbs|assemble
Dumplings / gyoza / dim sum|flour,pork,cabbage,soy sauce,ginger|steam
Mussels / clams|mussels,wine,garlic,onion,~cream,~bread|steam
Crab|crab,mayonnaise,lemon,~bread|assemble
Sourdough / bread and butter|bread,butter|bake
Squid / calamari / octopus|squid,flour,frying oil,lemon,~mayonnaise|deep-fry
Ceviche / crudo / raw fish|raw fish,lemon,chillies,onion,herbs|raw
Hummus / dips / falafel|chickpeas,sesame,garlic,lemon,olive oil,~bread|assemble
Pate / terrine / foie gras|liver,butter,~bread|chill
Prawn cocktail|prawns,mayonnaise,salad leaves,tomato,lemon|assemble
Arancini|rice,cheese,breadcrumbs,eggs,frying oil|deep-fry
Tapas / small plates selection|~cured pork,~cheese,~potato,~olives,~bread|assemble
Pakora / bhaji|onion,chickpeas,spices,frying oil|deep-fry
Burrata / stracciatella|soft cheese,tomato,olive oil,herbs,~bread|assemble
Chicken wings|chicken,frying oil,chillies,butter|deep-fry
Sushi|rice,raw fish,soy sauce,seaweed|raw
Mushrooms|mushrooms,garlic,butter,~bread|pan
Game (venison, pigeon, quail, duck)|game,~berries|roast
Cheese (other)|cheese,~bread|assemble
Mozzarella sticks / fried cheese|soft cheese,breadcrumbs,eggs,frying oil|deep-fry
Fish (other)|white fish,butter,lemon|pan
Charcuterie / antipasti board|cured pork,cheese,olives,bread|assemble
Fried chicken / tenders / karaage|chicken,flour,frying oil|deep-fry
Fried potatoes / chips|potato,frying oil|deep-fry
Caprese / tomato salad|tomato,soft cheese,olive oil,herbs|assemble
Ribs|pork,sugar,tomato,spices|slow-cook
Nachos|corn chips,cheese,tomato,chillies,~avocado,~cream|bake
Smoked salmon / cured fish|smoked fish,lemon,~bread|assemble
Vegetable starters (other)|root veg,olive oil|roast
Tempura|flour,frying oil,soy sauce,~prawns|deep-fry
Focaccia|bread,olive oil,herbs|bake
Pork belly / pork bites|pork,soy sauce,sugar|slow-cook''',
'm': '''Steak (unspecified cut)|beef,butter,~potato,~frying oil|grill
Pasta (other)|pasta,garlic,olive oil,~hard cheese|boil
Noodles (other)|noodles,soy sauce,stock|simmer
Curry (other)|onion,tomato,spices,garlic,ginger,~rice,~bread|simmer
Pizza (other)|flour,tomato,soft cheese,olive oil|bake
Cod / hake / white fish|white fish,butter,lemon,~potato|pan
Sunday roast / roast dinner|roast meat,potato,root veg,flour,eggs,stock,greens|roast
Burger (other)|beef,bread,cheese,salad leaves,tomato,~potato,~frying oil|grill
Lamb (other)|lamb,garlic,herbs,~potato|roast
Sushi / sashimi|rice,raw fish,soy sauce,seaweed|raw
Steak pie / pies|beef,pastry,stock,onion,~potato|bake
Tacos|tortilla,onion,herbs,lemon,chillies|grill
Venison|game,stock,wine,~root veg,~berries|roast
Kebab / souvlaki / gyros|lamb,bread,salad leaves,tomato,onion,yoghurt|grill
Short rib / braised beef|beef,wine,stock,onion,~potato,~butter|slow-cook
Duck|duck,stock,~potato,~other fruit|roast
Tapas / small plates|~cured pork,~potato,~prawns,~cheese,~bread,olive oil|assemble
Pulled pork / BBQ ribs|pork,sugar,tomato,spices,~bread,~cabbage|slow-cook
Fish (other)|white fish,butter,lemon|pan
Roast chicken|chicken,butter,herbs,stock,~potato|roast
Chicken (other)|chicken,garlic,~potato|roast
Chicken parmigiana / schnitzel|chicken,breadcrumbs,eggs,frying oil,~tomato,~soft cheese,~potato|deep-fry
Thai curry (green, red, massaman)|coconut milk,spices,chillies,herbs,fish sauce,~rice|simmer
Pork (other)|pork,stock,~apple,~potato|roast
Chinese dishes (other)|soy sauce,garlic,ginger,~rice|stir-fry
Fish and chips|white fish,flour,potato,frying oil,~peas,~mayonnaise|deep-fry
Beef Wellington|beef,pastry,mushrooms,cured pork,eggs|bake
Vegetarian / vegan main|root veg,pulses|varies
Fried chicken|chicken,flour,frying oil,spices,~potato|deep-fry
Beef (other)|beef,stock,onion|slow-cook
Lobster|lobster,butter,garlic,lemon,~potato|grill''',
'd': '''Skinny / French fries|potato,frying oil|deep-fry
Creamed spinach / greens|greens,butter,garlic|pan
Mac and cheese|pasta,cheese,milk,butter,flour|bake
Side / house salad|salad leaves,tomato,cucumber,olive oil,vinegar|assemble
Crispy / smashed potatoes|potato,frying oil,garlic,herbs|roast
Potatoes (other)|potato,butter|boil
Sourdough / bread and butter|bread,butter|bake
Mash / pomme puree|potato,butter,cream|boil
Chicken tenders / popcorn chicken|chicken,breadcrumbs,frying oil|deep-fry
Dauphinoise / gratin|potato,cream,garlic,~cheese|bake
Onion rings|onion,flour,frying oil|deep-fry
Garlic bread|bread,butter,garlic|bake
Hummus / dips|chickpeas,sesame,garlic,lemon,olive oil,~bread|assemble
Chicken wings|chicken,frying oil,chillies,butter|deep-fry
Dumplings / gyoza / wontons|flour,pork,cabbage,soy sauce|steam
Carrots / roasted veg|root veg,butter,herbs|roast
Corn ribs / elote|sweetcorn,butter,chillies,~cheese,~mayonnaise|grill
Roast potatoes|potato,frying oil,herbs|roast
Mozzarella sticks / fried cheese|soft cheese,breadcrumbs,eggs,frying oil|deep-fry
Greek / tomato salad|tomato,cucumber,soft cheese,olives,onion,olive oil|assemble
Olives|olives|assemble
Focaccia|bread,olive oil,herbs|bake
Padron peppers|peppers,olive oil|pan
Crab / lobster|crab,butter,lemon|assemble
Caesar salad|salad leaves,hard cheese,bread,eggs,cured fish,garlic|assemble
Korean / Japanese small dishes|soy sauce,sesame,~rice,~cabbage|varies
Salt and chilli (chicken, squid)|flour,frying oil,chillies,onion,garlic|deep-fry
Meat on the side (steak, venison, bone marrow)|beef|grill
Kimchi / pickles|cabbage,chillies,vinegar,garlic|ferment''',
'p': '''Tiramisu|mascarpone,coffee,sponge fingers,eggs,sugar,chocolate,spirits|chill
Sticky toffee pudding|dates,flour,butter,sugar,eggs,cream,~ice cream|bake
Ice cream (other)|ice cream|freeze
Baked / New York cheesecake|cream cheese,biscuits,butter,eggs,sugar|bake
Cheese board|cheese,biscuits,~other fruit|assemble
Victoria sponge / sponge cake|flour,butter,sugar,eggs,cream,berries|bake
Chocolate cake / fudge cake|chocolate,flour,butter,sugar,eggs|bake
Creme brulee / crema catalana|cream,eggs,sugar,vanilla|bake
Meringue|eggs,sugar,cream,berries|bake
Chocolate (other)|chocolate,sugar,~cream|varies
Cookies / cookie dough|flour,butter,sugar,chocolate,eggs,~ice cream|bake
Affogato|ice cream,coffee|assemble
Brownie|chocolate,butter,sugar,eggs,flour,~ice cream|bake
Fruit / berries|berries,~cream|assemble
Crumble / cobbler|apple,flour,butter,sugar,oats,~cream|bake
Traybakes / slices / Scottish bakes|flour,butter,sugar,~chocolate,~caramel|bake
Chocolate fondant / lava cake|chocolate,butter,eggs,sugar,flour,~ice cream|bake
Lemon tart|lemon,pastry,eggs,cream,sugar|bake
Pancakes / crepes|flour,eggs,milk,butter,~sugar,~berries|pan
Banoffee pie|banana,caramel,cream,biscuits,butter|chill
Bingsu / Asian desserts|milk,sugar,~other fruit|varies
Croissants / pastries / cinnamon buns|pastry,sugar|bake
Panna cotta|cream,sugar,gelatine,vanilla,~berries|chill
Chocolate mousse / pot|chocolate,eggs,cream,sugar|chill
Key lime pie / lemon posset|lemon,cream,sugar,~biscuits|chill
Cannoli / Italian pastries|pastry,soft cheese,sugar,~chocolate,~nuts|deep-fry'''}
# a precise answer code adds (+) or removes (-) what that version is known for
RAW = {'Butter chicken': '+chicken,+cream,+butter', 'Chicken tikka masala': '+chicken,+cream', 'Lamb curry (rogan josh, karahi)': '+lamb',
       'Ragu / bolognese': '+beef,+tomato', 'Carbonara': '+cured pork,+eggs,+hard cheese', 'Lasagne': '+beef,+tomato,+milk,+cheese', 'Seafood pasta': '+prawns,+mussels',
       'Ravioli / filled pasta': '+eggs,+soft cheese', 'Pesto pasta': '+nuts,+herbs,+hard cheese', 'Gnocchi': '+potato', 'Truffle pasta': '+truffle,+butter', 'Cacio e pepe': '+hard cheese',
       'Amatriciana / arrabbiata / tomato pasta': '+tomato,+chillies', 'Ramen': '+pork,+eggs', 'Pho / Vietnamese': '+beef,+herbs', 'Pad thai': '+prawns,+peanuts,+eggs',
       'Laksa': '+coconut milk,+prawns', 'Pepperoni / diavola pizza': '+cured pork', 'Sweet potato fries': '+sweet potato,-potato', 'Truffle fries': '+truffle',
       'Loaded / dirty fries': '+cheese', 'Sorbet': '+other fruit,+sugar,-ice cream', 'Cullen skink': '+smoked fish,+potato,+milk', 'French onion soup': '+cheese,+bread',
       'Lentil / pea / veg soup': '+pulses,+root veg', 'Tomato soup': '+tomato', 'Seafood soup / chowder / bisque': '+white fish,+cream,+potato', 'Ramen / pho / noodle soup': '+noodles',
       'Chicken liver pate / parfait': '+cream', 'Rack of lamb / lamb chops': '', 'Peking / crispy duck': '+soy sauce', 'Pavlova': '', 'Eton mess': '', 'Basque cheesecake': '+cream,-biscuits'}

# v141 (19 Dec 2026, Gordon: the ingredients page is "all very confusing and unclear"). Adding every ingredient together put
# butter, sugar and eggs at the top of every chart, which is true and useless. Each recipe is now read in two parts:
# what the dish is BUILT ON (the thing a guest would recognise: beef, potato, chocolate) and the KITCHEN BASICS behind it.
BASIC = set('butter,sugar,eggs,flour,garlic,frying oil,lemon,olive oil,onion,stock,herbs,spices,vinegar,cream,milk,soy sauce,chillies,ginger,'
            'mayonnaise,breadcrumbs,wine,spirits,mustard,vanilla,gelatine,fish sauce,sesame,oats,seaweed,tomato'.split(','))
# tomato is a basic (v148 audit): it is a sauce base in pizza, curry, ragu and burgers far more often than the point of a dish.
# Only 6% of guests name a tomato dish, yet it ranked third when counted as a lead. Where it is the point, MAIN_OVERRIDE says so.
# dishes whose character IS a basic (a lemon tart is built on lemon): named here, so they are not left with an odd lead
MAIN_OVERRIDE = {
    ('p', 'Victoria sponge / sponge cake'): ['flour'], ('p', 'Meringue'): ['eggs'], ('p', 'Pancakes / crepes'): ['flour'],
    ('p', 'Cookies / cookie dough'): ['flour', 'chocolate'], ('p', 'Lemon tart'): ['lemon', 'pastry'], ('p', 'Key lime pie / lemon posset'): ['lemon', 'cream'],
    ('p', 'Creme brulee / crema catalana'): ['cream'], ('p', 'Panna cotta'): ['cream'], ('p', 'Sticky toffee pudding'): ['dates'],
    ('p', 'Traybakes / slices / Scottish bakes'): ['flour'], ('p', 'Bingsu / Asian desserts'): ['milk'],
    ('m', 'Curry (other)'): ['spices', 'tomato'], ('m', 'Chinese dishes (other)'): ['soy sauce'], ('d', 'Korean / Japanese small dishes'): ['soy sauce'],
    ('d', 'Salt and chilli (chicken, squid)'): ['chillies'], ('s', 'Soup (other)'): ['stock'], ('d', 'Onion rings'): ['onion'], ('s', 'Pakora / bhaji'): ['onion', 'chickpeas'],
    ('d', 'Mash / pomme puree'): ['potato'], ('d', 'Garlic bread'): ['bread', 'garlic'], ('s', 'Tempura'): ['flour'], ('m', 'Tapas / small plates'): ['olive oil'],
}
# v148 audit (19 Dec 2026, Gordon: "audit and self test the conclusions, for example why is chicken not a popular ingredient").
# Three faults found and fixed here:
#   a. "built on" was every ingredient that is not a basic, so a burger counted as built on tomato and a tiramisu as built on
#      chocolate. Tomato came out third on the whole menu while only 6% of guests name a tomato dish. It is now the lead
#      ingredients only: the non-basic ingredients among the first three of a recipe (recipes are written lead first).
#   b. An ingredient the guest named was not counted when the dish's recipe did not carry it ("Korean fried chicken" filed
#      under small dishes). NAMED credits what the answer itself names.
#   c. A roast dinner was assumed to be beef. It is now "roast meat": the guest did not say which.
import re as _re
NAMED = [(_re.compile(p, _re.I), i) for p, i in [(r'\bchicken\b(?! liver)', 'chicken'), (r'\bpork\b|\bsausage', 'pork'), (r'chorizo|pancetta|\bbacon\b', 'cured pork'),
         (r'\blamb\b', 'lamb'), (r'\bbeef\b', 'beef'), (r'prawn|langoustine', 'prawns'), (r'steak frites|steak and chips', 'potato'), (r'\bduck\b', 'duck')]]
def named_in(label):
    """Ingredients an answer names outright. Options listed in brackets, as in "Salt and chilli (chicken, squid)", are not a choice, so they are left out."""
    t = _re.sub(r'\([^)]*\)', '', label or '')
    return {i for rx, i in NAMED if rx.search(t)}
MAIN_OVERRIDE.update({('s', 'Caprese / tomato salad'): ['tomato', 'soft cheese'], ('d', 'Greek / tomato salad'): ['tomato', 'cucumber', 'soft cheese'], ('s', 'Bruschetta / toast'): ['bread', 'tomato'],
                      ('m', 'Pizza (other)'): ['flour', 'soft cheese', 'tomato'], ('m', 'Curry (other)'): ['spices'], ('s', 'Burrata / stracciatella'): ['soft cheese'],
                      ('s', 'Ribs'): ['pork'], ('m', 'Pulled pork / BBQ ribs'): ['pork'], ('s', 'Nachos'): ['corn chips', 'cheese'], ('m', 'Kebab / souvlaki / gyros'): ['lamb', 'bread'],
                      ('s', 'Prawn cocktail'): ['prawns'], ('m', 'Sunday roast / roast dinner'): ['roast meat', 'potato']})
def main_of(k, code, core, order=(), added=()):
    """The ingredients a dish is built on. core: its ingredients (a set); order: the recipe as written, lead first;
    added: ingredients the guest's own answer named or a precise version brought in."""
    core, order = set(core), list(order)
    ov = MAIN_OVERRIDE.get((k, code))
    lead = set(ov) & core if ov else {i for i in order[:3] if i in core and i not in BASIC}
    m = lead | {a for a in added if a in core and a not in BASIC}
    return m or ({order[0]} if order and order[0] in core else set(sorted(core)[:1]))


def table():
    out = {}
    for k, txt in T.items():
        for line in txt.split('\n'):
            code, ing, how = line.split('|')
            items = [x.strip() for x in ing.split(',')]
            for x in items: assert x.lstrip('~') in V, (code, x)
            out[(k, code)] = dict(core=[x for x in items if x[0] != '~'], usual=[x[1:] for x in items if x[0] == '~'], method=how)
    return out

def main():
    TB = table()
    RR = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
    GEN = {r['row']: r for r in json.load(open('tools/data/generator-rows.json', encoding='utf-8'))['rows']}
    def parts(r, k):
        t = TB.get((k, r.get(k)))
        if not t: return None
        core = set(t['core']); added = set()
        for op in filter(None, RAW.get(r.get(k + 'r') or '', '').split(',')):
            (core.add if op[0] == '+' else core.discard)(op[1:])
            if op[0] == '+': added.add(op[1:])
        nm = named_in(r.get(k + 'r'))
        if 'roast meat' in core and nm & {'beef', 'chicken', 'lamb', 'pork'}: core.discard('roast meat')
        core |= nm; added |= nm
        return core, set(t['usual']) - core, t['method'], main_of(k, r.get(k), core, t['core'], added)
    early = lambda r: r['mo'] <= '2025-12'; late = lambda r: r['mo'] >= '2026-04'
    res = dict(courses={}, note=__doc__.split('\n\n')[1])
    LAB = dict(s='Starter', m='Main', d='Side', p='Dessert')
    guest = defaultdict(set); guest_al = defaultdict(set); n_guest = 0
    guest_main = defaultdict(set); guest_basic = defaultdict(set)
    for k in 'smdp':
        ans = [r for r in RR if r.get(k)]; cov = [(r, parts(r, k)) for r in ans]; cov = [(r, p) for r, p in cov if p]
        n = len(cov); ing = Counter(); usual = Counter(); al = Counter(); al_u = Counter(); rng = Counter(); meth = Counter(); diet = Counter(); e = Counter(); l = Counter(); ne = nl = 0
        stated = Counter(); grp = defaultdict(Counter); gn = Counter()
        mainc = Counter(); basicc = Counter()
        for r, (core, us, how, mn) in cov:
            for i in core: ing[i] += 1; guest[r['row']].add(i)
            for i in mn: mainc[i] += 1; guest_main[r['row']].add(i)
            for i in core - mn: basicc[i] += 1; guest_basic[r['row']].add(i)
            for i in us: usual[i] += 1
            a = {x for i in core for x in V[i][2]}; a2 = a | {x for i in us for x in V[i][2]}
            for x in a: al[x] += 1; guest_al[r['row']].add(x)
            for x in a2: al_u[x] += 1
            for x in {V[i][0] for i in core}: rng[x] += 1
            meth[how] += 1
            kinds = {V[i][1] for i in core}
            diet['no meat or fish in the dish itself'] += not (kinds & {'meat', 'fish'}); diet['plants only'] += kinds <= {'plant'}; diet['no gluten in the dish itself'] += 'gluten' not in a
            if early(r): ne += 1; [e.update([i]) for i in core]
            if late(r): nl += 1; [l.update([i]) for i in core]
            gn[r['g']] += 1; [grp[r['g']].update([i]) for i in core]
            for w in (GEN.get(r['row'], {}).get('i') or {}).get(k, []): stated[w] += 1
        def z(c1, n1, c2, n2):
            if not n1 or not n2: return 1
            p = (c1 + c2) / (n1 + n2); se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) or 1; zz = abs(c1 / n1 - c2 / n2) / se
            return math.erfc(zz / math.sqrt(2))
        movers = sorted(((i, round(100 * e[i] / ne, 1), round(100 * l[i] / nl, 1), round(z(e[i], ne, l[i], nl), 3)) for i in ing if e[i] + l[i] >= 30), key=lambda x: x[3])[:8]
        pc = lambda c: [(i, round(100 * v / n, 1)) for i, v in c.most_common()]
        res['courses'][k] = dict(label=LAB[k], answers=len(ans), covered=n, coverage=round(100 * n / len(ans), 1), ingredients=pc(ing)[:16], main=pc(mainc), basics=pc(basicc), usual=pc(usual)[:8], allergens=pc(al), allergens_with_usual=pc(al_u),
                                 ranges=pc(rng), methods=pc(meth), diet=pc(diet), early_n=ne, late_n=nl, movers=movers, stated=[(w, round(100 * v / len(ans), 1)) for w, v in stated.most_common(8)],
                                 by_group={g: [(i, round(100 * v / gn[g], 1)) for i, v in c.most_common(6)] for g, c in grp.items() if g in ('Industry', 'Creators', 'Enthusiasts')})
    rows = [r for r in RR if any(r.get(k) for k in 'smdp')]; ng = len(rows)
    gi = Counter(i for r in rows for i in guest.get(r['row'], ())); ga = Counter(a for r in rows for a in guest_al.get(r['row'], ()))
    # an answer on a dish too rare to have a recipe still counts for the ingredient it names outright (v148 audit)
    for r in RR:
        for k in 'smdp':
            if r.get(k) and not parts(r, k): guest_main[r['row']] |= named_in(r.get(k + 'r'))
    gm = Counter(i for r in rows for i in guest_main.get(r['row'], ())); gb = Counter(i for r in rows for i in guest_basic.get(r['row'], ()))
    res['whole_menu'] = dict(guests=ng, main=[(i, round(100 * v / ng, 1)) for i, v in gm.most_common()], basics=[(i, round(100 * v / ng, 1)) for i, v in gb.most_common()], ingredients=[(i, round(100 * v / ng, 1)) for i, v in gi.most_common(20)], allergens=[(a, round(100 * v / ng, 1)) for a, v in ga.most_common()])
    use = defaultdict(set)
    for (k, code), t in TB.items():
        for i in t['core']: use[i].add(code)
    res['shared'] = sorted(((i, len(c), gi[i]) for i, c in use.items()), key=lambda x: -x[1])[:14]
    json.dump({f'{k}|{c}': t for (k, c), t in TB.items()}, open('tools/data/dish-components.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # ---- v148: the self-test. For each ingredient: the share of guests whose own answer names it, beside the share the
    # recipes credit. A recipe figure far above the named figure rests on what we assumed; one below it is an undercount.
    WORDS = {'beef': r'beef|steak|burger|brisket|short rib|wellington|ribeye|sirloin|fillet|tartare|carpaccio', 'chicken': r'chicken(?! liver)|wings|karaage|schnitzel',
             'potato': r'(?<!sweet )potato|chips|(?<!potato )fries|mash|dauphinoise|gratin|frites', 'cheese': r'chees|burrata|mozzarella|halloumi|parmesan|feta',
             'chocolate': r'chocolat|brownie|fondant', 'pork': r'pork|bacon|pancetta|chorizo|sausage|(?<!corn )ribs|carbonara', 'prawns': r'prawn|langoustine|scampi',
             'lamb': r'lamb', 'tomato': r'tomato|caprese|bruschetta', 'pasta': r'pasta|lasagne|ravioli|gnocchi|carbonara|bolognese|ragu|mac and cheese|cacio'}
    ALIAS = {'pork': {'pork', 'cured pork'}, 'cheese': {'cheese', 'soft cheese', 'hard cheese'}}
    aud = []
    for ing, pat in WORDS.items():
        rx, al, named, cred = _re.compile(pat, _re.I), ALIAS.get(ing, {ing}), 0, 0
        for r in rows:
            n = c = False
            for k in 'smdp':
                if r.get(k) in (None, 'Other'): continue
                n |= bool(rx.search(_re.sub(r'\([^)]*\)', '', (r.get(k + 'r') or '') + ' ' + r.get(k))))
            c = bool(guest_main.get(r['row'], set()) & al)
            named += n; cred += c
        aud.append(dict(i=ing, named=round(100 * named / ng, 1), built=round(100 * cred / ng, 1)))
    PROT = {'beef', 'chicken', 'lamb', 'pork', 'cured pork', 'duck', 'game', 'white fish', 'raw fish', 'smoked fish', 'prawns', 'lobster', 'crab', 'mussels', 'scallops', 'squid', 'offal', 'liver'}
    mains = [r for r in RR if r.get('m')]; unstated = Counter()
    for r in mains:
        pr = parts(r, 'm')
        if pr and not (pr[0] & PROT): unstated[r['m']] += 1
    res['audit'] = dict(rows=sorted(aud, key=lambda x: -x['named']), mains=len(mains), unstated=round(100 * sum(unstated.values()) / len(mains), 1),
                        unstated_top=[d for d, _ in unstated.most_common(6)])
    json.dump(res, open('tools/data/components-rollup.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, c in res['courses'].items():
        print(f"\n{c['label']}: {c['covered']} of {c['answers']} answers covered ({c['coverage']}%)")
        for key in ('ingredients', 'usual', 'allergens', 'allergens_with_usual', 'ranges', 'methods', 'diet', 'stated'):
            print(f'  {key}: ' + ', '.join(f'{i} {v}' for i, v in c[key][:12]))
        print('  movers (early %, late %, p): ' + '; '.join(f'{i} {a}>{b} p={p}' for i, a, b, p in c['movers'][:6]), f"(early n {c['early_n']}, late n {c['late_n']})")
        print('  groups: ' + ' | '.join(g + ': ' + ', '.join(f'{i} {v}' for i, v in x[:4]) for g, x in c['by_group'].items()))
    print('\nWHOLE MENU, share of', ng, 'guests with the ingredient in at least one course:', ', '.join(f'{i} {v}' for i, v in res['whole_menu']['ingredients']))
    print('allergens across the four courses:', ', '.join(f'{i} {v}' for i, v in res['whole_menu']['allergens']))
    print('shared (ingredient, dishes it is in, guests):', '; '.join(f'{i} {n} dishes / {g} guests' for i, n, g in res['shared']))
    print('dishes in the table:', len(TB))

if __name__ == '__main__':
    main()
