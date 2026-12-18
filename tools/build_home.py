"""Build the home page structure and its "This quarter" findings band.

Run after refresh_static.py, build_trends.py, build_drinks.py and build_benchmarks.py,
and before build_nav.py. Safe to rerun.

  * writes the #now section: three findings from Dream Menu data, each with a
    plain recommendation, plus one outside check kept visibly separate
  * puts the sections in a fixed order and drops the old "Go deeper" block
  * points the hero buttons at the findings and the map
  * labels the comfort lists as shares of all interviews
Only public, course-level figures are used here.
"""
import benchlib
import html, json, re

ROOT = '.'


def load(fn):
    s = open(fn, encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rstrip().rstrip(';').rindex('}') + 1])


T = load('trend-public.js')
DR = load('drinks-new.js')
B = load('bench-public.js')
N_ALL = T['meta']['n_all']
e = html.escape


def pct(v):
    return f'{v:.1f}%'


def times(r):
    """Plain words for a ratio: 2.3 -> 'more than twice', 3.1 -> 'three times'."""
    words = {2: 'twice', 3: 'three times', 4: 'four times', 5: 'five times'}
    w = int(r)
    if w < 2:
        return f'{r:.1f} times'
    if w in words:
        return ('more than ' if r - w >= 0.2 else 'about ') + words[w]
    return f'about {round(r)} times'


def mini(rows, cap):
    """8 Dec 2026: each finding shows its evidence as a small bar chart. rows: (label, value in %, kind) with kind
    'then' (the earlier figure), 'now' (the finding) or 'ext' (an outside or poll figure). One scale per card."""
    top = max(v for _, v, _ in rows) or 1
    bars = ''.join(f'<div class="hv-row hv-{k}"><span class="hv-l">{l}</span><span class="hv-t"><i style="width:{max(1.5, 100 * v / top):.1f}%"></i></span><b>{v:.1f}%</b></div>'
                   for l, v, k in rows)
    return f'<figure class="hf-viz">{bars}<figcaption>{cap}</figcaption></figure>'


def card(n, tag, title, body, do, link, label, kind='', viz=''):
    return (f'<article class="hf-card{kind}"><div class="hf-n">{n}</div><div class="hf-tag">{tag}</div>'
            f'<h3>{title}</h3>{viz}<p>{body}</p><p class="hf-do"><b>What to do</b>{do}</p>'
            f'<a class="hf-more" href="{link}">{label} &rarr;</a></article>')


cards = []
# Home findings rewritten 24 Nov 2026 (Gordon: make them insights an audience would be impressed by). Six cards, each a
# surprising, quotable fact first, then what to do. All figures are computed here at every build, so they stay current.
import os
def jsdata(fn):
    s_ = open(fn, encoding='utf-8').read()
    m_ = re.search(r'window\.\w+\s*=\s*', s_)
    return json.JSONDecoder().raw_decode(s_[m_.end():])[0]
PD = jsdata('partner-data.js')
AD = jsdata('analysis-data.js')
SC = json.load(open('tools/data/static-counts.json', encoding='utf-8'))
AU = None
if os.path.exists('menu-audit-public.js'):
    AU = json.loads(open('menu-audit-public.js', encoding='utf-8').read().split('window.DM_AUDIT=', 1)[1].strip().rstrip(';'))
_gaps = sorted([r for r in (AU or {}).get('rows', []) if r['read'] == 'Opportunity'], key=lambda r: -r['demand'])
def one_in(p):
    return f'1 in {round(100 / p)}' if p else ''

# The two periods every early-to-late move compares (partner-data.js method), in words (5 Dec 2026)
_QN = {'Q1': ('January', 'March'), 'Q2': ('April', 'June'), 'Q3': ('July', 'September'), 'Q4': ('October', 'December')}
def _span(qs):
    a, b = qs[0].split('-'), qs[-1].split('-')
    if a[0] == b[0] and (a[1], b[1]) in (('Q1', 'Q2'), ('Q3', 'Q4')):
        return f"the {'first' if a[1] == 'Q1' else 'second'} half of {a[0]}"
    return f'{_QN[a[1]][0]} to {_QN[b[1]][1]} {b[0]}' if a[0] == b[0] else f'{_QN[a[1]][0]} {a[0]} to {_QN[b[1]][1]} {b[0]}'
_EARLY = _span(PD['method']['early'])
_LATE = f"since {_QN[PD['method']['late'][0].split('-')[1]][0]} {PD['method']['late'][0].split('-')[0]}"

