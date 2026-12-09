#!/usr/bin/env python3
"""Add menus read on 8 Dec 2026 to tools/data/menu-audit.json.

Input: a folder of plain files, one per venue, named <dm-data venue id>.txt:
  #url <menu page read>
  <course>|<dish as printed>|<price or blank>      course: s starter, m main, d side, p dessert
Each dish is mapped to a tracked dish label with the keyword rules below (first match wins), and the label's food group
comes from pick-data.js. Lines nothing matches stay unmapped, as in the first audit. Re-running replaces those venues.
Usage: python3 tools/add_menus.py <folder>
"""
import json, os, re, sys, glob, datetime as dt

R = {
 's': [('Scallops', r'scallop'), ('Oysters', r'oyster'), ('Haggis bon bons', r'haggis.*(bon ?bon|ball|pakora|sausage roll)'),
       ('Prawn cocktail', r'prawn cocktail|marie rose'), ('Prawns and langoustines', r'prawn|langoustine|gamber|shrimp'),
       ('Mussels and clams', r'mussel|cozze|clam|vongole'), ('Crab', r'\bcrab'), ('Squid and octopus', r'squid|calamar|octopus|polpo'),
       ('Ceviche and crudo', r'ceviche|crudo|tiger milk|cured (bream|bass|scallop)|tartare of (fish|tuna|salmon)'),
       ('Steak tartare and carpaccio', r'tartare|carpaccio|bresaola'), ('Smoked salmon', r'smoked salmon|cured salmon|gravadlax|gravlax'),
       ('Pâté and parfait', r'p[aâ]t[eé]\b|parfait|terrine'), ('Soup', r'soup|broth|minestrone|ribollita|bisque|chowder|veloute|velouté|cullen skink'),
       ('Burrata and stracciatella', r'burrata|stracciatella'), ('Caprese and tomato salad', r'caprese|tomato salad'),
       ('Bruschetta', r'bruschetta'), ('Arancini', r'arancin'), ('Croquettes and croquetas', r'croquet'),
       ('Charcuterie board', r'charcuterie|antipast|salumi|prosciutto|coppa|piattone'),
       ('Hummus and dips', r'hummus|humous|houmous|taramasalata|baba ?ganoush|muhammara|cods? roe dip'),
       ('Dumplings and dim sum', r'dumpling|dim sum|gyoza|bao\b|siu mai|wonton'), ('Pakora, bhaji and samosa', r'pakora|bhaji|samosa'),
       ('Chaat and Indian street food', r'chaat|65\b|tikka'), ('Chicken wings', r'wing'), ('Ribs', r'^(?!.*corn).*\bribs?\b'),
       ('Fried chicken and tenders', r'fried chicken|tenders\b|popcorn chicken|karaage|goujon'), ('Sushi and sashimi', r'sushi|sashimi|maki|nigiri'),
       ('Tempura', r'tempura'), ('Pork belly', r'pork belly'), ('Mushrooms', r'mushroom|funghi'),
       ('Baked camembert and brie', r'camembert|brie\b'), ('Game', r'^(?!.*chicken).*(venison|pigeon|partridge|pheasant|grouse|rabbit|\bhare\b)'),
       ('Mozzarella sticks', r'mozzarella stick'), ('Nachos', r'nacho'), ('Focaccia', r'focaccia'),
       ('Sourdough and butter', r'^(sourdough|bread|brot|pane all)'), ('Pasta starters', r'pasta|ravioli|gnocchi')],
 'm': [('Pasta', r'pasta|spaghetti|penne|linguine|tagliatelle|lasagn|ravioli|tortel|cannelloni|gnocchi|rigatoni|tortiglioni|pappardelle|raviolini|tondoni|orecchiette|fettuccine|carbonara|paccheri|fusilli'), ('Duck', r'duck'), ('Fried chicken and tenders', r'fried chicken|tenders'), ('Pizza', r'\bpizza\b|margherita|calzone'), ('Fish and chips', r'fish (and|&) chips|fish supper|battered (haddock|cod)'), ('Lobster', r'lobster'), ('Scallops', r'scallop'), ('Beef Wellington', r'^(?!.*(squash|mushroom|vegan|vegetable|haggis)).*wellington'), ('Steak pie', r'steak pie|pie\b.*steak'), ('Sunday roast', r'sunday roast|roast beef|yorkshire'), ('Seafood platters and stews', r'seafood platter|fruits de mer|bouillabaisse|cioppino|fish stew|fish pie|seafood (stew|boil)'), ('Prawns and langoustines', r'prawn|langoustine|gamber'), ('Noodles and ramen', r'ramen|noodle|udon|pad thai|laksa|pho\b|chow mein'), ('Thai curry', r'thai.*curry|green curry|red curry|massaman|panang'), ('Curry', r'curry|masala|biryani|korma|jalfrezi|bhuna|dhal|dal\b|thali|mappas|dosa|vindaloo|\brogan|saag|karahi'), ('Sushi and sashimi', r'sushi|sashimi|maki|nigiri'), ('Donburi, teriyaki and Japanese', r'donburi|teriyaki|katsu'), ('Burger', r'burger'), ('Tacos', r'\btaco'), ('Burrito, fajitas and enchiladas', r'burrito|fajita|enchilada|quesadilla'), ('Kebab and souvlaki', r'kebab|souvlaki|shawarma|kofta'), ('Tagine, Middle Eastern and Greek', r'tagine|moussaka|falafel'), ('Chicken parmigiana and schnitzel', r'parmigiana|parmo|schnitzel|(pollo|chicken|vitello|veal|cotoletta)[^,]* milanese'), ('Pulled pork and BBQ ribs', r'pulled pork|bbq|ribs|brisket'), ('Short rib and braised beef', r'short rib|ox cheek|beef cheek|braised beef|feather blade|shin'), ('Venison', r'venison|deer'), ('Lamb', r'lamb|agnello'), ('Roast chicken', r'roast(ed)? chicken|chicken supreme|half chicken|whole chicken|poussin|pollo (friulano|arrosto)|chicken breast'), ('Pork belly', r'pork belly'), ('Steak', r'^(?!.*\b(pork|tuna|cauliflower|salmon)\b).*(steak|sirloin|ribeye|rib-eye|fillet of beef|beef fillet|flat iron|rump|onglet|t-bone|tomahawk|bistecca|picanha|chateaubriand|beef fillet|fillet steak)'), ('Cod, hake and white fish', r'\bcod\b|hake|haddock|halibut|sea ?bass|seabass|bream|monkfish|turbot|plaice|sole|coley|skate|merluzzo|pesce|fish'), ('Vegetarian or vegan main', r'vegan|vegetarian|vegetable|veggie|cauliflower|aubergine|celeriac|squash|tofu|paneer|artichoke|hispi|mushroom')],
 'd': [('Chips and fries', r'chips|fries|frites'), ('Mac and cheese', r'mac.*cheese'), ('Cauliflower cheese', r'cauliflower cheese'),
       ('Dauphinoise', r'dauphin|gratin'), ('Mash and pomme puree', r'mash|pomme pur|purée potato'), ('Roast potatoes', r'roast (potato|spud)|roast spuds'),
       ('Crispy potatoes', r'crispy potato|fried.*potato|potatoes.*aioli|patatas|bravas|hash'), ('Potatoes, any style', r'potato|tatties|spud'),
       ('Onion rings', r'onion ring'), ('Garlic bread', r'garlic bread|pane all.?aglio'), ('Focaccia', r'focaccia'),
       ('Naan, roti and paratha', r'naan|roti|paratha|chapati|appam|kallappam'), ('Sourdough and butter', r'sourdough|bread'),
       ('Caesar salad', r'caesar'), ('Tomatoes and Greek salad', r'tomato|greek salad'), ('House salad', r'salad|insalata|leaves|rucola|rocket'),
       ('Green vegetables', r'broccoli|tenderstem|greens|spinach|spinaci|beans|peas|cabbage|kale|asparagus|courgette|sprout|hispi|artichoke|cavolo'),
       ('Roasted carrots and veg', r'carrot|roasted veg|verdure|root|beetroot|parsnip|neeps'), ('Olives', r'\bolives\b|gordal|nocellara'),
       ('Padron and other peppers', r'padr[oó]n|\bpeppers\b|pimientos'), ('Kimchi and pickles', r'kimchi|pickle|pachadi'), ('Corn ribs and elote', r'\bcorn\b|elote|corn ribs|sweetcorn'),
       ('Hummus and dips', r'hummus|baba|dip'), ('Salt and chilli', r'salt (and|&|n) chilli'), ('Chicken wings', r'wing'),
       ('Steak sauces', r'peppercorn sauce|b[eé]arnaise|diane|chimichurri|steak sauce|bordelaise'), ('Meat on the side', r'bacon|chorizo|sausage|black pudding|yorkie')],
 'p': [('Tiramisu', r'tiramis'), ('Sticky toffee pudding', r'sticky toffee|toffee pudding'), ('Cheesecake', r'cheesecake'),
       ('Crème brûlée', r'br[uû]l[eé]e'), ('Panna cotta', r'panna ?cotta|pannacotta'), ('Affogato', r'affogato'),
       ('Chocolate fondant and lava cake', r'fondant|lava cake|\blava\b'), ('Chocolate fudge cake', r'fudge cake'), ('Brownie', r'brownie'),
       ('Chocolate mousse and pot', r'chocolate.*(mousse|pot\b|delice|tart)|(mousse|delice).*chocolate'),
       ('Cheese board', r'cheese|stilton|cheddar|brie|formaggi'), ('Pavlova and meringue', r'pavlova|meringue|eton mess'),
       ('Lemon tart', r'lemon tart|tarte au citron'), ('Key lime pie and lemon posset', r'posset|key lime|yuzu curd|lemon curd'),
       ('Crumble and cobbler', r'crumble|cobbler'), ('Banoffee pie', r'banoffee'), ('Cannoli and Italian pastries', r'cannol|sfogliat|bab[aà]\b|profiterole'),
       ('Pancakes and crepes', r'pancake|cr[eê]pe|waffle'), ('Cookies and cookie dough', r'cookie'), ('Trifle', r'trifle'),
       ('Croissants, pastries and cinnamon buns', r'croissant|cinnamon bun|pastr'), ('Bingsu and other Asian desserts', r'mochi|bingsu|payasam|kulfi|gulab'),
       ('Sponge and other cakes', r'cake|sponge|tart\b|pudding'), ('Ice cream, gelato and sorbet', r'ice cream|gelato|sorbet|parfait|semifreddo|kulfi'),
       ('Fruit and berries', r'berr|fruit|fig|pear|mango|rhubarb|apple|strawberr|passion'), ('Chocolate, any style', r'chocolate')],
}
for k in R:
    R[k] = [(l, re.compile(x, re.I)) for l, x in R[k]]


