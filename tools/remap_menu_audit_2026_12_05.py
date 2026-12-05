#!/usr/bin/env python3
"""One-off, 5 Dec 2026: bring tools/data/menu-audit.json in line with the dish labels of 26 Nov 2026.

The menus were read on 13 Nov 2026 against the labels of that day. After the category audit, guests' answers were
folded into whole dishes (every pasta is Pasta, every soup is Soup, noodles and ramen, curry, lamb...), and labels
were added (Burger, Olives, Focaccia, Panna cotta...), but the menu audit kept two dead labels ("Other pasta",
"Other chocolate desserts") and left every printed dish whose label did not exist yet unmapped. The menu gap table
therefore said 0% of menus list pasta, soup, ramen or burgers.

This renames the dead labels and maps each still-unlabelled printed dish to the current label for its course, by
name only (rules below, first match wins). Dishes the collectors left unmapped on purpose (menu-audit-notes.md) stay
unmapped. Safe to rerun: it never changes a dish that already has a label.
"""
import json, re

FN = 'tools/data/menu-audit.json'
RENAME = {('m', 'Other pasta'): 'Pasta', ('p', 'Other chocolate desserts'): 'Chocolate, any style'}
# Left unmapped on purpose by the collectors (see tools/data/menu-audit-notes.md).
KEEP_NULL = {'tirami-choux', 'banoffee pavlova', "nonna's rings", 'spiced fries', 'ribeye tataki', 'iskander steak', 'le petit',
             'venison sausage', 'scottish highland deer tartare', 'curry leaf potatoes', 'five spice fries',
             'garlic, chilli and lime fries', 'freedom bakery sourdough, brie de meaux, aleppo honey', 'baby new potatoes',
             'scottish baby potatoes', 'salt & shake potatoes', 'chocolate ice cream mochi', 'vanilla ice cream mochi',
             'strawberry ice cream mochi', 'coconut ice cream mochi'}