# 1. Drinks: the cocktail's grip is slipping, spirits and whisky rising (like-for-like trend test on the drink question)
ag = {g['c']: g for g in PD['trends']['a']['groups']}
ac = {g['c']: g for g in PD['trends']['a'].get('cats', [])}
ck, sp, wh = ag.get('Cocktails'), ag.get('Spirits'), ac.get('Whisky / dram')
alc = {g['l']: g for g in DR['alc']['groups']}
af = alc.get('Alcohol-free instead')
if ck and ck.get('sig') and ck['move'] < 0:
    extra = ''
    if wh and wh.get('p', 1) < 0.05 and wh['late'] > wh['early']:
        extra = f' Whisky went from {pct(wh["early"])} to {pct(wh["late"])}, {times(wh["late"] / wh["early"])} as many picks.'
    elif sp and sp.get('sig'):
        extra = f' Spirits went from {pct(sp["early"])} to {pct(sp["late"])}.'
    cards.append(card(1, 'Drinks', 'The cocktail&rsquo;s grip is slipping',
        f'Cocktails fell from {pct(ck["early"])} of drink picks in {_EARLY} to {pct(ck["late"])} from April to August 2026, a move far beyond chance on the same single drink question (it was split into soft and alcoholic on 23 August).{extra}'
        + (f' And {one_in(af["pct"])} now answer &ldquo;your dream alcoholic drink&rdquo; with something alcohol-free.' if af else ''),
        'Keep a tight house cocktail list, give a proper whisky and beer offer room, and price alcohol-free as a section, not a footnote.',
        '/analysis/change#drinks', 'How drinks are moving',
        viz=mini([('Cocktails, then', ck['early'], 'then'), ('Cocktails, now', ck['late'], 'now')]
                 + ([('Whisky, then', wh['early'], 'then'), ('Whisky, now', wh['late'], 'now')] if wh and wh.get('p', 1) < 0.05 else []),
                 f'Share of drink picks, {_EARLY} against April to August 2026')))

# 2. Menus: dessert, the course nobody owns (6 Dec 2026: Question four, tools/data/openings.json), with the menu audit's
#    favourite-dessert gap as its evidence. Tag stays "Menus" so the card keeps its place among the kept cards.
try:
    _OPJ = json.load(open('tools/data/openings.json', encoding='utf-8'))
except (OSError, ValueError):
    _OPJ = None
if _gaps:
    g = _gaps[0]
    gc = g['course'].lower()
    cn = AU.get('cn', {}).get(g['course'], AU['n'])
    off = 100 - g['menus']
    if _OPJ and gc == 'dessert':
        cards.append(card(2, 'Menus', 'Dessert is the course nobody owns',
            f'Guests name a venue for {pct(_OPJ["starter_tie"])} of dream starters but only {pct(_OPJ["dessert_tie"])} of desserts. '
            f'{_OPJ["no_dessert"]} of the {_OPJ["menus"]} menus we read had no dessert list we could find online, and {g["l"].lower()}, the dessert guests name most ({pct(g["demand"])}), '
            f'is missing from {pct(off)} of the {cn} that do.',
            f'Make one dessert famous: name it, photograph it and put it on the online menu. Start with {g["l"].lower()} if it is not there.',
            '/analysis/openings#dessert', 'Where the openings are',
            viz=mini([('Starters', _OPJ['starter_tie'], 'then')] + ([('Mains', _OPJ['main_tie'], 'then')] if _OPJ.get('main_tie') else []) + [('Desserts', _OPJ['dessert_tie'], 'now')],
                     'Share of dream dishes where the guest names a venue')))
    else:
        lead = 'Foodies&rsquo; favourite'
        cards.append(card(2, 'Menus', f'{lead} {gc} is missing from {round(off / 25) and ["", "1 in 4", "half of", "3 in 4", "almost all"][min(4, round(off / 25))] or pct(off)} menus',
            f'{g["l"]} is the {gc} guests name most ({pct(g["demand"])} of answers). We read {cn} {gc} menus from the venues guests rate highest: {pct(off)} leave it off.',
            f'If {g["l"].lower()} is not on your list, trial it as a special this month.',
            '/analysis/demand#th-audit', 'What guests want against what menus list'))

# 3. Guests and the guides: agree at the top, then part ways
cr = AD.get('critics', {})
t10, all_ = cr.get('tops', {}).get('10'), cr.get('tops', {}).get(str(cr.get('venues')))
if t10 and all_:
    none_pct = 100 * (all_['n'] - all_['any']) / all_['n']
    cards.append(card(3, 'Venues', f'The guides know the top 10. Foodies know the other {all_["n"] - all_["any"]:,}',
        f'Foodies and critics agree on the very best: {t10["any"]} of the 10 most-named venues hold a guide award or a place on a respected list. '
        f'Below that, they part ways: {pct(none_pct)} of the {cr["venues"]:,} places guests name are in no guide, award or list at all. That is where the next big names are.',
        'Guides tell you who has arrived. Our venue map shows who guests rate before the guides catch up.',
        '/analysis/cities#critics', 'Guests and the guides'))

# 4. Who you ask changes the menu: chefs and industry against creators
grp = {x['g']: dict(x['top_groups']) for x in PD.get('groups', [])}
ind, cre = grp.get('Industry', {}), grp.get('Creators', {})
FS = 'Fish and shellfish (all)'
if ind.get(FS) and cre.get('Potatoes and fries'):
    cards.append(card(4, 'Who orders what', 'Chefs dream of fish and shellfish. Creators dream of chips',
        f'Fish and shellfish together are {pct(ind[FS])} of what hospitality professionals choose, against {pct(cre.get(FS, 0))} for food creators, '
        f'who rate potatoes and fries ({pct(cre["Potatoes and fries"])}) as highly as fish and shellfish. The people who cook and the people who post want different plates.',
        'Write the menu for your guests, and the specials board for the people who will photograph it.',
        '/analysis/demand', 'What guests want, by who they are'))

