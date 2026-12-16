#!/usr/bin/env python3
"""Coded rows for the insights generator (/generator), one per interview (16 Dec 2026).

  python3 tools/make_generator_rows.py menu.json venue.json pulse.json

  python3 tools/make_generator_rows.py --add new.json     (weekly refresh: only the new rows, after add_interviews.py)

new.json   = {"first_row": 1313, "values": values of 'MENU RESPONSES'!H1313:AP1320}; chefs and operators are left as they are
menu.json  = values of 'MENU RESPONSES'!H1:AP (Google Sheets export), row 1 = headings
venue.json = values of 'VENUE RESPONSES'!D1:P
pulse.json = multiple-choice answers of the 2026 Look Ahead survey, one object per operator
Only interviews already in tools/data/respondent-rows.json are used, so the base is the same as the trend data.

Writes tools/data/generator-rows.json: sheet row, drink codes, guilty pleasure, trend and kind-of-venue codes, and the
ingredient and praise words found in the answers. No names, handles or answer text are stored. Venue names are taken
out of an answer before it is scanned (Crabshakk is not crab) and only whole words count (a milkshake is not hake).
"""
import datetime, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ING = {
 'Beef and steak': r"beef|(?<!tuna )(?<!cauliflower )steaks?|rib-?eye|sirloin|bavette|wagyu|brisket|short ribs?|chateaubriand|tomahawk|c[oô]te de b(?:oe|œ)uf|picanha|onglet",
 'Lamb': r'lamb', 'Pork': r'pork|porchetta', 'Chicken': r'chicken', 'Duck': r'duck', 'Venison': r'venison',
 'Game birds': r'pheasant|grouse|pigeon|partridge|quail', 'Haggis': r'haggis', 'Black pudding': r'black pudding',
 'Bacon': r'bacon|pancetta|guanciale', 'Chorizo and nduja': r"chorizo|['’]?nduja", 'Sausage': r'sausages?|pigs in blankets',
 'Cured ham': r'prosciutto|parma ham|jam[oó]n|serrano|iberico ham', 'Salmon': r'salmon', 'Cod': r'cod', 'Haddock': r'haddock', 'Hake': r'hake',
 'Monkfish': r'monkfish', 'Tuna': r'tuna', 'Mackerel': r'mackerel', 'Sea bass': r'sea ?bass', 'Halibut and turbot': r'halibut|turbot',
 'Scallops': r'scallops?', 'Prawns and langoustines': r'prawns?|shrimps?|langoustines?|gambas', 'Lobster': r'lobsters?', 'Crab': r'crabs?',
 'Mussels': r'mussels?', 'Oysters': r'oysters?', 'Clams': r'clams?|vongole', 'Squid and octopus': r'squid|calamari|octopus',
 'Anchovies': r'anchov(?:y|ies)', 'Caviar': r'caviar', 'Tofu': r'tofu', 'Eggs': r'(?<!easter )(?<!creme )eggs?|yolks?',
 'Cheese': r"cheeses?|cheesy|cheddar|brie|camembert|stilton|gorgonzola|comt[eé]|gruy[eè]re|parmesan|parmigiano|mozzarella|burrata|stracciatella|halloumi|feta|ricotta|ch[eè]vre",
 'Parmesan': r'parmesan|parmigiano', 'Mozzarella': r'mozzarella', 'Burrata': r'burrata|stracciatella', 'Halloumi': r'halloumi', 'Feta': r'feta',
 "Goat's cheese": r"goat['’]?s?['’]? cheese|ch[eè]vre", 'Ricotta': r'ricotta', 'Butter': r'(?<!peanut )(?<!nut )butter(?! beans?)|buttery|buttered',
 'Cream': r'(?<!ice )(?<!ice-)(?<!irish )(?<!cookies and )(?<!cookies & )cream(?! soda)(?! tea)|cr[eè]me fra[iî]che',
 'Truffle': r'(?<!chocolate )truffled?', 'Mushrooms': r'mushrooms?|porcini|chanterelles?|girolles?|shiitake', 'Garlic': r'garlic|garlicky',
 'Onion': r'onions?|shallots?', 'Tomato': r'tomato(?:es)?', 'Potato': r'(?<!sweet )potato(?:es)?|(?<!choc )(?<!chocolate )(?<!sweet potato )chips|(?<!sweet potato )(?<!halloumi )fries|tatties|mash|mashed|dauphinoise?|roasties|hash browns?',
 'Sweet potato': r'sweet potato(?:es)?', 'Aubergine': r'aubergines?|eggplant', 'Cauliflower': r'cauliflower', 'Broccoli': r'broccoli|tenderstem',
 'Spinach and greens': r'spinach|kale|greens|cavolo nero', 'Beetroot': r'beetroot', 'Carrot': r'carrots?', 'Leek': r'leeks?', 'Asparagus': r'asparagus',
 'Peas': r'peas', 'Corn': r'corn|elotes?|sweetcorn', 'Avocado': r'avocados?|avo|guacamole', 'Chilli': r'chill?i(?:es|s)?|jalape[nñ]os?|scotch bonnet|gochujang|sriracha',
 'Peppers': r'padr[oó]n peppers?|padr[oó]n|(?:red|green|bell|roasted|stuffed|shishito) peppers?|peppers', 'Lemon': r'lemons?', 'Lime': r'limes?', 'Apple': r'apples?',
 'Rhubarb': r'rhubarb', 'Strawberry': r'strawberr(?:y|ies)', 'Raspberry': r'raspberr(?:y|ies)', 'Cherry': r'cherr(?:y|ies)(?! tomato)', 'Banana': r'bananas?|banoffee',
 'Mango': r'mango(?:es)?', 'Passion fruit': r'passion ?fruit', 'Coconut': r'coconut', 'Pistachio': r'pistachios?', 'Hazelnut': r'hazelnuts?|nutella|praline',
 'Almond': r'almonds?|frangipane', 'Peanut': r'peanuts?|satay', 'Sesame': r'sesame|tahini', 'Olives': r'olives?(?! oil)', 'Olive oil': r'olive oil',
 'Coriander': r'coriander|cilantro', 'Basil': r'basil|pesto', 'Mint': r'(?<!after )mint|minty', 'Rosemary': r'rosemary', 'Thyme': r'thyme', 'Dill': r'dill',
 'Parsley': r'parsley|chimichurri|gremolata', 'Cumin': r'cumin', 'Turmeric': r'turmeric', 'Cardamom': r'cardamom', 'Cinnamon': r'cinnamon', 'Saffron': r'saffron',
 'Ginger': r'ginger(?! beer)(?! ale)', 'Paprika': r'paprika', 'Sumac and zaatar': r"sumac|za['’]?atar", 'Miso': r'miso', 'Kimchi': r'kimchi', 'Soy': r'soy|teriyaki',
 'Wasabi': r'wasabi', 'Harissa': r'harissa', 'Honey': r'honey', 'Maple': r'maple', 'Caramel and toffee': r'caramel|caramelised biscuit|toffee|butterscotch|dulce de leche',
 'Chocolate': r'choc|chocolate|chocolates|cocoa|cacao|brownies?', 'Vanilla': r'vanilla', 'Coffee': r'coffee|espresso|lattes?|cappuccino|flat white', 'Matcha': r'matcha', 'Ube': r'ube',
 'Biscoff': r'biscoff', 'Pasta': r'pasta|spaghetti|spag bol|linguine|rigatoni|tagliatelle|pappardelle|ravioli|lasagn[ea]|orzo|carbonara|gnocchi',
 'Rice': r'rice|risotto|biryani|paella', 'Noodles': r'noodles?|ramen|udon|pho|laksa', 'Bread': r'bread|sourdough|focaccia|brioche|toast|naan|flatbreads?|pitta',
 'Pastry': r'pastry|pastries|croissants?|tarts?|pies?', 'Gin': r'gin', 'Whisky': r'whisk(?:e)?ys?|single malt|bourbon', 'Rum': r'rum', 'Tequila and mezcal': r'tequila|mezcal|margaritas?|margs?',
 'Wine': r'(?<!natural )wine(?! bar)(?! list)|natural wine', 'Beer': r'beers?(?! garden)|lager|ipa|guinness|stout|pints?', 'Kombucha': r'kombucha', 'Elderflower': r'elderflower',
}
EL = {
 'Atmosphere and vibe': r"atmosphere|vibes?|ambien(?:ce|t)|ambiance|co[sz]y|buzzing|lively|intimate|charming",
 'Service and staff': r'service|staff|friendly|welcoming|hospitality|attentive',
 'Value for money': r'(?:good|great|amazing|excellent|best|incredible|unreal|fantastic) value|value for money|cheap|affordable|reasonabl[ye]|bargain|inexpensive|well[- ]priced|(?:good|great|reasonable|decent|low) prices?|budget[- ]friendly',
 'Portion size': r'portions?|generous|filling',
 'Fresh, local and seasonal produce': r'fresh|freshest|freshly|seasonal|produce|local (?:ingredients|suppliers|produce)|locally sourced',
 'Small plates and sharing': r'small plates?|sharing plates?|to share|tapas',
 'Tasting menu and fine dining': r'tasting menus?|fine dining|michelin|set menu',
 'Drinks and cocktails': r'cocktails?|wine list|natural wines?|drinks list|negronis?|martinis?',
 'Music and entertainment': r'music|dj|djs|vinyl|karaoke|live band',
 'Views and outdoor space': r'views?|terrace|outdoor|beer garden|rooftop|seaside|by the sea',
 'Unassuming places': r'unassuming|tucked away|hole in the wall|no frills|no-frills|unfussy|underrated|under the radar|low[- ]key',
 'Independent and family run': r'independent|family[- ]run|family[- ]owned|indie',
 'Authentic and traditional': r'authentic|traditional|homemade|home-made|home made|nonna',
 'Consistency': r'consistent|consistently|never disappoints?|never disappointed|always good|always great|never misses|reliable',
 'Chef and cooking skill': r'chefs?|technique|cooking',
 'Decor and design': r'decor|décor|interiors?|beautiful (?:space|room|place|setting)',
}
# how people say they want it, and why it matters to them (words found in the answer; 16 Dec 2026)
STYLE = {
 'Grilled or charred': r'grilled|charred|chargrilled|char-grilled|bbq|barbecued?|flame[- ]grilled|charcoal|wood[- ]fired', 'Seared': r'seared|pan[- ]fried',
 'Roasted': r'roast|roasted|roasties', 'Crispy or fried': r'crispy|crisp|crunchy|deep[- ]fried|fried|battered', 'Smoked': r'smoked|smoky|smokey',
 'Slow-cooked': r'slow[- ]cooked|braised|pulled|stewed|confit|falls? off the bone|fall[- ]apart|melt[- ]in[- ](?:the|your)[- ]mouth', 'Baked': r'baked', 'Raw or cured': r'raw|cured|tartare|crudo|carpaccio|sashimi|ceviche',
 'Spicy': r'spicy|spiced|hot sauce|fiery|heat|kick', 'Creamy': r'creamy|silky|velvety|rich', 'Loaded': r'loaded|topped|smothered|dirty|cheesy', 'Homemade': r'home[- ]?made|hand[- ]?made|from scratch',
 'Fresh': r'fresh|fresh(?:ly|est)', 'Local or Scottish': r'scottish|locally|local (?:produce|ingredients|seafood|fish|farm|beef|suppliers|oysters)|fresh local|orkney|shetland|hand[- ]dived|highland|skye|aberdeen angus|west coast|east coast', 'Rare or medium rare': r'medium[- ]rare|(?:served|cooked|nice) rare|rare (?:steak|fillet|sirloin|rib-?eye|venison|beef)|blue steak',
 'Gooey or melted': r'gooey|melting|melted|molten|oozing|oozy|soft cent(?:re|er)', 'Light or zesty': r'light|zesty|zingy|tangy|refreshing|citrus|citrusy', 'Sweet': r'sweet(?! potato| chilli| tooth|corn| spot)|sticky|syrupy|indulgent|decadent',
 'Big or to share': r'massive|huge(?! fan)|giant|big (?:bowl|plate|slab|portion|slice|glass|platter)|sharing|to share', 'With a sauce': r'sauce|gravy|jus|dip|dressing|mayo|aioli|chimichurri|peppercorn', 'Frozen or ice cold': r'frozen|ice[- ]cold|freezing|icy|iced|chilled',
 'Dry': r'dry|extra dry|bone dry', 'Dirty': r'dirty', 'Classic': r'classic|traditional|proper|old[- ]school|old[- ]fashioned way',
}
WHY = {
 'Family and childhood': r"mum|mums|mum's|mam|mother's|gran|gran's|granny|granny's|nana|nana's|nan's|dad|dad's|grandma|grandma's|childhood|growing up|grew up|nostalgi[ac]|as a kid|when i was (?:wee|young|little|a)",
 'A place they travelled to': r"holiday|honeymoon|travell?ing|travell?ed|trip|abroad|visited|(?:in|from) (?:italy|japan|spain|france|thailand|vietnam|greece|portugal|mexico|new york|paris|rome|naples|tokyo|bangkok|lisbon|barcelona|sicily|bologna|india|singapore|korea|seoul|san sebastian|copenhagen|amsterdam)",
 'Comfort': r'comfort|comforting|cosy|cozy|warming|hug|hearty|homely', 'Simple and classic': r"simple|simplicity|classic|can['’]?t beat|traditional|no[- ]nonsense|old[- ]school|proper",
 'A standout memory': r"still (?:think|dream|thinking|dreaming)|best (?:i['’]?ve|ever|i have|thing)|ever (?:had|eaten|tasted)|unreal|incredible|life[- ]changing|unforgettable|never forget|blew my mind|insane|out of this world|to die for|phenomenal",
 'They make it themselves': r"i make|i['’]?d make|my own|my homemade|when i make|i cook|i love making", 'Always order it': r"always (?:order|go for|get|choose|pick|have)|every time|my go[- ]to|if it['’]?s on the menu|whenever|never get sick of|can['’]?t resist|sucker for",
}
rx = lambda d: {k: re.compile(r'(?<![\w])(?:' + v + r')(?![\w])', re.I) for k, v in d.items()}
ING_RE, EL_RE, ST_RE, WHY_RE = rx(ING), rx(EL), rx(STYLE), rx(WHY)
tag = lambda R, t: [k for k, r in R.items() if t and r.search(t)]
BRANDS = re.compile(r'\S*crab ?sha+c?k+\S*|\S*crab shak\S*|\bthe real food cafe\b|\bhoney (?:and|&) (?:salt|smoke)\b|@\S+', re.I)


