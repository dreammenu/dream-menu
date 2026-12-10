#!/usr/bin/env python3
"""How Dream Menu compares: published outside sources set against Dream Menu's own figures.

Run from the repository root after build_trends.py:  python3 tools/build_benchmarks.py

Outside figures are kept in this file (BENCH) with their source, date, link and what they measure; Dream Menu
figures are read live from the site's data files, so every comparison stays current after a refresh.
Nothing from outside sources is ever merged into Dream Menu's own counts or charts.

Writes:
  bench-public.js          window.DM_BENCHP  comparisons that use only figures already public on the site
  partner/bench-data.js    window.DM_BENCHX  every comparison, including dish and drink movement (sign-in)

Verdicts: 'agrees' (same direction or a similar level), 'differs' (opposite direction or a clearly different level),
'context' (a different measure that frames the Dream Menu figure rather than testing it).
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


P = load('partner-data.js', 'DM_PARTNER')
I = load('partner/intel-data.js', 'DM_INTEL')
TP = load('trend-public.js', 'DM_TRENDP')
SC = json.load(open('tools/data/static-counts.json', encoding='utf-8'))
N_ALL = P['n_all']                    # headline: latest interview number
N_SHEET = P.get('n_sheet', N_ALL)     # coded sheet interviews: the base for every share below


def item(course, label):
    t = P['trends'][course]
    # published lists first, then every tracked dish, then the parts inside family dishes (26 Nov 2026)
    for it in t['groups'] + t['cats'] + t.get('all', []) + [x for v in (t.get('parts') or {}).values() for x in v]:
        if (it.get('l') or it['c']) == label:
            return it
    raise KeyError(label)


def deb(key, *answers):
    d = SC['debates'][key]
    c = sum(d['c'].get(a, 0) for a in answers)
    return round(100 * c / d['n'], 1), d['n']


def binned(label):
    for lab, n in P['extra']['bin']:
        if lab == label:
            return n
    return 0


def mv(course, label):
    it = item(course, label)
    return dict(early=it['early'], late=it['late'], move=it['move'], p=it['p'], sig=it['sig'], pct=it['pct'])


def staple(label):
    for s in TP['staples']:
        if s['l'] == label:
            return s
    return None


def fmt_move(m):
    return f"{m['early']}% earlier, {m['late']}% recent ({'+' if m['move'] > 0 else '−'}{abs(m['move']):.1f} pts{', a clear move' if m['sig'] else ', within noise'})"


B = []


def add(**kw):
    B.append(kw)


# ---------------------------------------------------------------- debates (public)
pine, pine_n = deb('pineapple', 'Yes')
add(id='pineapple', topic='Pineapple on pizza', theme='Debates', tier='public', verdict='agrees', kind='level',
    dm=dict(v=pine, unit='%', text=f'{pine}% say yes', base=f'{pine_n:,} guests'),
    ext=dict(v=53, unit='%', text='53% of Britons like pineapple on pizza', who='YouGov, GB adults', date='2017',
             url='https://yougov.co.uk/news/2017/03/06/does-pineapple-belong-pizza'),
    extra='A January 2024 YouGov survey again found that more than half of Britons love or like it (reported by Reuters, January 2025).',
    read='Foodies split almost exactly like the general public. Pineapple is a genuine 50:50 call, so it belongs on a pizza menu as an option, not a statement.')
cof, tea_n = deb('tea', 'Coffee')
tea, _ = deb('tea', 'Tea')
add(id='tea', topic='Tea or coffee', theme='Debates', tier='public', verdict='differs', kind='level',
    dm=dict(v=cof, unit='%', text=f'{cof}% pick coffee ({tea}% tea)', base=f'{tea_n:,} guests'),
    ext=dict(v=37, unit='%', text='Among under-35s, 37% prefer coffee and 25% prefer tea', who='YouGov polling, reported by Beverage Daily', date='July 2025',
             url='https://www.beveragedaily.com/Article/2025/07/01/delifrance-brews-up-fresh-insight-into-the-uks-coffee-craze/'),
    extra='Across all British adults, 41% drink tea and 40% drink coffee at least twice a day (YouGov Profiles, 2025). In 2012, 52% of Britons preferred tea.',
    read='Even against younger Britons, the most coffee-led group in national polling, Dream Menu guests lean much further to coffee. That reflects who answers (urban, food-led, many in the trade), so read coffee demand here as the leading edge, not the national average.')
irn, coke_n = deb('coke', 'Irn Bru')
coke, _ = deb('coke', 'Coca Cola')
add(id='irnbru', topic='Irn-Bru or Coke', theme='Debates', tier='public', verdict='differs', kind='level',
    dm=dict(v=irn, unit='%', text=f'{irn}% pick Irn-Bru ({coke}% Coke)', base=f'{coke_n:,} guests'),
    ext=dict(v=21, unit='%', text='Irn-Bru was 21% of 330ml cans sold with Scottish takeaways, against 36% for Coke', who='Scoffable takeaway orders, Scotland', date='2022',
             url='https://www.scoffable.com/article/irnbru-vs-coke-ten-years-of-takeaway-data'),
    extra='AG Barr says Irn-Bru accounts for one in every two flavoured fizzy drink cans in Scotland and grew ahead of the soft-drinks market (Circana, 12 weeks to 18 July 2026).',
    read='Irn-Bru wins the loyalty question; Coke wins the order that comes with a takeaway meal. Both are true: one is identity, the other is habit. A range in Scotland needs both, with Irn-Bru as the local signal.')
tap, w_n = deb('water', 'Tap', 'Scottish tap water')
add(id='water', topic='Tap water with dinner', theme='Debates', tier='public', verdict='agrees', kind='level',
    dm=dict(v=tap, unit='%', text=f'{tap}% ask for tap water', base=f'{w_n:,} guests'),
    ext=dict(v=33, unit='%', text='About a third of people drink tap water when eating out in restaurants', who='Local Government Association survey, 3,000 people', date='2016',
             url='https://www.yorkshirepost.co.uk/health/tap-water-should-be-offered-families-eating-out-1799806'),
    read='Roughly one diner in three takes tap water in both sources. The rest split between still and sparkling, so a bottled water offer still matters to two tables in three.')

# ---------------------------------------------------------------- trends guests want gone vs market growth (public)
mat = binned('Matcha')
add(id='matcha', topic='Matcha', theme='Trends', tier='public', verdict='differs', kind='direction',
    dm=dict(dir='down', text=f'The trend guests most want binned, named by {100 * mat / N_SHEET:.1f}% of all interviews', base=f'{N_SHEET:,} coded interviews'),
    ext=dict(dir='up', text='Consumers choosing matcha lattes 33.5% more than a year earlier; matcha dishes on UK menus doubled', who='Tastewise, UK consumer and menu data', date='June 2026',
             url='https://tastewise.io/blog/uk-menu-trends'),
    extra='A matcha iced latte was one of the UK’s top trending Deliveroo orders of 2025.',
    read='Growth and backlash at once: the classic sign of a polarising trend near its peak. Serve it well for the fans who want it, but don’t build a menu identity around it.')
dub = binned('Dubai chocolate')
add(id='pistachio', topic='Dubai chocolate and pistachio', theme='Trends', tier='public', verdict='differs', kind='direction',
    dm=dict(dir='down', text=f'Second most-named trend to bin, named by {100 * dub / N_SHEET:.1f}% of all interviews', base=f'{N_SHEET:,} coded interviews'),
    ext=dict(dir='up', text='Pistachio reaching consumers 44% faster than a year earlier; pistachio with chocolate up 28%', who='Tastewise, UK consumer data', date='June 2026',
             url='https://tastewise.io/blog/uk-menu-trends'),
    read='The same pattern as matcha. Pistachio as a flavour still has room; the viral Dubai bar format is what foodies are tired of.')
ld = binned('Loaded and dirty food')
add(id='loaded', topic='Loaded and dirty food', theme='Trends', tier='public', verdict='differs', kind='direction',
    dm=dict(dir='down', text=f'{100 * ld / N_SHEET:.1f}% of all interviews name loaded and dirty food as a trend to bin', base=f'{N_SHEET:,} coded interviews'),
    ext=dict(dir='up', text='Loaded fries and shareable potato platters recommended as plant-forward wins for pubs and bars', who='UKHospitality trend report', date='2026',
             url='https://www.ukhospitality.org.uk/?p=10357'),
    read='A gap between what the trade is advised to add and what foodies say they are tired of. Worth testing before adding loaded formats to a menu.')
tir = staple('Tiramisu')
if tir:
    add(id='tiramisu', topic='Tiramisu', theme='Dishes', tier='public', verdict='agrees', kind='direction',
        dm=dict(dir='flat', text=f"Steady staple: {tir['pct']}% of dessert answers, between {tir['lo']}% and {tir['hi']}% in every full quarter", base='dessert answers'),
        ext=dict(dir='up', text='Tiramisu up nearly 15% in consumer demand', who='Tastewise, UK consumer data', date='June 2026',
                 url='https://tastewise.io/blog/uk-menu-trends'),
        read='The biggest single dessert on the Dream Menu, and still growing in the wider market. As safe as dessert gets.')

# ---------------------------------------------------------------- market context (public)
add(id='ooh', topic='How often Scotland eats out', theme='Market', tier='public', verdict='context', kind='context',
    dm=dict(text='Dream Menu asks what people would choose, not how often they buy', base=f'{N_SHEET:,} coded interviews'),
    ext=dict(text='Out-of-home transactions in Scotland fell 7% in 2025, to 809 million; delivery transactions fell 30%', who='Food Standards Scotland, Worldpanel by Numerator', date='2026',
             url='https://www.foodstandards.gov.scot/science-and-evidence/monitoring-out-of-home-food-and-drink-purchases-in-scotland-and-great-britain-2024-2025'),
    read='Fewer trips make each visit count for more. Dream Menu shows what people want from the visits they still make: the dishes worth leaving the house for.')
add(id='sites', topic='Venues trading', theme='Market', tier='public', verdict='context', kind='context',
    dm=dict(text=f"Guests have named {load('dm-data.js', 'DM')['meta'].get('venues', 0) or len(load('dm-data.js', 'DM')['venues']):,} venues", base='venue mentions'),
    ext=dict(text='Britain had 98,319 licensed venues in September 2026, 977 fewer than a year earlier (−1.0%)', who='NIQ Hospitality Market Monitor (CGA data)', date='October 2026',
             url='https://www.vinetur.com/en/20261030110108/britain-lost-977-licensed-hospitality-venues-in-the-year-to-september.html'),
    read='A shrinking market concentrates demand. The venues guests name repeatedly are the ones with a reason to visit that survives a squeeze.')

# ---------------------------------------------------------------- partner: dish and drink movement against the market
sun = mv('m', 'Sunday roast')
add(id='roast', topic='Sunday roast', theme='Dishes', tier='partner', verdict='differs', kind='direction',
    dm=dict(dir='down' if sun['sig'] and sun['move'] < 0 else 'flat', text='Share of main answers: ' + fmt_move(sun), base='main answers'),
    ext=dict(dir='up', text='Consumer demand for Sunday roast up 11.6% in a year', who='Tastewise, UK consumer data', date='June 2026',
             url='https://tastewise.io/blog/uk-menu-trends'),
    read='People still eat roasts, but fewer name one as their dream main. A habit, not an aspiration: keep it on for Sunday trade, and don’t expect it to drive a new opening.')
veg = mv('d', 'Vegetables and salad')
fry = mv('d', 'Potatoes and fries')
add(id='sides', topic='Sides: fries against greens', theme='Dishes', tier='partner', verdict='differs', kind='direction',
    dm=dict(dir='down', text=f"Potatoes and fries {fry['early']}% → {fry['late']}% of side answers; vegetables and salad {veg['early']}% → {veg['late']}%{' (both clear moves)' if fry['sig'] and veg['sig'] else (' (fries a clear move; vegetables not yet beyond chance)' if fry['sig'] else '')}", base='side answers'),
    ext=dict(dir='up', text='Operators growing the number and price of sides to lift spend; vegetable dishes present but not leading menu growth', who='Lumina Intelligence Menu Tracker, 80 UK chains', date='2025 to May 2026',
             url='https://www.lumina-intelligence.com/?p=41434'),
    read='Menus are adding sides; guests are switching which sides they want. The opportunity for a supplier is greens, seasonal veg and salads priced as an upsell, not more fries.')
ck = mv('a', 'Cocktails')
add(id='cocktails', topic='Cocktails', theme='Drinks', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='down', text='Share of alcoholic drink answers: ' + fmt_move(ck), base='drink answers, original question'),
    ext=dict(dir='down', text='Espresso martini down 15%, Aperol spritz down 14%, mojito down 13% in consumer demand', who='Tastewise, UK consumer data', date='June 2026',
             url='https://tastewise.io/blog/uk-menu-trends'),
    read='Both sources show cocktails cooling. Guests are moving to whisky, lager and beer.')
wh = mv('a', 'Whisky')
add(id='whisky', topic='Whisky', theme='Drinks', tier='partner', verdict='differs', kind='direction',
    dm=dict(dir='up', text='Share of alcoholic drink answers: ' + fmt_move(wh), base='drink answers, original question'),
    ext=dict(dir='down', text='Diageo’s Great Britain spirits sales fell by a mid-single-digit percentage in early 2026', who='Diageo trading update via Morning Advertiser', date='May 2026',
             url='https://www.morningadvertiser.co.uk/Article/2026/05/06/demand-for-guinness-contributes-to-diageo-sales-growth/'),
    extra='Scotland is different: whisky’s on-trade sales value in Scotland grew 18.2% in 2023, giving Scotland 15.4% of UK on-trade whisky sales (CGA by NIQ).',
    read='A Scottish story running against the national spirits market. Whisky is rising on Dream Menu because the panel is mostly Scottish, where whisky has been gaining on-trade share. Treat it as a Scotland range priority, not a UK one.')
gs = mv('a', 'Guinness and stout')
add(id='guinness', topic='Guinness', theme='Drinks', tier='partner', verdict='differs', kind='direction',
    dm=dict(dir='flat', text='Guinness and stout, share of alcoholic drink answers: ' + fmt_move(gs), base='drink answers, original question'),
    ext=dict(dir='up', text='One in nine pints poured in the UK is a Guinness; the UK’s number-one on-trade beer with double-digit growth', who='CGA by NIQ via Marketing Week; Diageo', date='2025 to 2026',
             url='https://www.marketingweek.com/guinness-women-younger-drinkers/'),
    read='The market’s biggest beer story barely registers as a dream drink. Guinness is what people order, not what they dream of; beer as a whole is rising on Dream Menu, led by lager.')
bc = mv('p', 'Baked cheesecake')
add(id='cake', topic='Cheesecake and big cakes', theme='Dishes', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='down', text='Baked cheesecake, share of dessert answers: ' + fmt_move(bc), base='dessert answers'),
    ext=dict(dir='down', text='Chocolate cake down 24%, cupcakes down 38%, birthday cake down 41% in consumer demand', who='Tastewise, UK consumer data', date='June 2026',
             url='https://tastewise.io/blog/uk-menu-trends'),
    read='Cake fatigue shows in both. The desserts holding up are tiramisu, sticky toffee pudding and lighter, fruit-led plates.')
o = I['ops']
add(id='confidence', topic='Operator confidence', theme='Market', tier='partner', verdict='context', kind='context',
    dm=dict(text=f"Look Ahead operators rate the next 12 months {o['conf12']:.1f} out of 10", base=f"{o['n']} operators, mostly micro and small"),
    ext=dict(text='51% of hospitality leaders confident about the next 12 months; only 16% of independents', who='NIQ and Zonal Business Confidence Survey, leaders of 16,000+ sites', date='Feb to Mar 2026',
             url='https://www.morningadvertiser.co.uk/Article/2026/04/01/hospitality-confidence-rebounds-but-costs-hit-small-pubs-and-operators'),
    read='Dream Menu’s operators are small independents, the group NIQ finds least confident. Their middling score is in line with that: cautious, not collapsing.')
add(id='prices', topic='Prices', theme='Market', tier='partner', verdict='agrees', kind='context',
    dm=dict(text=f"{o['rising']}% of operators see supplier prices rising", base=f"{o['sup_base']} operators"),
    ext=dict(text='Restaurant and hotel prices up 3.8% in the year to September 2026, against 3.5% for all prices', who='Office for National Statistics, CPI', date='October 2026',
             url='https://www.babypips.com/news/headline-uk-inflation-september-2026-cpi-fuel-prices-boe-rate-hike'),
    read='Costs are still rising faster than prices overall, which is why operators are reaching for supplier renegotiation and menu engineering first.')

# ---------------------------------------------------------------- added 13 Nov 2026: more tests against wider research
AD = load('analysis-data.js', 'DM_ANALYSIS')
DRK = load('drinks-new.js', 'DM_DRINKS')
gp = lambda course, label: next(g for g in P['trends'][course]['groups'] if g['c'] == label)
dish = lambda course, label: item(course, label)
_it_s, _it_m, _tir = gp('s', 'Pasta and Italian'), gp('m', 'Pasta and Italian'), dish('p', 'Tiramisu')
add(id='italian', topic='Italian food', theme='Dishes', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"Italian ranks on starters, mains and desserts: {_it_s['pct']}% of starters, {_it_m['pct']}% of mains, and tiramisu is the most-named dessert ({_tir['pct']}%)", base='course answers'),
    ext=dict(text='Italian is Britain’s favourite cuisine, chosen by 51% (Chinese 46%, British 43%, Indian 41%)', who='YouGov, GB adults', date='April 2022',
             url='https://yougov.com/en-gb/articles/41659-part-three-favourite-cuisines-and-junk-food'),
    read='The national favourite shows up across the whole dream menu, not just at the pizzeria. Glasgow’s Italian heritage makes it even stronger here: a safe anchor for any range or menu.')
_stp = dish('p', 'Sticky toffee pudding')
_AU = {}
if os.path.exists('menu-audit-public.js'):
    _AU = {r['l']: r for r in json.loads(open('menu-audit-public.js', encoding='utf-8').read().split('window.DM_AUDIT=', 1)[1].strip().rstrip(';'))['rows']}
_stp_au = _AU.get('Sticky toffee pudding')
add(id='stp', topic='Sticky toffee pudding', theme='Dishes', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"The number {1 + [c.get('l') or c['c'] for c in P['trends']['p']['cats']].index('Sticky toffee pudding')} dessert, {_stp['pct']}% of dessert answers" + (', and one of the steady staples' if staple('Sticky toffee pudding') else ''), base='dessert answers'),
    ext=dict(text='73% of Britons who have tried sticky toffee pudding like it, one of the best-liked British desserts', who='YouGov, classic British dishes ranked', date='June 2019',
             url='https://yougov.com/en-gb/articles/23758-classic-british-cuisine-ranked-britons'),
    read='Widely liked by the public and a dream dessert for foodies: the rare dish that is both a crowd-pleaser and an aspiration.'
         + (f" Yet only {_stp_au['menus']:.0f}% of the dessert menus we audited list it." if _stp_au else ''))
_pz = next((n for l, n in P['extra']['guilty'] if l == 'Takeaway pizza'), 0)
add(id='pizza', topic='Takeaway pizza', theme='Debates', tier='public', verdict='agrees', kind='context',
    dm=dict(text=('The most-named guilty pleasure' if P['extra']['guilty'][0][0] == 'Takeaway pizza' else 'A top guilty pleasure') + f", named by {100 * _pz / N_SHEET:.1f}% of all interviews", base=f'{N_SHEET:,} coded interviews'),
    ext=dict(text='Takeaway pizza is one of Britain’s three favourite junk foods, picked by 31% (41 to 42% of under-40s)', who='YouGov, GB adults', date='April 2022',
             url='https://yougov.com/en-gb/articles/41659-part-three-favourite-cuisines-and-junk-food'),
    read='Foodies and the public share the same comfort food. Pizza is the treat people return to, which is why it sells on delivery even when it is nobody’s dream main.')
_dc, _cc = dish('k', 'Diet Coke and Coke Zero'), dish('k', 'Coca-Cola')
add(id='diet', topic='Diet and zero-sugar cola', theme='Drinks', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"Diet Coke and Coke Zero are named by {_dc['pct']}% of soft drink answers, against {_cc['pct']}% for full-sugar Coca-Cola", base='soft drink answers'),
    ext=dict(text='More than seven in ten soft drinks sold in the UK are low- or no-calorie', who='British Soft Drinks Association, Annual Industry Insights Report', date='July 2026',
             url='https://www.beveragedaily.com/Article/2026/07/22/uk-soft-drinks-saw-record-value-in-2025-despite-global-challenges/'),
    read='The same shift in both: sugar-free is the default cola now. A soft drinks range should lead with zero-sugar, with full-sugar as the option.')
_mg, _sm, _mt = dish('a', 'Margarita'), dish('a', 'Spicy margarita'), dish('a', 'Martini')
_cocktails = sorted([c for c in P['trends']['a']['cats'] if c.get('g') == 'Cocktails'], key=lambda c: -c['pct'])
_mt_rank = 1 + [c.get('l') or c['c'] for c in _cocktails].index('Martini')
add(id='margarita', topic='Margaritas', theme='Drinks', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"Margarita and spicy margarita together take {_mg['pct'] + _sm['pct']:.1f}% of alcoholic drink answers, the biggest single cocktail family", base='alcoholic drink answers'),
    ext=dict(text='The Margarita is number one in the top 10 cocktails for 2026', who='Bacardi Cocktail Trends Report, via Morning Advertiser', date='December 2025',
             url='https://www.morningadvertiser.co.uk/Article/2025/12/19/key-cocktail-trends-for-pubs-in-2026'),
    extra='Dream Menu adds the twist: the spicy version is named more often than the classic.',
    read='Both put the margarita first. The local detail is heat: guests want the spicy one, so a menu with only a classic margarita is missing the version they ask for.')
add(id='martini', topic='Martini', theme='Drinks', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"{_mt['pct']}% of alcoholic drink answers, the number {_mt_rank} cocktail", base='alcoholic drink answers'),
    ext=dict(text='The Dry Martini is in the top 10 cocktails for 2026', who='Bacardi Cocktail Trends Report, via Morning Advertiser', date='December 2025',
             url='https://www.morningadvertiser.co.uk/Article/2025/12/19/key-cocktail-trends-for-pubs-in-2026'),
    read='The martini revival the trade reports is visible in what foodies name: a classic that earns its place on a short list.')
_af = next((g for g in DRK['alc']['groups'] if g['l'] == 'Alcohol-free instead'), None)
if _af:
    add(id='nolo', topic='Alcohol-free', theme='Drinks', tier='public', verdict='agrees', kind='context',
        dm=dict(text=f"{_af['pct']}% answer the alcoholic drink question with something alcohol-free", base=f"{DRK['alc']['n']:,} alcoholic drink answers since August 2026"),
        ext=dict(text='44% of UK adults choose no- or low-alcohol drinks to moderate (49% of young adults), up from 31% in 2018', who='Drinkaware Monitor', date='October 2025',
                 url='https://www.drinkaware.co.uk/news/half-of-young-adults-are-now-choosing-no-low-alcohol-drinks'),
        read=f"Moderation is mainstream. Dream Menu shows how far it goes: about one guest in {round(100 / _af['pct'])} picks alcohol-free even when asked for their dream alcoholic drink. Give it its own priced section.")
_t10 = AD['critics']['marks']['10']
add(id='wom', topic='Word of mouth', theme='Places', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"The 10% most-named venues take {_t10:.0f}% of all venue mentions", base='venue mentions'),
    ext=dict(text='59% of Gen Z discover restaurants through recommendations from friends or family; 43% through social media', who='YouGov, Gen Z eating out', date='August 2026',
             url='https://yougov.com/en-gb/articles/55399-how-gen-z-consumers-eat-out-in-2026-attitudes-restaurant-types-and-discovery-drivers'),
    read='Recommendation is still the main way people choose, and it concentrates: a small set of venues gets most of the word of mouth. Being the place people name matters more than being seen.')
_sp = binned('Small plates')
add(id='smallplates', topic='Small plates', theme='Trends', tier='public', verdict='agrees', kind='direction',
    dm=dict(dir='down', text=f"One of the trends guests most want binned, named by {100 * _sp / N_SHEET:.1f}% of all interviews", base=f'{N_SHEET:,} coded interviews'),
    ext=dict(dir='down', text='56% of UK diners now prefer individual dishes to sharing plates', who='OpenTable, reported by The Independent', date='March 2026',
             url='https://www.aol.com/news/no-longer-radical-tyranny-small-060000356.html'),
    read='Both point the same way: small-plate fatigue is real. Guests want a proper main they don’t have to share or order three of.')
_sea, _sc = gp('s', 'Shellfish and squid'), dish('s', 'Scallops')
add(id='scallops', topic='Scottish seafood', theme='Dishes', tier='public', verdict='agrees', kind='context',
    dm=dict(text=f"Shellfish and squid are {_sea['pct']}% of dream starters; scallops are " + ('the most-named starter across every interview' if P['trends']['s']['cats'][0].get('l') == 'Scallops' else 'a leading starter') + f" ({_sc['pct']}%)", base='starter answers'),
    ext=dict(text='Scallops are the most favoured Scottish seafood species in UK Michelin-starred restaurants; 80% of starred restaurants use Scottish seafood', who='Seafood Scotland, Making Waves', date='April 2025',
             url='https://www.seafoodscotland.org/wp-content/uploads/2025/06/SFS-Making-Waves-Report-2025_Web.pdf'),
    read='Chefs at the top of the guides and guests choosing a dream starter land on the same thing: Scottish scallops. The strongest local story in the data.')
_beef, _chk = gp('m', 'Steak and beef'), gp('m', 'Chicken')
add(id='steakchicken', topic='Steak against chicken', theme='Dishes', tier='public', verdict='differs', kind='context',
    dm=dict(text=f"Steak and beef are {_beef['pct']}% of dream mains; chicken {_chk['pct']}%", base='main answers'),
    ext=dict(text='Chicken is 62.4% of the meat-centred meals Britons eat out of home; beef grew 2.7%', who='AHDB, Worldpanel by Numerator', date='October 2025',
             url='https://ahdb.org.uk/news/consumers-craving-meaty-meals-when-dining-out'),
    read='Chicken is what Britain eats out; steak is what it dreams of. Guests trade up to beef for the meals that matter, which is where a premium steak range earns its margin.')

# partner: movement checked against the market
cod = mv('m', 'Cod, hake and white fish')
seam = gp('m', 'Fish')
add(id='fish', topic='Fish mains', theme='Dishes', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text='Cod, hake and white fish, share of main answers: ' + fmt_move(cod) + f"; fish as a whole is {seam['pct']}% of mains", base='main answers'),
    ext=dict(dir='up', text='Seafood servings out of home up 6%, worth £5.9bn; pubs up 28%', who='Seafish, foodservice data', date='2023',
             url='https://seafish.org/insight-and-research/foodservice-data-and-insight'),
    read='Fish is gaining in both. A clear Dream Menu riser with the market behind it: a range opportunity, led by white fish.')
lg, bc_ = mv('a', 'Lager'), gp('a', 'Beer and cider')
add(id='beer', topic='Beer and lager', theme='Drinks', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text='Lager, share of alcoholic drink answers: ' + fmt_move(lg) + f"; beer and cider together {bc_['early']}% → {bc_['late']}%", base='drink answers, original question'),
    ext=dict(dir='up', text='Pub beer sales at a record £14bn; premium world lagers worth £4bn', who='HEINEKEN UK Beer Report, CGA by NIQ data', date='June 2026',
             url='https://www.heineken.co.uk/media/no-stout-about-it-pub-beer-sales-hit-record-breaking-14bn'),
    read='Beer’s record year shows up as a shift in what guests dream of drinking: lager is taking share from cocktails.')
vs, fm, lf = mv('d', 'Vegetables and salad'), mv('p', 'Fruit and meringue'), mv('d', 'Loaded fries')
add(id='healthier', topic='Lighter, fresher plates', theme='Dishes', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text=f"Vegetables and salad sides {vs['early']}% → {vs['late']}%; fruit and meringue desserts {fm['early']}% → {fm['late']}%; loaded fries {lf['early']}% → {lf['late']}%{' (all clear moves)' if vs['sig'] and fm['sig'] and lf['sig'] else ''}", base='side and dessert answers'),
    ext=dict(dir='up', text='48% of diners have tried nutrient-dense foods out of home and want them again; 47% are cutting back on ultra-processed food when eating out', who='Bidfood and CGA by NIQ, 2,000 UK adults', date='May 2025',
             url='https://www.bidfood.co.uk/food-and-drink-trends-2026/whole-lotta-goodness-2'),
    read='The health shift the wholesalers predict is already in the answers: greens and fruit up, loaded and fried sides down.')
# added 18 Nov 2026 from the research brief: the 2026 trend calls, checked against Scottish answers
med_d, med_s, med_m = mv('d', 'Mediterranean and Middle Eastern'), mv('s', 'Mediterranean and Middle Eastern'), mv('m', 'Mediterranean and Middle Eastern')
add(id='mediterranean', topic='Mediterranean food', theme='Dishes', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text=f"Mediterranean and Middle Eastern sides {med_d['early']}% → {med_d['late']}%{' (a clear move)' if med_d['sig'] else ''}; starters {med_s['early']}% → {med_s['late']}%; mains {med_m['early']}% → {med_m['late']}%", base='side, starter and main answers'),
    ext=dict(dir='up', text='Mediterranean, Greek and contemporary Asian restaurants had the biggest increases in UK dining in 2025', who='OpenTable, 2026 Dining Trends', date='late 2025',
             url='https://www.opentable.co.uk/restaurant-solutions/2026-diner-trends/'),
    read='Both see Mediterranean food rising, but in Scotland it rises as dips, flatbreads and salads beside the main, not as the main itself. Sell it as sides and starters.')
as_d, as_m = mv('d', 'Asian'), mv('m', 'Asian')
add(id='asian', topic='Asian flavours', theme='Trends', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text=f"Asian sides {as_d['early']}% → {as_d['late']}%{' (a clear move)' if as_d['sig'] else ''}; Asian mains {as_m['early']}% → {as_m['late']}% (within noise)", base='side and main answers'),
    ext=dict(dir='up', text='“Flavours less travelled” (Korean, Malaysian) and fast-forward flavours such as gochujang and chilli jam named as 2026 trends', who='Bidfood with CGA by NIQ, 2,000 UK adults', date='survey May 2025, published October 2025',
             url='https://www.bidfood.co.uk/bidfood-food-and-drink-trends-2026/'),
    read=('The wholesaler call is showing up first on the side of the plate: Asian sides are a clear riser while Asian mains hold. Lead with sauces, pickles and small sides.' if as_d['sig'] else 'Asian sides are rising but not yet beyond chance, and Asian mains hold. Worth watching rather than a range call yet.'))
lat_d = mv('d', 'Mexican and Latin')
add(id='latin', topic='Latin American food', theme='Trends', tier='partner', verdict='differs', kind='direction',
    dm=dict(dir='down', text=f"Mexican and Latin sides {lat_d['early']}% → {lat_d['late']}%{' (a clear move)' if lat_d['sig'] else ''}", base='side answers'),
    ext=dict(dir='up', text='South American dishes such as arepas, patacones and ceviche named among 2026’s rising flavours', who='Bidfood with CGA by NIQ, 2,000 UK adults', date='survey May 2025, published October 2025',
             url='https://www.bidfood.co.uk/bidfood-food-and-drink-trends-2026/'),
    read='Not here yet. Food-led guests are moving away from Mexican sides such as nachos and corn ribs. Stock Latin lines to order and watch the next two quarters before ranging them.')
st_m, vg_d = mv('m', 'Steak and beef'), mv('d', 'Vegetables and salad')
add(id='meatveg', topic='Meat back, vegetables beside it', theme='Dishes', tier='partner', verdict='agrees', kind='direction',
    dm=dict(dir='up', text=f"Steak and beef mains {st_m['early']}% → {st_m['late']}%{' (a clear move)' if st_m['sig'] else ' (within noise)'}; vegetable and salad sides {vg_d['early']}% → {vg_d['late']}%{' (a clear move)' if vg_d['sig'] else ''}", base='main and side answers'),
    ext=dict(dir='up', text='Meat is back at the centre of the plate as plant-based meat stalls; fibre is “the new protein”', who='Datassential 2026 Trends (US menus)', date='November 2025',
             url='https://datassential.com/resource/datassential-2026-food-and-beverage-trends-report/'),
    read='The same shape in Scotland: guests dream of a proper steak and want vegetables beside it, not meat substitutes. Range real meat and better veg, not plant-based copies.')
add(id='scotland-trade', topic='Scottish trading conditions', theme='Market', tier='partner', verdict='agrees', kind='context',
    dm=dict(text=f"{next(v for k, v in o['signals'] if k == 'More closures nearby')}% of operators see more closures nearby; {o['call'][0][2]}% call trading deteriorating; energy and food costs are each named by {o['pressures'][0][1]}%", base=f"{o['n']} operators, mostly micro and small"),
    ext=dict(text='75% of Scottish licensed businesses saw profitability fall; 14% were considering closure; nearly 90% expect a further downturn', who='Scottish Licensed Trade Association survey, 350+ venues', date='August 2025',
             url='https://lardermag.co.uk/scottish-hospitality-faces-brutal-outlook-as-closures-loom-and-losses-mount'),
    read='Dream Menu’s operator panel reads the market the same way the trade body does: cost-led, cautious, with closures close to home.')

ORDER = {'agrees': 0, 'differs': 1, 'context': 2}
meta = dict(last=P['last'], n_all=N_ALL, built=P['built'],
            note='Each Dream Menu figure is set beside published research on the same topic: national polls, trade bodies, wholesalers, sales data and menu trackers. Outside figures are quoted with their source and date and never mixed into Dream Menu data. Where the two differ, the card explains the local reason.')
pub = [b for b in B if b['tier'] == 'public']
hdr = '/* Generated by tools/build_benchmarks.py on ' + P['built'] + '. '
open('bench-public.js', 'w', encoding='utf-8').write(hdr + 'Public comparisons only. */\nwindow.DM_BENCHP=' + json.dumps(dict(meta=meta, items=pub), ensure_ascii=False, separators=(',', ':')) + ';\n')
open('partner/bench-data.js', 'w', encoding='utf-8').write(hdr + 'Partner only (behind sign-in). */\nwindow.DM_BENCHX=' + json.dumps(dict(meta=meta, items=B), ensure_ascii=False, separators=(',', ':')) + ';\n')
print('benchmarks', len(B), 'public', len(pub), {v: sum(1 for b in B if b['verdict'] == v) for v in ORDER})