# 5. The great debates
db = SC.get('debates', {})
cc, pn = db.get('coke'), db.get('pineapple')
if cc and pn:
    ib, co = 100 * cc['c']['Irn Bru'] / cc['n'], 100 * cc['c']['Coca Cola'] / cc['n']
    yes = 100 * pn['c']['Yes'] / pn['n']
    tie = abs(yes - 50) < 2
    cards.append(card(5, 'The debates', f'Irn Bru beats Coke. Pineapple on pizza is {"a dead heat" if tie else ("a yes" if yes > 50 else "a no")}',
        f'Asked to choose, {pct(ib)} pick Irn Bru and {pct(co)} Coca-Cola. Pineapple on pizza splits the room: {pct(yes)} yes, {pct(100 - yes)} no, from {pn["n"]:,} answers.',
        'Stock Irn Bru beside Coke. On pineapple, let the guest decide.',
        '/eat#fun', 'Every debate'))

# 5 Dec 2026 (Gordon: update the insights after the category audit and add the Christmas story poll). Three new cards,
# all computed at build time: soup as a riser once every soup counts as one dish, pasta as the second main once every
# shape counts as one dish, and turkey (the follower poll beside the interview archive). The venues-and-guides,
# who-orders-what and debates cards move off the home page; they stay on /analysis/cities, /analysis/demand and /eat#fun.
def _it(k, l):
    return next((x for x in (PD['trends'][k].get('all') or PD['trends'][k]['cats']) if (x.get('l') or x['c']) == l), None)
_new = []
_soup = _it('s', 'Soup')
if _soup and _soup.get('sig') and _soup['move'] > 0:
    _sp = sorted(PD['trends']['s']['parts'].get('Soup (other)', []), key=lambda x: -x['n'])
    _named = [(x.get('l') or x['c']) for x in _sp if 'other' not in (x.get('l') or x['c']).lower()]
    # 10 Dec 2026 (Gordon: soup showed 6.5% in some places and 7.6% in others). Two measures, always labelled:
    # the share of all starter answers (pct) and the share in each period (early, late). Ranks and the scallops
    # comparison use the same measure as the soup figure they sit beside.
    _cats_s = PD['trends']['s']['cats']
    _rank = 1 + sum(1 for x in _cats_s if x['n'] > _soup['n'])
    _lead = max((x for x in _cats_s if x is not _soup and (x.get('l') or x['c']) != 'Soup'), key=lambda x: x['n'])
    _rank_l = 1 + sum(1 for x in _cats_s if (x.get('late') or 0) > _soup['late'])
    _lead_l = max((x for x in _cats_s if (x.get('l') or x['c']) != 'Soup'), key=lambda x: x.get('late') or 0)
    _ll = (_lead_l.get('l') or _lead_l['c'])
    _sh = _soup.get('share') or []
    _q = PD['trends']['s']['q']
    _low = _q[_sh.index(min(v for v in _sh if v is not None))] if _sh else ''
    _new.append(('Starters', f'Soup has more than doubled as a dream starter' if _soup['late'] >= 2 * _soup['early'] else 'Soup has nearly doubled as a dream starter' if _soup['late'] >= 1.8 * _soup['early'] else 'Soup is the starter on the rise',
        f'Counted as one dish, soup went from {pct(_soup["early"])} of dream starters in {_EARLY} to {pct(_soup["late"])} {_LATE}, a move beyond chance with the respondent mix held constant. '
        + (f'Since April it is the most-named starter, ahead of {_ll.lower()} ({pct(_lead_l["late"])}). ' if _rank_l == 1
           else f'Since April it is number {_rank_l}, behind {_ll.lower()} ({pct(_lead_l["late"])}). ')
        + f'Across all {PD.get("n_all", 0):,} interviews soup is {pct(_soup["pct"])} of starters, '
        + (f'level with {(_lead.get("l") or _lead["c"]).lower()} at the top' if _rank == 1 and _lead['n'] == _soup['n'] else f'number {_rank}')
        + (f' behind {(_lead.get("l") or _lead["c"]).lower()} ({pct(_lead["pct"])})' if _rank > 1 else '') + '. '
        f'It was hidden while every soup was counted on its own: {_named[0]} leads, then {_named[1].lower()} and {_named[2]}.'
        + (' It is not just a winter dish: last October to December it was at its lowest.' if _low == '2025-Q4' else ''),
        'Put a proper soup on the starter list all year, not only in winter, and make it a named soup (French onion, Cullen skink) rather than &ldquo;soup of the day&rdquo;.',
        '/trends/soup', 'The soup page',
        mini([(f'{_EARLY[0].upper()}{_EARLY[1:]}', _soup['early'], 'then'), (f'{_LATE[0].upper()}{_LATE[1:]}', _soup['late'], 'now')]
             + [(f'{_ll} {_LATE}, for scale', _lead_l['late'], 'ext')], 'Soup as a share of dream starters')))