OUT = 'tools/data/generator-rows.json'


def main(menu, venue=None, pulse=None):
    menu, venue, pulse = (os.path.abspath(f) if f else None for f in (menu, venue, pulse))
    os.chdir(ROOT)
    M = json.load(open(menu, encoding='utf-8'))
    old = None
    if venue is None:
        old, first = json.load(open(OUT, encoding='utf-8')), M['first_row']
        M = {first + i: v for i, v in enumerate(M['values'])}
    else:
        M = {i + 1: v for i, v in enumerate(M)}
        V, PU = (json.load(open(f, encoding='utf-8')) for f in (venue, pulse))
    R = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
    s = open('dm-data.js', encoding='utf-8').read()
    D = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
    vn = {v['i']: v['n'] for v in D['venues']}
    names = {}
    for fn in ('venue-ledger', 'gem-ledger'):
        for r in json.load(open(f'tools/data/{fn}.json', encoding='utf-8'))['records']:
            for x in (vn.get(r['venue']), r.get('new_place')):
                if x:
                    names.setdefault(r['row'], set()).add(x)
    foodword = re.compile('|'.join(x.pattern for x in ING_RE.values()), re.I)

    def clean(t, row, cell=''):
        t = BRANDS.sub(' ', t or '')
        for n in sorted(names.get(row, set()) | ({cell} if cell else set()), key=len, reverse=True):
            n = n.strip()
            # a "venue" that is only a food word (Miso) is dropped only where the answer gives more than that word
            if len(n) > 2 and n.lower() != t.strip().lower():
                t = re.sub(r'(?<!\w)' + re.escape(n).replace("'", "['’]?").replace('’', "['’]?") + r"(?:['’]?s)?(?!\w)", ' ', t, flags=re.I)
        return t

    out = []
    for r in R:
        n = r['row']
        if old and n not in M:
            continue
        v = (M[n] + [''] * 40)[:40]
        v = [str(x).strip() for x in v]
        I, ST, WY = {}, {}, {}
        for k, c in (('s', 0), ('m', 3), ('d', 6), ('p', 9), ('k', 12), ('a', 15)):
            t = clean(v[c], n, v[c + 1])
            I[k], ST[k], WY[k] = tag(ING_RE, t), tag(ST_RE, t), tag(WHY_RE, t)
        I['h'], I['u'] = tag(ING_RE, clean(v[22], n)), tag(ING_RE, clean(v[24], n))
        rec = clean(v[31], n, v[33]) + ' \n ' + clean(v[32], n, v[33])
        o = dict(row=n, dk=[x for x in (v[14], v[17]) if x], u=v[25], x=v[28], w=v[30], t=v[34],
                 rec=bool(v[31] or v[32]), el=tag(EL_RE, rec), i={k: x for k, x in I.items() if x}, st={k: x for k, x in ST.items() if x}, wy={k: x for k, x in WY.items() if x})
        out.append({k: x for k, x in o.items() if x not in ('', [], {}, False)})
    if old:
        rows = sorted({**{r['row']: r for r in old['rows']}, **{r['row']: r for r in out}}.values(), key=lambda r: r['row'])
        miss = sorted({r['row'] for r in R} - {r['row'] for r in rows})
        if miss:
            sys.exit(f'sheet rows still missing from {OUT}: {miss}')
        old['rows'] = rows
        json.dump(old, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(len(out), 'interviews coded,', len(rows), 'in all')
        return
    ch = []
    for v in V[1:]:
        v = [str(x) for x in v] + [''] * 14
        if any(x.strip() for x in v):
            ch.append(sorted(set(tag(ING_RE, ' \n '.join(v[0:5] + [v[7], v[11]])))))
    keep = ('segment', 'vs_last_year', 'supplier_prices', 'conf_3m', 'conf_12m', 'pressures', 'actions', 'support', 'signals')
    # no operator can be picked out: the type of business is kept only where 10 or more share it, and rows are sorted
    import collections
    seg = collections.Counter(p.get('segment') for p in PU)
    pl = sorted(({k: (p.get(k, '') if k != 'segment' or seg[p.get(k)] >= 10 else 'Other') for k in keep} for p in PU), key=lambda x: json.dumps(x))
    json.dump(dict(source="Dream Menu (Responses) sheet: MENU RESPONSES, VENUE RESPONSES and 2026 Look Ahead, read " + datetime.date.today().strftime('%d %b %Y'),
                   note='Codes and matched words only; no names, handles or answer text. Built by tools/make_generator_rows.py.',
                   rows=out, chefs=ch, pulse=pl), open('tools/data/generator-rows.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'interviews,', len(ch), 'venue interviews,', len(pl), 'operators')


if __name__ == '__main__':
    main(sys.argv[2]) if sys.argv[1] == '--add' else main(*sys.argv[1:4])