def js(fn):
    t = open(fn, encoding='utf-8').read(); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]


def main(*folders):
    P = js('pick-data.js'); G = {(c['k'], i['l']): i['g'] for c in P['courses'] for i in c['items']}
    D = js('dm-data.js'); VI = {v['i']: v for v in D['venues']}
    A = json.load(open('tools/data/menu-audit.json', encoding='utf-8'))
    new, report = [], []
    for fn in sorted(f for folder in folders for f in glob.glob(os.path.join(folder, '*.txt'))):
        vid = os.path.basename(fn)[:-4]; url = ''; dishes = []
        if vid not in VI:
            print('unknown venue id', vid); continue
        v = VI[vid]
        for line in open(fn, encoding='utf-8'):
            line = line.strip()
            if line.startswith('#url'):
                url = line[4:].strip().split(' ')[0]; continue
            if not line:
                continue
            c, n, pr = (line.split('|') + ['', ''])[:3]
            c, n = c.strip().lower(), n.strip()
            if c not in R or not n:
                continue
            lab = next((l for l, x in R[c] if x.search(n) and (c, l) in G), None)
            d = dict(course=c, name=n, dish=lab, group=G.get((c, lab)) if lab else None)
            m = re.search(r'\d+(?:\.\d+)?', pr.replace(',', ''))
            if m and 0.5 < float(m.group()) < 300:
                d['price'] = float(m.group())
            dishes.append(d); report.append(f'{vid[:18]:18} {c} {n[:48]:48} -> {lab}')
        if len(dishes) < 6:
            continue
        new.append(dict(id=vid, name=v['n'], city=v['c'], url=url, date=dt.date.today().isoformat(), dishes=dishes))
    ids = {x['id'] for x in new}
    A['venues'] = [x for x in A['venues'] if x['id'] not in ids] + new
    A['collected'] = dt.date.today().isoformat()
    json.dump(A, open('tools/data/menu-audit.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open('/tmp/menu-map.txt', 'w').write('\n'.join(report))
    print(f'{len(new)} menus added, {len(A["venues"])} in the audit; mapping report /tmp/menu-map.txt')


if __name__ == '__main__':
    main(*sys.argv[1:])