_pasta = _it('m', 'Pasta')
if _pasta:
    _pp = sorted(PD['trends']['m']['parts'].get('Pasta (other)', []), key=lambda x: -x['n'])
    _named = [x for x in _pp if 'not named' not in (x.get('l') or x['c']).lower()]
    _nood = _it('m', 'Noodles and ramen')
    _rank = 1 + sum(1 for x in PD['trends']['m']['cats'] if x['n'] > _pasta['n'])
    _new.append(('Mains', 'Pasta is the second most-wanted main, once you count it as one dish',
        f'No single pasta dish passes {_named[0]["n"]} answers ({(_named[0].get("l") or _named[0]["c"]).lower()} leads), so pasta looked small. Counted together it is '
        f'{pct(_pasta["pct"])} of dream mains, number {_rank} behind steak.' + (f' Noodles and ramen, counted the same way, come third at {pct(_nood["pct"])}, ahead of curry and pizza.' if _nood else ''),
        f'Judge pasta and noodles as a category, not shape by shape. One well-made pasta and one noodle bowl cover about {one_in(_pasta["pct"] + (_nood["pct"] if _nood else 0))} dream mains.',
        '/trends/pasta', 'The pasta page',
        mini([((x.get('l') or x['c']), x['pct'], 'now' if x is _pasta else 'then') for x in sorted(PD['trends']['m']['cats'], key=lambda x: -x['n'])[:4]], 'Share of dream mains, top four dishes')))
try:
    _poll = next(x for x in json.load(open('tools/data/follower-polls.json', encoding='utf-8'))['polls'] if x['id'] == 'turkey-2026')
except (OSError, StopIteration):
    _poll = None
if _poll:
    _tk = dict(_poll['answers'])['Turkey']
    _mains = PD['trends']['m']
    _tn = sum(x['n'] for x in (_mains.get('all') or []) if 'turkey' in (x.get('l') or x['c']).lower())
    _new.append(('Christmas', f'{_tk}% of our followers plan turkey for Christmas. None dream of it',
        f'In a quick, self-selected story poll of {_poll["n"]:,} Dream Menu followers, {_tk}% plan turkey for Christmas dinner, more than the 52% of UK shoppers IGD found in 2025. '
        + (f'Yet not one of {_mains["n"]:,} dream mains names turkey.' if not _tn else f'Yet only {_tn} of {_mains["n"]:,} dream mains name turkey.') + ' Turkey is the dinner at home, not the one people go out for.',
        'On festive menus, offer turkey as one choice, not the whole menu: put steak, pasta and fish beside it and make the trimmings the star.',
        '/case-studies/festive#turkey', 'The festive report',
        mini([('Plan turkey at home (poll)', float(_tk), 'ext'), ('UK shoppers, IGD 2025', 52.0, 'ext'), ('Dream mains that are turkey', 100 * _tn / _mains['n'], 'now')],
             f'Follower poll of {_poll["n"]:,} against {_mains["n"]:,} dream mains')))

def _lead_topic(i):
    """Name the topic when the Dream Menu sentence does not (5 Dec 2026: the matcha card never said 'matcha')."""
    t = i['dm']['text']
    if i['topic'].split()[0].lower() in t.lower():
        return t
    return f"{i['topic']} is {t[0].lower()}{t[1:]}"
# 6. Outside check: one place where foodies and the market disagree
dif = [i for i in B['items'] if i['verdict'] == 'differs' and i.get('kind') == 'direction']
if dif:
    i = dif[0]
    cards.append(card('', 'Outside check', 'The trend foodies most want gone is still growing' if i['id'] == 'matcha' else e(i['topic']),
        f'{e(_lead_topic(i))}. {e(i["ext"]["who"])} ({e(i["ext"]["date"])}) reports the opposite: {e(i["ext"]["text"][0].lower() + i["ext"]["text"][1:])}.',
        e(i['read'].split('. ', 1)[1] if '. ' in i['read'] else i['read']),
        '/analysis/trust', 'Every outside benchmark', ' hf-ext'))

# order: the new insights first, then drinks and menus; the grey outside check stays last
_keep = [c_ for c_ in cards if any(f'hf-tag">{t_}<' in c_ for t_ in ('Drinks', 'Menus')) or 'hf-ext' in c_]
_built = [card(0, t_, h_, b_, d_, l_, lb_, viz=v_) for t_, h_, b_, d_, l_, lb_, v_ in _new]
_ext = [c_ for c_ in _keep if 'hf-ext' in c_]
cards = _built + [c_ for c_ in _keep if 'hf-ext' not in c_] + _ext
_n = iter(range(1, 20))
cards = [re.sub(r'<div class="hf-n">[^<]*</div>', (lambda m_: f'<div class="hf-n">{next(_n)}</div>') if 'hf-ext' not in c_ else (lambda m_: m_.group(0)), c_, count=1) for c_ in cards]

last = T['meta']['last']
from datetime import date
d = date.fromisoformat(last)
when = f'{d.day} {d.strftime("%B %Y")}'
section = (
    '<section class="h-sec" id="now"><div class="wrap">\n'
    '  <div class="h-head"><div class="eyebrow">This quarter</div><h2>What <em>{:,} foodies</em> just told us</h2>\n'.format(N_ALL) +
    f'  <p class="lede">{["", "One thing", "Two things", "Three things", "Four things", "Five things", "Six things", "Seven things"][min(7, len(cards))]} the data says right now, from {N_ALL:,} interviews to {when}, plus one quick poll of our followers. Changes are tested against chance, not just counted; '
    'the grey card is an outside source, kept apart as a challenge to our own data. Each ends with what to do about it.</p></div>\n'
    f'  <div class="hf-grid hf-three">{"".join(cards)}</div>\n'
    f'  <p class="hf-bench"><span aria-hidden="true">&#10003;</span> {benchlib.headline()}. <a href="/analysis/trust#compare">See every comparison</a></p>\n'
    '  <p class="hf-foot"><a class="btn gold" href="/analysis/demand">See all the findings</a> <a class="hf-link" href="/report#library">All reports</a></p>\n'
    '</div></section>\n')