R = lambda p: re.compile(p, re.I)
RULES = {
    's': [
        (r'croquet', 'Croquettes and croquetas'),
        (r'bites|fritta\b|doughnut', None),
        (r'soup|skink|bisque|chowder|minestrone|velout|gratin[eé]e|tom yum|tom kha|zuppa|shorba', 'Soup'),
        (r'tortell|agnolotti|ravioli|^crispy gnocchi|lasagn|pasta \(starter', 'Pasta starters'),
        (r'chaat|chat bombs|pani puri|golgappa|\bbhel\b|vada pa[uv]|pa[uv] bhaji|aloo tikki|dahi puri|papdi|kachori', 'Chaat and Indian street food'),
        (r'pakora|pakoda|pakvada|bhaji|samosa', 'Pakora, bhaji and samosa'),
        (r'cauli', None),
        (r'wings', 'Chicken wings'),
        (r'\bmaki\b|nigiri|sashimi|hand roll|california roll|avo roll|avocado roll|soft shell crab roll|prawn tempura roll', 'Sushi and sashimi'),
        (r'tempura', 'Tempura'),
        (r'burrata|stracciatella', 'Burrata and stracciatella'),
        (r'mozzarella stick|mozzy|mozzarella fritta|mozzarella cubes', 'Mozzarella sticks'),
        (r'charcuterie|salami|antipast|coppa|capocollo|speck|mortadella|prosciutto|parma ham|rosette de lyon', 'Charcuterie board'),
        (r'partridge|pigeon|grouse|pheasant', 'Game'),
        (r'corn ribs', None),
        (r'\bribs\b', 'Ribs'),
        (r'caprese|tomato salad|tomatoes|panzanella', 'Caprese and tomato salad'),
        (r'fried chicken|tenders|karaage|popcorn chicken', 'Fried chicken and tenders'),
        (r'focaccia', 'Focaccia'),
        (r'mushroom|funghi|girolle', 'Mushrooms'),
        (r'nacho', 'Nachos'),
        (r'camembert|\bbrie\b', 'Baked camembert and brie'),
        (r'smoked salmon', 'Smoked salmon'),
        (r'pork belly', 'Pork belly'),
        (r'prawn cocktail', 'Prawn cocktail'),
        (r'p[aâ]t[eé]\b|parfait|terrine', 'Pâté and parfait'),
        (r'calamari|squid|octopus|\btako\b|\bika\b', 'Squid and octopus'),
        (r'hummus|houmous|baba ganoush|labneh', 'Hummus and dips'),
        (r'arancini|suppl[ií]', 'Arancini'),
    ],
    'm': [
        (r'ramen|udon|pad thai|laksa|\bpho\b|yakisoba|japchae|khao soi|pad mee|noodle', 'Noodles and ramen'),
        (r'green curry|jungle curry|red curry|phanaeng|panang|massaman|gaeng', 'Thai curry'),
        (r'katsu|japanese curry|teriyaki|donburi|unaju', 'Donburi, teriyaki and Japanese'),
        (r'biryani|dosa|risotto', None),
        (r'lamb.*(chop|raan|rump|leg|roast|assiette)|(chop|raan|rump|leg|assiette).*lamb|comlongon lamb|agnello|agneau|^raan$', 'Lamb'),
        (r'curry|korma|masala|rogan|jalfrezi|nawabi|mussalam|mappas|kulambu|delhi style lamb|inji lamb|pudina lamb|vindaloo|madras|bhoona|makhani|butter chicken|paneer|chettinad', 'Curry'),
        (r'gnocchi|fettuc|penne|spaghetti|linguine|tagliatelle|pappardelle|rigatoni|lasagn', 'Pasta'),
        (r'burger', 'Burger'),
        (r'wellington', 'Beef Wellington'),
        (r'steak pie', 'Steak pie'),
        (r'sunday roast|roast dinner', 'Sunday roast'),
        (r'(pollo|chicken).*(milanese|parmigiana|parmigiano|schnitzel)|(milanese|parmigiana|schnitzel).*(pollo|chicken)|^chicken schnitzel', 'Chicken parmigiana and schnitzel'),
        (r'fried chicken|nashville|buttermilk|karaage|chicken (and|&) waffle|chicken in a basket', 'Fried chicken and tenders'),
        (r'half chicken|roast(ed)? .*chicken|chicken breast|poulet roti|chicken supreme', 'Roast chicken'),
        (r'\bduck\b|canard|ped yang', 'Duck'),
        (r'fish (&|and) chips|fish supper', 'Fish and chips'),
        (r'plateau de fruit|seafood platter|zuppa di pesce|^frutti di mare$|cioppino|bouillabaisse', 'Seafood platters and stews'),
        (r'lobster|homard', 'Lobster'),
        (r'taco', 'Tacos'),
        (r'kebab|kabab|souvlaki|gyros|shawarma|chebabs|mixed bab', 'Kebab and souvlaki'),
        (r'burrito|fajita|enchilada|quesadilla', 'Burrito, fajitas and enchiladas'),
        (r'pork belly|sam-gyeop-sal', 'Pork belly'),
        (r'scallop|cappesante|capesante', 'Scallops'),
        (r'prawn|langoustine|gamberoni', 'Prawns and langoustines'),
        (r'venison', 'Venison'),
        (r'short rib|beef shin|braised beef|ox cheek|beef cheek', 'Short rib and braised beef'),
        (r'\bribs\b|pulled pork', 'Pulled pork and BBQ ribs'),
        (r'\bcod\b|hake|haddock|halibut|monkfish|skate|sea ?bass|stone bass|bream|turbot|fish of the day|poisson du jour', 'Cod, hake and white fish'),
        (r'tartare|sandwich|pork|salmon|tuna', None),
        (r'sirloin|\brump\b|rib-?eye|fillet steak|flat iron|picanha|bavette|t-bone|steak|butcher', 'Steak'),
    ],
    'd': [
        (r'halloumi|sweet potato fries|salt and chilli chips', None),
        (r'mac (&|and|\'?n\'?) ?cheese', 'Mac and cheese'),
        (r'salt (and|&) chilli', 'Salt and chilli'),
        (r'fries|\bchips\b', 'Chips and fries'),
        (r'crispy potatoes|hash brown|tater tots', 'Crispy potatoes'),
        (r'roast potatoes', 'Roast potatoes'),
        (r'\bmash', 'Mash and pomme puree'),
        (r'dauphinoise|gratin', 'Dauphinoise'),
        (r'cauliflower cheese', 'Cauliflower cheese'),
        (r'onion ring|onion loaf|blooming onion', 'Onion rings'),
        (r'garlic bread|pane all.aglio', 'Garlic bread'),
        (r'caesar|ceaser', 'Caesar salad'),
        (r'tomato|greek|horiatiki', 'Tomatoes and Greek salad'),
        (r'corn ribs|elote|bhutta|creamed corn|corn br', 'Corn ribs and elote'),
        (r'olive', 'Olives'),
        (r'padron|peppers', 'Padron and other peppers'),
        (r'focaccia', 'Focaccia'),
        (r'kimchi|pickle|achaar|giardiniera', 'Kimchi and pickles'),
        (r'\bna+n\b|roti|paratha|chapati|kulcha|lachha|\bpuri\b', 'Naan, roti and paratha'),
        (r'pigs in blankets|\bribs\b|beef shin|parma ham|salami', 'Meat on the side'),
        (r'dumpling|gyoza|dim sum', 'Dumplings and dim sum'),
        (r'hummus|\bdips\b', 'Hummus and dips'),
        (r'popcorn chicken|tenders', 'Fried chicken and tenders'),
        (r'mozz', 'Mozzarella sticks'),
        (r'\bpeas\b|broccoli|greens|tenderstem|spinach|kale|asparagus|green beans|brussels|baby gem|hispi|cabbage', 'Green vegetables'),
        (r'carrot|roasted veg|seasonal vegetables|squash|beetroot', 'Roasted carrots and veg'),
        (r'salad|slaw', 'House salad'),
    ],
    'p': [
        (r'banoffee', 'Banoffee pie'),
        (r'lemon tart', 'Lemon tart'),
        (r'panna ?cotta|panacotta', 'Panna cotta'),
        (r'cr[eê]pe|pancake|waffle', 'Pancakes and crepes'),
        (r'trifle', 'Trifle'),
        (r'posset|key lime', 'Key lime pie and lemon posset'),
        (r'cannol|rum baba', 'Cannoli and Italian pastries'),
        (r'crumble|cobbler', 'Crumble and cobbler'),
        (r'pavlova|meringue|eton mess', 'Pavlova and meringue'),
        (r'churros|profiterole|madeleine|financier', 'Croissants, pastries and cinnamon buns'),
        (r'chocolate mousse|pot au chocolat|chocolate pot', 'Chocolate mousse and pot'),
        (r'fondant|lava', 'Chocolate fondant and lava cake'),
        (r'brownie', 'Brownie'),
        (r'cookie', 'Cookies and cookie dough'),
        (r'gulab jamun|ras malai|rabri|mango sticky rice|bingsu|kulfi', 'Bingsu and other Asian desserts'),
        (r'br[uû]l[eé]e', 'Crème brûlée'),
        (r'cheesecake', 'Cheesecake'),
        (r'ice cream|gelato|sorbet', 'Ice cream, gelato and sorbet'),
        (r'cheese ?board|selection of cheese', 'Cheese board'),
        (r'affogato', 'Affogato'),
        (r'\bcake\b|torte|sponge', 'Sponge and other cakes'),
    ],
}
RULES = {k: [(R(p), lab) for p, lab in v] for k, v in RULES.items()}


def main():
    A = json.load(open(FN, encoding='utf-8'))
    t = open('pick-data.js', encoding='utf-8').read()
    P = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]
    LABS = {c['k']: {i['l'] for i in c['items']} for c in P['courses']}
    ren = fill = 0
    for v in A['venues']:
        for d in v['dishes']:
            k = d.get('course')
            if d.get('dish') and (k, d['dish']) in RENAME:
                d['dish'] = RENAME[(k, d['dish'])]; ren += 1
            elif not d.get('dish') and d['name'].strip().lower() not in KEEP_NULL:
                for rx, lab in RULES.get(k, []):
                    if rx.search(d['name']):
                        if lab:
                            assert lab in LABS[k], (k, lab)
                            d['dish'] = lab; fill += 1
                        break
    if ren or fill:
        A['mapped'] = '2026-12-05'
    json.dump(A, open(FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'menu audit remap: {ren} renamed, {fill} filled')


if __name__ == '__main__':
    main()