METHOD_NOTE = (f'<p class="method">Source: {N_ALL:,} Dream Menu interviews, 1 September 2025 to {when}. Dish categories were made more specific on 24 October 2026: '
               'each answer is now coded to the dish itself (scallops, tiramisu, skinny fries) rather than a broad group such as seafood or ice cream. '
               'Shares are of answers coded to a category; answers coded as Other are left out. Qualitative fieldwork, not a statistically representative survey. '
               '<a href="/how-it-works">How it works</a>.</p>')

fn = 'index.html'
s = open(fn, encoding='utf-8').read()
head, rest = s.split('<section class="h-hero">', 1)
rest = '<section class="h-hero">' + rest
# split off sections up to the signup block
end = rest.index('<!--signup-->') if '<!--signup-->' in rest else rest.index('<section class="su">')
body, tail = rest[:end], rest[end:]
secs = {}
for m in re.finditer(r'<section class="([^"]+)"(?: id="([^"]+)")?[^>]*>.*?</section>\n*', body, re.S):
    key = m.group(2) or m.group(1)
    secs[key] = m.group(0).rstrip('\n') + '\n\n'
gap = re.sub(r'<section class="[^"]+".*?</section>\n*', '', body, flags=re.S).strip()
if gap:
    raise SystemExit(f'unexpected content between home sections: {gap[:200]}')
secs['now'] = section + '\n'
_DM = load('dm-data.js')
secs['try'] = ('<section class="h-sec alt" id="try"><div class="wrap">\n'
    '  <div class="h-head"><div class="eyebrow">Try it yourself</div><h2>Put the data <em>to work</em></h2></div>\n'
    '  <div class="hf-grid hf-three">'
    '<article class="hf-card"><div class="hf-tag">For food lovers</div><h3>Build your dream menu</h3><p>Pick six courses, see what share of guests agree and which city you eat like. Share the result.</p><a class="hf-more" href="/my-dream-menu">Build mine &rarr;</a></article>'
    f'<article class="hf-card hf-map"><a class="hf-pic" href="/map" tabindex="-1" aria-hidden="true"><img src="/map-card.webp" alt="" width="640" height="431" loading="lazy"></a><div class="hf-tag">For a night out</div><h3>The venue map</h3><p>{_DM["meta"]["pinned"]:,} places guests have named, plus award winners, with city and neighbourhood guides from Glasgow to London. No critics, no paid placements.</p><a class="hf-more" href="/map">Open the map &rarr;</a> <a class="hf-more hf-2" href="/cities">City guides &rarr;</a></article>'
    '<article class="hf-card"><div class="hf-tag">For venues</div><h3>Check my menu</h3><p>Tick the dishes you serve and see how much of what guests want you cover, the staples you are missing and the biggest gaps.</p><a class="hf-more" href="/menu-check">Check mine &rarr;</a></article>'
    '</div>\n</div></section>\n\n')
secs['pick'] = ('<section class="h-sec" id="pick"><div class="wrap">\n'
    '  <div class="h-head"><div class="eyebrow">Find what matters to you</div><h2>What are you <em>interested in?</em></h2></div>\n'
    '  <div data-interest="home"></div>\n</div></section>\n\n')
# In their own words: three guest answers, anonymous (tools/data/home-quotes.json). Added 16 Nov 2026 (audit):
# the headline promises foodies speaking for themselves, so the page should let them.
_VI = {v['i']: v for v in _DM['venues']}
_CN = {'s': 'starter', 'm': 'main', 'd': 'side', 'p': 'dessert', 'k': 'soft drink', 'a': 'drink'}
_qs = []
for q in json.load(open('tools/data/home-quotes.json', encoding='utf-8'))['quotes']:
    v = _VI.get(q['venue'])
    if not v:
        continue
    own = sorted([t for c, t in v.get('q') or [] if c == q['course']], key=len)
    if not own:
        continue
    slug = re.sub(r'-x$', '', v['i'])
    where = f'<a href="/venue/{slug}">{e(v["n"])}</a>' if os.path.exists(f'venue/{slug}.html') else e(v['n'])
    _qs.append(f'<figure class="hq"><blockquote>&ldquo;{e(own[-1])}&rdquo;</blockquote>'
               f'<figcaption>A guest&rsquo;s dream {_CN.get(q["course"], "dish")} &middot; {where}, {e(v["c"])}</figcaption></figure>')
if _qs:
    secs['voices'] = ('<section class="h-sec" id="voices"><div class="wrap">\n'
        '  <div class="h-head"><div class="eyebrow">In their own words</div><h2>What the answers <em>sound like</em></h2>\n'
        '  <p class="lede">Every figure on this site starts as an answer like these. Guests are not named unless they asked to be.</p></div>\n'
        f'  <div class="hq-grid">{"".join(_qs)}</div>\n</div></section>\n\n')

secs.pop('more', None)
for _k in ('start', 'coverage', 'map', 'places'):   # trimmed 13 Nov 2026: the menu, the tools band, the city guides and the analysis already do these jobs
    secs.pop(_k, None)

# Home (2 Dec 2026 restructure): the page tells the story in order. Hero with two doors (the trade, foodies),
# the numbers, how Dream Menu works (ask, map, read, act), the two pillars in full, this quarter's findings,
# the dish of every course and the guests' own words. The debates, guilty pleasures and bin it live on /eat.
_M = _DM['meta']
_step = lambda n, t, b, links: (f'<li class="hw-step"><span class="hw-n">{n}</span><h3>{t}</h3><p>{b}</p><p class="hw-links">'
                                + ' '.join(f'<a href="{u}">{l} &rarr;</a>' for u, l in links) + '</p></li>')
secs['how'] = ('<section class="h-sec" id="how"><div class="wrap">\n'
    '  <div class="h-head"><div class="eyebrow">How Dream Menu works</div><h2>One question, <em>asked {n} times</em></h2>\n'.format(n=f'{N_ALL:,}')
    + '  <p class="lede">Dream Menu started in Glasgow with a simple idea: ask the people who know food best what they would order, and where. '
    'Their answers become a map for foodies and an early-warning system for the trade.</p></div>\n'
    '  <ol class="hw-steps">'
    + _step(1, 'We ask', 'Chefs, food creators and foodies build their dream menu: one dish per course, from places they actually go. On Instagram, in person and on the Napkin Pitch podcast.',
            [('/how-it-works', 'How it works'), ('/take-part', 'Add yours')])
    + _step(2, 'We map', f'Every place they name goes on the map: {_M["venues"]:,} venues in {_M["cities"]} cities so far, with award winners and dietary picks alongside.',
            [('/map', 'The map'), ('/cities', 'City guides')])
    + _step(3, 'We read', 'Each quarter the answers are tested against chance and checked against outside research, so a change is a real change, not noise.',
            [('/findings', 'Trends and insights'), ('/analysis/trust', 'Can we trust it?')])
    + _step(4, 'You act', 'Foodies find their next table. Venues check their menu against demand. Suppliers and sponsors get a quarterly briefing.',
            [('/menu-check', 'Check my menu'), ('/for-business', 'Work with us')])
    + '</ol>\n</div></section>\n\n')
_li = lambda u, t, d='': f'<li><a href="{u}"><b>{t}</b>' + (f'<span>{d}</span>' if d else '') + '</a></li>'
secs['paths'] = ('<section class="h-sec alt" id="paths"><div class="wrap">\n'
    '  <div class="h-head"><div class="eyebrow">Two ways in</div><h2>Hungry, or <em>in the business?</em></h2>\n'
    '  <p class="lede">The same answers, read two ways. Pick the one that fits, or both.</p></div>\n'
    '  <div class="hp-grid">'
    '<article class="hp hp-trade"><div class="hp-tag">For the hospitality trade</div><h3>The analysis</h3>'
    '<p>What guests want, what is moving, how cities differ and what to do about it. Free to read; partners also see the charts.</p><ul>'
    + _li('/analysis/menus', 'What is on the menu', 'Published menus against what guests want')
    + _li('/analysis/prices', 'Prices', 'The price band of every dish guests want, and a price check')
    + _li('/analysis/ingredients', 'Ingredients', 'What the dishes guests want are made of, and the kit and ranges behind them')
    + _li('/analysis/demand', 'Demand by course', 'What guests order on every course, and the gaps on menus')
    + _li('/analysis/change', 'Rising and falling dishes', 'What is moving, tested against chance')
    + _li('/analysis/cities', 'City by city differences', 'What each city orders more, and guests against the critics')
    + _li('/trends', 'Dish-by-dish trends', 'A page for every dish and drink')
    + _li('/forecasts', 'Forecasts to 2031', 'Dish projections, Glasgow and Edinburgh to 2030, the next wave')
    + _li('/analysis/trust', 'Benchmarks: can we trust it?', 'Checked against polls, menu trackers and sales')
    + _li('/case-studies', 'Reports and the Insight Series', 'Dated editions to read and share')
    + _li('/quarterly#partner', 'State of the Menu, for partners', 'Buying calls, dish scores and venues to call')
    + '</ul><a class="btn gold" href="/findings">Start here</a></article>'
    '<article class="hp hp-food"><a class="hp-pic" href="/map" tabindex="-1" aria-hidden="true"><img src="/map-card.webp" alt="" width="640" height="431" loading="lazy"></a>'
    '<div class="hp-tag">For foodies</div><h3>Where to eat</h3>'
    '<p>The places people actually go back to, chosen by foodies, not critics or advertisers.</p><ul>'
    + _li('/map', 'The venue map', 'Filter by dish, course or diet')
    + _li('/cities', 'City and neighbourhood guides', 'Glasgow, Edinburgh, London and more')
    + _li('/rankings', 'Rankings', 'Who does the best steak, tiramisu or negroni')
    + _li('/eat#fun', 'Debates and guilty pleasures', 'Irn-Bru or Coke? Pineapple on pizza?')
    + _li('/my-dream-menu', 'Build your dream menu', 'See who agrees and which city you eat like')
    + '</ul><a class="btn dark" href="/eat">Start here</a></article>'
    '</div>\n</div></section>\n\n')
# 8 Dec 2026 (Gordon: make the analysis the core of the website): the questions, each with its answer, straight after the
# hero. Answers are the headline of each analysis page as built this run, so they stay current.
def _ans(slug):
    try:
        t = open(f'analysis/{slug}.html', encoding='utf-8').read()
    except FileNotFoundError:
        return ''
    m = re.search(r'<h2 class="iv-title"[^>]*>(.*?)</h2>', t, re.S) or re.search(r'<h1>(.*?)</h1>', t, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).replace('&nbsp;', ' ').strip() if m else ''
try:
    _MS = json.load(open('tools/data/menus-summary.json', encoding='utf-8'))
except FileNotFoundError:
    _MS = None
_Q = [('demand', 'What do guests want?'), ('change', 'What is changing?'), ('cities', 'Where does it differ?'), ('openings', 'Where are the openings?')]
_mcard = ''
if _MS:
    _tg = _MS.get('top_gap') or {}
    _mans = (f'{_MS["n"]} menus read line by line: {_MS["gaps"]} dishes guests want that few menus list'
             + (f', led by {_tg["l"].lower()} ({_tg["d"]:.1f}% of guests, {_tg["m"]:.1f}% of menus)' if _tg else '') + '.')
    _mcard = (f'<a class="an-q an-q-menus" href="/analysis/menus"><span class="an-n">New</span><b>What is on the menu?</b><em>{_mans}</em><span class="an-go">Demand against supply &rarr;</span></a>')
secs['analysis'] = ('<section class="h-sec" id="analysis"><div class="wrap">\n'
    f'  <div class="h-head"><div class="eyebrow">The analysis</div><h2>What {N_ALL:,} guests want, <em>against what menus serve</em></h2>\n'
    '  <p class="lede">Every answer is tested against chance, set beside published menus and checked against outside research. Start with any question.</p></div>\n'
    '  <div class="an-qs">' + _mcard
    + ''.join(f'<a class="an-q" href="/analysis/{sl}"><span class="an-n">{i}</span><b>{q}</b><em>{_ans(sl)}</em><span class="an-go">Read the analysis &rarr;</span></a>' for i, (sl, q) in enumerate(_Q, 1))
    + f'<a class="an-q" href="/analysis/trust"><span class="an-n">5</span><b>Can we trust it?</b><em>{_ans("trust")}</em><span class="an-go">The benchmarks &rarr;</span></a>'
    + '</div>\n  <p class="an-more"><a href="/forecasts">Forecasts to 2031</a> · <a href="/trends">Every dish</a> · <a href="/case-studies">Reports</a> · <a href="/quarterly">State of the Menu</a></p>\n</div></section>\n\n')
for _k in ('pick', 'try', 'mood', 'rising', 'doors', 'debates'):
    secs.pop(_k, None)
order = ['h-hero', 'h-stats', 'analysis', 'now', 'paths', 'how', 'courses', 'voices']
missing = [k for k in secs if k not in order]
if missing:
    raise SystemExit(f'home sections not in the order list: {missing}')
if 'mood' in secs:
    secs['mood'] = re.sub(r'<p class="method">Source:.*?</p>\n?', '', secs['mood'], flags=re.S)
    secs['mood'] = re.sub(r'(</div></section>\n*)$', lambda m: METHOD_NOTE + '\n' + m.group(1), secs['mood'].rstrip('\n') + '\n', count=1) + '\n'
body = ''.join(secs[k] for k in order if k in secs)
s = head + body + tail
if '/interest.js' not in s:
    s = s.replace('</body>', '<script src="/interest.js" defer></script>\n</body>', 1)

# hero card: a teaser for the course section, not a second copy of it
s = re.sub(r'\s*<a class="mlink"[^>]*>.*?</a>', '', s)
s = s.replace('<div class="mf">Share of answers for each course</div>',
              '<div class="mf">Share of answers for each course</div><a class="mlink" href="#courses">The top five in every course &rarr;</a>', 1)
# 8 Dec 2026 (Gordon: less about Dunns, more about the industry and partners): no sponsor line in the hero
s = re.sub(r'\s*<p class="h-sponsor">.*?</p>', '', s)

# hero: two doors, one per pillar, then a dish search (2 Dec 2026)
s = re.sub(r'\s*<form class="h-search".*?</form>', '', s, flags=re.S)
s = re.sub(r'<div class="h-ctas">.*?</div>',
           '<div class="h-ctas"><a class="btn gold" href="#analysis">The analysis</a><a class="btn ghost" href="/eat">Where to eat</a></div>', s, count=1, flags=re.S)
s = s.replace('<a class="btn ghost" href="/eat">Where to eat</a></div>',
              '<a class="btn ghost" href="/eat">Where to eat</a></div>'
              '<form class="h-search" role="search" action="/trends"><label for="hSearch">Look up any dish</label>'
              '<div><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
              '<input id="hSearch" type="search" data-search-input placeholder="Scallops, tiramisu, whisky&hellip;" autocomplete="off"></div></form>', 1)
s = s.replace('href="#map"', 'href="/map"').replace('href="#start"', 'href="#paths"').replace('href="#try"', 'href="#paths"').replace('href="#pick"', 'href="#paths"').replace('href="#doors"', 'href="#paths"').replace('href="#coverage"', 'href="/cities"')
# comfort lists are shares of all interviews
s = s.replace('<p class="sub">The comfort food guests admit to</p>', f'<p class="sub">Comfort food guests admit to, as a share of all interviews</p>')
s = s.replace('<p class="sub">Food trends guests would happily see disappear</p>', f'<p class="sub">Trends guests would happily see go, as a share of all interviews</p>')
open(fn, 'w', encoding='utf-8').write(s)

# styles, kept in one marked block so reruns replace it
css_fn = 'brand.css'
css = open(css_fn, encoding='utf-8').read()
block = """/* home-find */
.an-qs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px;margin-top:22px}
.an-q{display:flex;flex-direction:column;gap:6px;background:var(--card);border:1px solid var(--rule);border-top:4px solid var(--navy);border-radius:10px;padding:18px;text-decoration:none;color:var(--ink);transition:transform .15s,box-shadow .15s}
.an-q:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(0,0,0,.08)}
.an-q b{font-size:20px;line-height:1.2}.an-q em{font-style:normal;font-size:15px;line-height:1.5;color:var(--ink)}
.an-q .an-n{font:700 12px/1 inherit;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.an-q .an-go{margin-top:auto;padding-top:6px;font-weight:700;font-size:14px;color:var(--navy)}
.an-q-menus{border-top-color:var(--gold);background:var(--hl,#fff6cf)}
.an-more{margin:16px 0 0;font-size:15px}
.hf-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:22px}
.hf-card{background:var(--card);border:1px solid var(--rule);border-top:4px solid var(--navy);border-radius:10px;padding:18px 18px 16px;display:flex;flex-direction:column}
.hf-card.hf-ext{border-top-color:var(--rule-strong);background:var(--panel)}
.hf-n{font:700 13px/1 inherit;color:var(--muted)}
.hf-n:empty{display:none}
.hf-tag{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:6px 0 8px}
.hf-card h3{font-size:19px;line-height:1.25;margin:0 0 8px}
.hf-card p{font-size:15px;line-height:1.5;margin:0 0 10px;color:var(--ink)}
.hf-do{border-left:3px solid var(--gold);padding-left:10px}
.hf-do b{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:2px}
.hf-more{margin-top:auto;font-size:14px;font-weight:600}
.hf-three{grid-template-columns:repeat(3,1fr)}
@media (max-width:1000px){.hf-three{grid-template-columns:1fr}}
.hf-foot{margin-top:20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
@media (max-width:1000px){.hf-grid{grid-template-columns:repeat(2,1fr)}}
@media (max-width:620px){.hf-grid{grid-template-columns:1fr}}
/* home story and two pillars (2 Dec 2026) */
.hw-steps{list-style:none;margin:8px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:16px;counter-reset:none}
@media (max-width:1000px){.hw-steps{grid-template-columns:repeat(2,1fr)}}
@media (max-width:620px){.hw-steps{grid-template-columns:1fr}}
.hw-step{border-top:3px solid var(--ink);padding-top:14px}
.hw-n{display:inline-flex;width:34px;height:34px;border-radius:50%;background:var(--gold);color:#0b0b0b;font:800 17px/1 var(--display);align-items:center;justify-content:center}
.hw-step h3{font-size:21px;margin:12px 0 6px}
.hw-step p{font-size:15px;line-height:1.5;margin:0 0 8px}
.hw-links{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:14px;font-weight:700}
.hp-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
@media (max-width:900px){.hp-grid{grid-template-columns:1fr}}
.hp{border-radius:14px;padding:26px;display:flex;flex-direction:column;align-items:flex-start}
.hp-trade{background:var(--navy-band,#1c2152);color:#f4f3ee}
.hp-trade a{color:#fff}
.hp-food{background:var(--card);border:1px solid var(--rule)}
.hp-tag{font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.75;margin-bottom:6px}
.h-sec .hp h3,.hp h3{font:800 30px/1.05 var(--display);text-transform:uppercase;margin:0 0 10px;color:inherit}
.hp p{margin:0 0 14px;font-size:16px;line-height:1.5}
.hp ul{list-style:none;margin:0 0 20px;padding:0;width:100%}
.hp li a{display:block;padding:10px 0;border-bottom:1px solid rgba(127,127,127,.3);text-decoration:none}
.hp li b{display:block;font-size:16px}
.hp li span{display:block;font-size:14px;opacity:.75}
.hp li a:hover b{text-decoration:underline}
.hp .btn{margin-top:auto}
.hp-pic{display:block;width:100%;border-radius:10px;overflow:hidden;margin-bottom:16px}
.hp-pic img{display:block;width:100%;height:150px;object-fit:cover}
/* /home-find */
"""
css = re.sub(r'/\* home-find \*/.*?/\* /home-find \*/\n', '', css, flags=re.S) + block
open(css_fn, 'w', encoding='utf-8').write(css)
print('home: ' + ', '.join(k for k in order if k in secs), f'| {len(cards)} finding cards')
