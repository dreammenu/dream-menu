import sys
#!/usr/bin/env python3
"""Builds the public venue and dish pages from the site's data files.

  /venue/<slug>      one page per venue guests have named at least twice (venue/<slug>.html)
  /trends            the dish index, course by course (trends.html)
  /trends/<slug>     one page per tracked dish (trends/<slug>.html)
  /badge             the "Named on Dream Menu" badge for venues (badge.html, badge.svg)

Public pages carry headline figures only (shares, counts, ranks, where each market over-indexes).
Quarterly movement and trend scores stay in the partner briefing (Heads of Terms 3.3 and 3.4): the figures are
written to partner/dish-moves.js (behind sign-in) and /dish-move.js fills the "Is it rising?" card on each
dish page only when that file loads, i.e. for signed-in partners.
Also rewrites the venue, trend and badge entries in sitemap.xml.

Run after refresh_static.py:  python3 tools/build_venue_pages.py && python3 tools/build_nav.py
"""
TRANSIT_WORDS = {"London": "Tube and tram lines", "Manchester": "Metrolink lines", "Glasgow": "the Subway", "Edinburgh": "the tram line"}
import math
import datetime as dt, glob, html, json, os, re
import benchlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


P, D, C, L = load('partner-data.js', 'DM_PARTNER'), load('dm-data.js', 'DM'), load('dm-cat.js', 'DMC'), load('dm-labels.js', 'DML')
SITE = 'https://www.dream-menu.com'
E = lambda x: html.escape(str(x), quote=True)
fmt = lambda n: f'{n:,}'
lab = lambda c: (L.get(c) or [c])[0]
grp = lambda c: (L.get(c) or [c, ''])[1] if len(L.get(c) or []) > 1 else ''
LAST = dt.date.fromisoformat(P['last'])
LAST_H = LAST.strftime('%-d %B %Y')
MIN_MENTIONS = D['meta']['thresholds'].get('min_public_mentions', 2)
COURSE = {'s': 'Starter', 'm': 'Main', 'd': 'Side', 'p': 'Dessert', 'k': 'Soft drink', 'a': 'Alcoholic drink', 'h': 'Hidden gem or next stop'}


def slugify(s):
    s = re.sub(r'[̀-ͯ]', '', __import__('unicodedata').normalize('NFKD', str(s)).lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


VENUES = D['venues']
VIDX = {v['i']: n for n, v in enumerate(VENUES)}
# Records the venue audit marked "Not a venue" (a generic description, a person, a caption), e.g. a guest who typed
# "Coffee (non-cocktail)" in the venue box. They stay in the data so positions line up, but are never listed (4 Dec 2026).
# Plus dish labels that landed in the venue box (the guest's own answer names no venue): checked by hand 4 Dec 2026.
NOT_VENUE = {'eton-mess-glasgow', 'sweet-salty-snacks-crisps-x', 'matcha-edinburgh'}
for _f in glob.glob('tools/data/venue-mention-fixes-*.json'):
    NOT_VENUE.update(json.load(open(_f, encoding='utf-8')).get('not_venues', []))
for _f in glob.glob('tools/data/diet/*.json'):
    _d = json.load(open(_f, encoding='utf-8'))
    for _x in (_d if isinstance(_d, list) else []):
        if isinstance(_x, dict) and str(_x.get('note') or '').startswith('Not a venue'):
            NOT_VENUE.add(_x['i'])
vslug = lambda v: re.sub(r'-x$', '', v['i'])
PUBLIC_V = [v for v in VENUES if v['i'] not in NOT_VENUE and (v.get('m') or 0) >= MIN_MENTIONS and v['c'] and v.get('y') != 'area']
HAS_PAGE = {v['i'] for v in PUBLIC_V}
place = lambda v: ', '.join(x for x in [v.get('tw') or v['c'], v['c'] if v.get('tw') and v['tw'] != v['c'] else '', '' if v['co'] == 'United Kingdom' else v['co']] if x)

# market sets shared with the home page
GLA, EDI = ('Glasgow', 'United Kingdom'), ('Edinburgh', 'United Kingdom')
MARKETS = [
    ('Glasgow', lambda v: (v['c'], v['co']) == GLA),
    ('Edinburgh', lambda v: (v['c'], v['co']) == EDI),
    ('Rest of Scotland', lambda v: v['na'] == 'Scotland' and (v['c'], v['co']) not in (GLA, EDI)),
    ('Rest of UK', lambda v: bool(v['c']) and v['co'] == 'United Kingdom' and v['na'] in ('England', 'Wales', 'Northern Ireland')),
    ('Outside the UK', lambda v: bool(v['c'] and v['co']) and v['co'] != 'United Kingdom'),
]
MK_CNT, MK_TOT = {}, {}
for name, pred in MARKETS:
    cnt = {}
    for n, v in enumerate(VENUES):
        if pred(v):
            for ci, k in C['v'].get(str(n)) or []:
                cnt[ci] = cnt.get(ci, 0) + k
    MK_CNT[name], MK_TOT[name] = cnt, sum(cnt.values()) or 1
W_CNT = {}
for n in range(len(VENUES)):
    for ci, k in C['v'].get(str(n)) or []:
        W_CNT[ci] = W_CNT.get(ci, 0) + k
W_TOT = sum(W_CNT.values())
CI = {c: i for i, c in enumerate(C['c'])}
sys.path.insert(0, 'tools/data')
sys.path.insert(0, 'tools')
from category_recodes_2026_11_26 import FAMILY as _FAM, MERGE as _MRG, DRINK_FAMILY as _DFAM
FAM_MEMBERS = {}
for _fam in list(_FAM.values()) + list(_DFAM.values()):
    for _src, _dst in _fam.items():
        FAM_MEMBERS.setdefault(_dst, {_dst}).add(_src)
for (_k, _src), _dst in _MRG.items():
    FAM_MEMBERS.setdefault(_dst, {_dst}).add(_src)
# 9 Dec 2026: one published dish can sit on several codes that LABEL2 names alike (skinny fries and chips are both
# "Chips and fries"; gyoza/wontons and dim sum are both "Dumplings and dim sum"). The venue lists only read the family's
# own codes, so 66 fries mentions, the chicken tenders and the wonton venues never reached a dish page. Count them all.
from category_recodes_2026_11_26 import LABEL2 as _L2
try:
    from category_recodes_2026_11_26 import LABEL as _L1
except ImportError:
    _L1 = {}
_up = {}
for _fam in list(_FAM.values()) + list(_DFAM.values()):
    _up.update(_fam)
_up.update({_src: _dst for (_k, _src), _dst in _MRG.items()})
def _pub(c):
    for _ in range(5):
        c2 = _up.get(c, c)
        if c2 == c:
            break
        c = c2
    return _L2.get(c, _L1.get(c, c))
_bypub = {}
for _c in set(C['c']) | set(FAM_MEMBERS):
    _bypub.setdefault(_pub(_c), set()).add(_c)
for _pl, _codes in _bypub.items():
    if len(_codes) < 2:
        continue
    _all = set().union(*(FAM_MEMBERS.get(_c, {_c}) for _c in _codes))
    for _c in _codes:
        FAM_MEMBERS[_c] = set(_all)

# ---------------------------------------------------------------- page shell (restaurant-mot.html header and footer)
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
HEAD = HEAD.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/pages.css">', 1)


def page(path, title, desc, body, ld=None):
    h = re.sub(r'<title>[^<]*</title>', f'<title>{E(title)}</title>', HEAD)
    for prop in ('name="description"', 'property="og:description"'):
        h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + SITE + path, h)
    if ld:
        h = h.replace('</head>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>\n</head>', 1)
    fn = path.strip('/') + '.html'
    os.makedirs(os.path.dirname(fn) or '.', exist_ok=True)
    open(fn, 'w', encoding='utf-8').write(h + '<main class="pg">\n' + body + '\n</main>' + FOOT)
    return fn


def bars(items, total=None, fmtv=None):
    top = max([c for _, c, *_ in items] or [1])
    return '<ol class="pg-bars">' + ''.join(
        f'<li><span class="l">{l}</span><span class="t"><i style="width:{100 * c / top:.1f}%"></i></span><span class="v">{fmtv(c) if fmtv else c}</span></li>'
        for l, c, *_ in items) + '</ol>'


SRC = f'<p class="pg-src">Source: Dream Menu, {fmt(P["n_all"])} interviews to {LAST_H}. Qualitative fieldwork with a large base, not a representative survey. <a href="/how-it-works">How it works</a></p>'

# ---------------------------------------------------------------- dish pages
# Every dish with enough answers gets a page (26 Nov 2026): food courses carry an 'all' list next to the published top 14.
ALL = lambda T: T.get('all') or T['cats']
DISHES = {}   # slug -> dict(label, group, rows per course)
for k in P['order']:
    T = P['trends'][k]
    for rank, it in enumerate(ALL(T), 1):
        label = it.get('l') or lab(it['c'])
        s = slugify(label)
        d = DISHES.setdefault(s, dict(l=label, g=it.get('g') or grp(it['c']), c=it['c'], rows=[]))
        d['rows'].append(dict(course=T['label'], k=k, c=it['c'], pct=it['pct'], n=it['n'], base=T['n'], rank=rank, of=len(ALL(T))))
        d.setdefault('mv', []).append(dict(course=T['label'], k=k, q=T['q'], n_q=T['n_q'], low=T['low'], share=it.get('share'),
                                           early=it.get('early'), late=it.get('late'), move=it.get('move'), p=it.get('p'), sig=it.get('sig'), note=T.get('note')))
DISH_OF_CAT = {d['c']: s for s, d in DISHES.items()}
# 9 Dec 2026: a code whose published name is the dish's own name belongs to that dish too (gyoza/wontons sit under
# "Dumplings and dim sum" while the dish's own code is "Dumplings / gyoza / dim sum").
for _d in DISHES.values():
    _extra = {c for c in C['c'] if _pub(c) == _d['l']}
    if _extra - FAM_MEMBERS.get(_d['c'], {_d['c']}):
        FAM_MEMBERS[_d['c']] = FAM_MEMBERS.get(_d['c'], {_d['c']}) | _extra


def venues_for(cat, limit=8):
    # A family dish (steak, pasta, noodles, soup, margarita...) counts the venues named for every version of it (4 Dec 2026:
    # the venue lists only read the family's own code before, so a steak page missed venues named for a fillet or a ribeye).
    cis = {CI[c] for c in FAM_MEMBERS.get(cat, {cat}) if c in CI}
    if not cis:
        return []
    out = []
    for n, v in enumerate(VENUES):
        if v['i'] in NOT_VENUE:
            continue
        k = sum(k for c2, k in C['v'].get(str(n)) or [] if c2 in cis)
        if k:
            out.append((k, v))
    out.sort(key=lambda x: (-x[0], -(x[1].get('m') or 0), x[1]['n']))
    return out[:limit]


def fam_cis(cat):
    """Every dm-cat index that belongs to a dish, family members included (5 Dec 2026: the market table only read the
    family's own code, so soup, pasta and noodles showed a dash in every market)."""
    return {CI[c] for c in FAM_MEMBERS.get(cat, {cat}) if c in CI}


def cnt_of(counter, cis):
    return sum(counter.get(i, 0) for i in cis)


def vlink(v):
    return f'<a href="/venue/{vslug(v)}">{E(v["n"])}</a>' if v['i'] in HAS_PAGE else f'<a href="/map#venue-{v["i"]}">{E(v["n"])}</a>'


# ---------------------------------------------------------------- "Worth knowing" side box
# Public insights: only headline facts (shares, ranks, markets, venues, awards). No movement (Heads of Terms 3.3/3.4).
# Each rule fires only when the pattern is strong enough to be worth saying.
BIN_N = dict(P['extra']['bin'])
FATIGUE_MAP = {'Loaded / dirty fries': 'Loaded and dirty food', 'Truffle fries': 'Loaded and dirty food'}   # as tools/build_intel.py
AWD = D.get('aw') or {}
ORD = {1: 'most-chosen', 2: 'second most-chosen', 3: 'third most-chosen'}


def public_insights(d):
    out = []
    ci = CI.get(d['c'])
    best = max(d['rows'], key=lambda r: r['pct'])
    c = best['course'].lower()
    T = P['trends'][best['k']]
    me = next(x for x in ALL(T) if (x.get('l') or lab(x['c'])) == d['l'])
    fam = d['g']
    G = next((g for g in T.get('groups') or [] if g['c'] == fam), None)
    sibs = [x for x in ALL(T) if (x.get('g') or grp(x['c'])) == fam]
    if G and len(sibs) >= 2 and G['n'] >= 30:
        sh = 100 * me['n'] / G['n']
        if sh >= 40:
            out.append(('family', f'Takes <b>{round(sh)}%</b> of all {E(fam.lower())} picks in the {E(c)} course ({me["n"]} of {G["n"]}).'))
    if len(d['rows']) > 1:
        cs = ' and '.join(E(r['course'].lower()) for r in d['rows'])
        out.append(('courses', f'Guests put it on the menu as both a {cs}: {fmt(sum(r["n"] for r in d["rows"]))} picks in all.'))
    if ci is not None and W_TOT:
        _cis = fam_cis(d['c']) or {ci}
        wsh = cnt_of(W_CNT, _cis) / W_TOT
        best_mk = None
        for name, _ in MARKETS:
            n = cnt_of(MK_CNT[name], _cis)
            if wsh and MK_TOT[name] >= 50 and n >= 5:
                x = (n / MK_TOT[name]) / wsh
                # 8 Dec 2026: only a lead beyond chance (one-sided Poisson tail on the expected count, p < 0.05)
                lam = MK_TOT[name] * wsh
                tail = 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(n))
                if x >= 1.5 and tail < 0.05 and (not best_mk or x > best_mk[1]):
                    best_mk = (name, x, n)
        if best_mk:
            out.append(('market', f'{E(best_mk[0])} names it <b>{best_mk[1]:.1f}×</b> as often as all markets do ({best_mk[2]} venue mentions'
                        + (', an early signal on small numbers' if best_mk[2] < 10 else '') + ').'))
    allv = venues_for(d['c'], 10 ** 6)
    tot = sum(k for k, _ in allv)
    if tot >= 6 and allv:
        k, v = allv[0]
        if k / tot >= 0.25 and k >= 3:
            out.append(('venue', f'One address leads: <b>{E(v["n"])}</b> gets <b>{round(100 * k / tot)}%</b> of the venue mentions for it.'))
    if tot >= 10 and allv and allv[0][0] / tot < 0.15 and len(allv) >= 10:
        out.append(('spread', f'No single home: guests tie it to <b>{len(allv)}</b> different venues, none with more than {max(1, round(100 * allv[0][0] / tot))}% of them.'))
    if len(allv) >= 5:
        aw = [v for _, v in allv if v['i'] in AWD]
        if len(aw) / len(allv) >= 0.4:
            out.append(('awards', f'Critics agree: {len(aw)} of the {len(allv)} venues guests name for it hold a guide award.'))
    b = FATIGUE_MAP.get(d['c'])
    if b and BIN_N.get(b):
        out.append(('bin', f'Divisive: {BIN_N[b]} guests named &ldquo;{E(b.lower())}&rdquo; as a trend they want to bin.'))
    return out[:4]


def insight_box(d):
    items = public_insights(d)
    lis = ''.join(f'<li data-k="{k}">{t}</li>' for k, t in items)
    return (f'<aside class="dm-ins" id="dm-ins"{"" if items else " hidden"}><h2>Worth knowing</h2>'
            f'<ul class="ins-list">{lis}</ul></aside>')


def cut_card(d):
    # Family dishes (steak, chips and fries, curry, ice cream and gelato...) count each answer once; the page shows the split.
    cards = []
    for r in d['rows']:
        T = P['trends'][r['k']]
        parts = (T.get('parts') or {}).get(r.get('c') or d['c'])
        if not parts:
            continue
        tot = sum(c['n'] for c in parts) or 1
        lis = ''.join(f'<li><span class="l">{E(c["l"])}</span><span class="t"><i style="width:{100 * c["n"] / parts[0]["n"]:.1f}%"></i></span><span class="v">{100 * c["n"] / tot:.0f}%</span></li>' for c in parts)
        what = 'cut' if d['c'] == 'Steak (unspecified cut)' else 'kind'
        cards.append(f'<div class="card"><h2>Which {what}</h2><ol class="pg-bars">{lis}</ol>'
                     f'<p class="pg-mut">Share of the {fmt(tot)} {E(T["label"].lower())} answers for {E(d["l"].lower())}, by the {what} guests named. Each answer counts once, in this one dish.</p></div>')
    return ''.join(cards)


# "Goes with" (6 Dec 2026): course pairings guests make more often than chance, from the Responses sheet
# (tools/build_menu_pairs.py, p < 0.01). Words only, so the card is open to everyone.
try:
    _MPAIR = json.load(open('tools/data/menu-pairs.json', encoding='utf-8'))
except (OSError, ValueError):
    _MPAIR = None
_CW = {'sm': ('starter', 'main'), 'md': ('main', 'side'), 'mp': ('main', 'dessert')}


def pairs_card(d):
    if not _MPAIR:
        return ''
    out = []
    for key, (ca, cb) in _CW.items():
        blk = _MPAIR['pairs'][key]['dish']
        N = blk['n']
        for p in blk['pairs']:
            small = ' <span class="pg-mut">(small numbers)</span>' if p['n'] < 12 else ''
            if p['a'] == d['l']:
                out.append((p['n'], f'<li><a href="/trends/{slugify(p["b"])}">{E(p["b"])}</a> as the {cb}: {p["within"]:.1f}% of guests who choose {E(d["l"].lower())} as their {ca}, '
                                    f'against {p["base"]:.1f}% of all guests who named both courses ({p["lift"]:.1f}&times;){small}</li>'))
            elif p['b'] == d['l']:
                nb = p['base'] * N / 100
                out.append((p['n'], f'<li><a href="/trends/{slugify(p["a"])}">{E(p["a"])}</a> as the {ca}: {p["within"]:.1f}% of guests who choose {E(p["a"].lower())} pick {E(d["l"].lower())} as their {cb}, '
                                    f'against {p["base"]:.1f}% of all guests who named both courses ({p["lift"]:.1f}&times;){small}</li>'))
    if not out:
        return ''
    lis = ''.join(x for _, x in sorted(out, key=lambda x: -x[0]))
    return (f'<div class="card"><h2>Goes with</h2><ul class="pg-goes">{lis}</ul>'
            f'<p class="pg-mut">Dishes guests put on the same dream menu far more often than chance would give (p &lt; 0.01). '
            f'<a href="/analysis/openings#pairs">How guests build the meal</a></p></div>')


# "Ideas from the playbooks" (7 Dec 2026): each dish page reads its numbers through one hospitality-playbook lesson
# (tools/pb_lens.py, from /case-studies/playbooks) and turns them into ideas for a venue. Public words only: the
# supplier range, the accounts to call and the talk track are in the partner rep card below it (locked when signed out).
import pb_lens as _pbl
_TOPIC_L = [(r'dessert|pudding|tiramisu|cheesecake|toffee|ice cream|gelato|cake|tart|brownie|cookie|meringue|crumble|pie$|sweet', 'last'),
            (r'drink|cocktail|wine|beer|cider|spirit|whisky|gin\b|lager|alcohol|soda|juice|coffee|tea\b|cola|coke|irn', 'dots'),
            (r'seafood|scallop|oyster|fish|langoustine|prawn|crab|mussel|squid|calamari|lobster|salmon', 'remembered'),
            (r'steak|beef|burger|meat|chicken|lamb|pork|duck|venison|ribs', 'value'),
            (r'side|chips|fries|potato|greens|vegetable|salad|mac and cheese|bread', 'people'),
            (r'pasta|italian|pizza|curry|indian|asian|ramen|noodle|thai|japanese|sushi|mexican|taco|dumpling', 'essential')]


def dish_ideas(d, vs, v_tot):
    txt = f"{d['l']} {d.get('g') or ''}".lower()
    key = next((k for rx, k in _TOPIC_L if re.search(rx, txt)), 'essential')
    best = max(d['rows'], key=lambda r: r['pct'])
    ideas = []
    if best['rank'] <= 3:
        ideas.append(f'A staple: number {best["rank"]} of the {best["course"].lower()} list. If you serve it, get it right every time before adding anything new.')
    elif best['rank'] <= 14:
        ideas.append(f'In the {best["course"].lower()} top 14: worth a place on a focused menu, especially if a nearby venue already owns it.')
    else:
        ideas.append('Outside the top of its course: a point of difference rather than a must-have. Keep it if it is yours, and tell guests why.')
    if vs:
        k0, v0 = vs[0]
        share = 100 * k0 / v_tot if v_tot else 0
        if v_tot >= 5 and share >= 30:
            ideas.append(f'{E(v0["n"])} owns it ({share:.0f}% of venue mentions): compete on a twist, not a copy.')
        else:
            ideas.append('Nobody owns it yet: be the place guests name for it, and ask them whether they would send a friend for it.')
    if _MPAIR:
        for key2, (ca, cb) in _CW.items():
            for p in _MPAIR['pairs'][key2]['dish']['pairs']:
                if p['a'] == d['l'] and p['n'] >= 12:
                    ideas.append(f'Guests who choose it often pick {E(p["b"].lower())} as the {cb}: suggest the pairing on the menu.'); break
            else:
                continue
            break
    lis = ''.join(f'<li>{x}</li>' for x in ideas[:3])
    return (f'<div class="card pb-ideas"><h2>Ideas from the playbooks</h2><ul class="pg-goes">{lis}</ul>{_pbl.note(key)}</div>')


def venue_ideas(v, cat_items):
    L = _pbl.lesson('recommend')
    if not (L and cat_items):
        return ''
    top = re.sub('<[^>]+>', '', cat_items[0][0])
    return (f'<div class="card pb-ideas"><h2>Ideas from the playbooks</h2><p>Guests name {E(v["n"])} most for <b>{E(top)}</b>. '
            f'{L["line"]} <i>Try this:</i> {L["tip"]}</p><p class="pg-mut"><a href="{L["href"]}">{L["name"]} ({L["who"]})</a> · '
            f'<a href="/case-studies/playbooks">Ten hospitality playbooks, tested on Scottish guests</a></p></div>')


written = []
for s, d in DISHES.items():
    ci = CI.get(d['c'])
    rows = ''.join(f'<tr><td>{E(r["course"])}</td><td class="num"><b>{r["pct"]:.1f}%</b></td><td class="num">{fmt(r["n"])} of {fmt(r["base"])}</td><td class="num">{r["rank"]}</td></tr>' for r in d['rows'])
    best = max(d['rows'], key=lambda r: r['pct'])
    mk = []
    if ci is not None:
        _cis = fam_cis(d['c']) or {ci}
        wsh = cnt_of(W_CNT, _cis) / W_TOT if W_TOT else 0
        for name, _ in MARKETS:
            c = cnt_of(MK_CNT[name], _cis)
            if wsh and MK_TOT[name] >= 50:
                mk.append((name, c, 100 * c / MK_TOT[name], MK_TOT[name]))
    mk_rows = ''.join(
        f'<tr><td>{E(n)}</td><td class="num" title="{c} of {fmt(t)} mentions"><b>{sh:.1f}%</b></td><td class="num">{100 * wsh:.1f}%</td></tr>' if c >= 3 else
        f'<tr><td>{E(n)}</td><td class="num">–</td><td class="num">{100 * wsh:.1f}%</td></tr>' for n, c, sh, t in mk)
    vs = venues_for(d['c'])
    # Shares of the dish's venue mentions by default; under five mentions in all, a share would overstate one or two answers, so counts.
    v_all = venues_for(d['c'], 10 ** 6)
    v_tot = sum(k for k, _ in v_all)
    v_pc = v_tot >= 5
    vfig = lambda k: (f'{100 * k / v_tot:.0f}%' if 100 * k / v_tot >= 0.5 else '<1%') if v_pc else f'{k} mention{"s" if k != 1 else ""}'
    vl = ''.join(f'<li>{vlink(v)} <span class="pg-mut">{E(place(v))}</span> <b>{vfig(k)}</b></li>' for k, v in vs)
    vnote = (f'<p class="pg-mut">Share of the {fmt(v_tot)} venue mentions for it, across {fmt(len(v_all))} venue{"s" if len(v_all) != 1 else ""}.</p>' if v_pc else
             f'<p class="pg-mut">Only {v_tot} venue mention{"s" if v_tot != 1 else ""} so far, so shown as counts.</p>') if vs else ''
    same = sorted((x for x in DISHES.values() if x['g'] == d['g'] and x is not d), key=lambda x: -max(r['pct'] for r in x['rows']))[:8]
    rel = ''.join(f'<a class="pg-chip" href="/trends/{slugify(x["l"])}">{E(x["l"])}</a>' for x in same)
    lede = (f'{best["pct"]:.1f}% of guests who answered the {best["course"].lower()} question chose {E(d["l"])}, '
            f'number {best["rank"]} of the {best["of"]} {best["course"].lower()}{"s" if best["k"] in "ka" else " dishes"} we track.')
    ibox = insight_box(d)
    body = f'''<section class="pg-hero"><div class="wrap pg-hero-ins{" has-ins" if "hidden" not in ibox.split(">")[0] else ""}"><div class="pg-hero-main">
  <p class="eyebrow"><a href="/trends">Dish trends</a>{(" · " + E(d["g"])) if d["g"] else ""}</p>
  <h1>{E(d["l"])}</h1>
  <p class="lede">{lede}</p>
  <div class="pg-facts"><div><b>{best["pct"]:.1f}%</b><span>of {E(best["course"].lower())} answers</span></div><div><b>#{best["rank"]}</b><span>{E(best["course"].lower())}{"" if best["k"] in "ka" else " dish"}</span></div><div><b>{fmt(sum(r["n"] for r in d["rows"]))}</b><span>guests chose it</span></div><div><b>{len(vs) and fmt(v_tot)}</b><span>venue mentions for it</span></div></div>
</div>{ibox}</div></section>
<section><div class="wrap pg-grid">
  <div class="card"><h2>On the dream menu</h2><div class="tablewrap" style="border:0"><table><thead><tr><th>Course</th><th class="num">Share</th><th class="num">Guests</th><th class="num">Rank</th></tr></thead><tbody>{rows}</tbody></table></div>
  <p class="pg-mut">Share of the guests who answered that course, all interviews.</p></div>
  <div class="card"><h2>By market</h2>{('<div class="tablewrap" style="border:0"><table><thead><tr><th>Market</th><th class="num">Share here</th><th class="num">All markets</th></tr></thead><tbody>' + mk_rows + '</tbody></table></div><p class="pg-mut">Share of each market&#39;s venue-linked dish mentions, so markets with fewer answers compare fairly; shown from three mentions. Markets outside Scotland are early signals.</p>') if mk_rows else '<p class="pg-mut">Not enough venue mentions to compare markets yet.</p>'}</div>
  <div class="card"><h2>Where guests go for it</h2>{('<ol class="pg-list">' + vl + '</ol>' + vnote) if vl else '<p class="pg-mut">No venue named for this dish more than once yet.</p>'}</div>
  {cut_card(d)}
  {pairs_card(d)}
  {benchlib.dish_card(s)}
  {dish_ideas(d, vs, v_tot)}
  <div class="card rc-card" id="dm-rep" data-dish="{s}" hidden></div>
  <div class="card pg-lock" id="dm-move" data-slug="{s}"><h2>Is it rising?</h2><p>Quarter-by-quarter movement, a clear-move test and a trend score out of 10 for {E(d["l"])} are for Dream Menu partners.</p><p><a class="go" href="/login?next=/trends/{s}">Partner sign-in</a> · <a class="go" href="/for-business#work">Become a partner</a></p></div>
</div></section>
{('<section><div class="wrap"><h2 class="pg-h2">Also in ' + E(d["g"].lower()) + '</h2><div class="pg-chips">' + rel + '</div></div></section>') if rel else ''}
<section><div class="wrap">{SRC}</div></section>
<script src="/partner/dish-moves.js" defer></script><script src="/dish-move.js" defer></script><script src="/partner/sell-data.js" defer></script><script src="/partner/play-data.js" defer></script><script src="/rep-card.js" defer></script>'''
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': f'{d["l"]}: how often guests choose it', 'dateModified': P['last'],
          'publisher': {'@type': 'Organization', 'name': 'Dream Menu', 'url': SITE}, 'about': d['l'], 'url': f'{SITE}/trends/{s}'}
    written.append(page(f'/trends/{s}', f'{d["l"]}: dish trend | Dream Menu',
                        f'{d["l"]} on the dream menu: {best["pct"]:.1f}% of {best["course"].lower()} answers from {fmt(P["n_all"])} Dream Menu interviews, where guests go for it and which markets name it most.', body, ld))

# share-shift theories: which dishes in the same course moved the other way (likely substitutes)
def _corr(a, b, low):
    pr = [(x, y) for x, y, l in zip(a or [], b or [], low or [False] * 9) if x is not None and y is not None and not l]
    if len(pr) < 3:
        return 0.0
    mx, my = sum(x for x, _ in pr) / len(pr), sum(y for _, y in pr) / len(pr)
    sxy = sum((x - mx) * (y - my) for x, y in pr)
    sx = sum((x - mx) ** 2 for x, _ in pr) ** .5
    sy = sum((y - my) ** 2 for _, y in pr) ** .5
    return sxy / (sx * sy) if sx and sy else 0.0


def shifts(k, it):
    T = P['trends'][k]
    m = it.get('move') or 0
    out = []
    for o in T['cats']:
        if o is it or o.get('move') is None:
            continue
        om = o['move']
        if abs(m) >= 0.5 and (om * m >= 0 or abs(om) < 0.5):
            continue                      # need an opposite move
        if abs(m) < 0.5 and abs(om) < 1.0:
            continue                      # steady dish: show only real movers it competes with
        same = (o.get('g') or grp(o['c'])) == (it.get('g') or grp(it['c']))
        r = _corr(it.get('share'), o.get('share'), T['low'])
        w = abs(om) * (1.6 if same else 1.0) * (1 + max(0.0, -r)) * (1.3 if o.get('sig') else 1.0)
        out.append(dict(l=o.get('l') or lab(o['c']), s=slugify(o.get('l') or lab(o['c'])), move=om, sig=bool(o.get('sig')),
                        same=same, r=round(r, 2), w=w))
    out.sort(key=lambda x: -x['w'])
    for x in out:
        x.pop('w')
    g = it.get('g') or grp(it['c'])
    G = {x['c']: x for x in T.get('groups') or []}
    grp_row = G.get(g)
    other = sorted((x for x in T.get('groups') or [] if x['c'] != g and x.get('move') is not None
                    and (abs(m) < 0.5 or x['move'] * m < 0)), key=lambda x: -abs(x['move']))[:2]
    return dict(sub=out[:3], grp=dict(l=g, move=grp_row['move'], sig=bool(grp_row.get('sig'))) if grp_row and g else None,
                og=[dict(l=x['c'], move=x['move'], sig=bool(x.get('sig'))) for x in other])


# partner-only movement data for the dish pages (served behind sign-in by middleware.js: /partner/:path*)
I = load('partner/intel-data.js', 'DM_INTEL')
CIX = {(c['course'], c['l']): c for c in I['ci'] if c.get('level') == 'Dish'}
OPP = {(o['course'], o['l']): o for o in I['opp']}
MOVES = {}
SCORED = sorted(I['opp'], key=lambda o: -o['score'])


def partner_insights(k, it, m):
    """Movement insights for signed-in partners. Returned as plain text; each fires only when notable."""
    T = P['trends'][k]
    out = []
    sh, low, q = it['share'], T['low'], T['q']
    solid = [(i, v) for i, v in enumerate(sh) if v is not None and not low[i]]
    ql = lambda x: x.split('-')[1] + ' ' + x.split('-')[0]
    if len(solid) >= 3:
        li, lv = solid[-1]
        if lv == max(v for _, v in solid) and lv > solid[0][1]:
            out.append(f'Its highest share in any quarter with {P["min_n"]}+ answers came in {ql(q[li])} ({lv:.1f}%), the latest such quarter.')
        elif lv == min(v for _, v in solid) and lv < solid[0][1]:
            out.append(f'Its lowest share in any quarter with {P["min_n"]}+ answers came in {ql(q[li])} ({lv:.1f}%), the latest such quarter.')
    mv = sorted(T['cats'], key=lambda c: -c['move'])
    if mv[0] is it and it['move'] >= 1:
        out.append(f'The fastest-rising {T["label"].lower()} we track ({it["move"]:+.1f} pts{", a clear move" if it["sig"] else ""}).')
    elif mv[-1] is it and it['move'] <= -1:
        out.append(f'The fastest-falling {T["label"].lower()} we track ({it["move"]:+.1f} pts{", a clear move" if it["sig"] else ""}).'.replace('+-', '-'))
    if it['early'] >= 1 and it['late'] >= 2 * it['early']:
        out.append(f'More than doubled: {it["early"]:.1f}% earlier to {it["late"]:.1f}% recently.')
    elif it['early'] >= 2 and it['late'] <= 0.5 * it['early']:
        out.append(f'Share has halved or worse: {it["early"]:.1f}% earlier to {it["late"]:.1f}% recently.')
    lab = it.get('l') or lab_(it['c'])
    pos = next((n for n, o in enumerate(SCORED, 1) if o['course'] == k and o['l'] == lab), None)
    if pos and pos <= 5:
        out.append(f'Number {pos} of the {len(SCORED)} dishes and drinks with a trend score.')
    rank = lambda x: 0 if x.startswith('Number') else 1 if 'fastest' in x else 2 if ('doubled' in x or 'halved' in x) else 3
    return [x.replace('+-', '−').replace('(-', '(−') for x in sorted(out, key=rank)]


lab_ = lab


def split_parts(o):
    """Score parts on the 0-10 scale, rounded so they add up exactly to the published score (+ any Bin it penalty)."""
    parts = o.get('parts') or {}
    total = round(o['score'] + (o.get('fat') or 0))          # in tenths of a point on the 0-10 scale
    raw = {k: v for k, v in parts.items()}
    scale = total / sum(raw.values()) if sum(raw.values()) else 0
    exact = {k: v * scale for k, v in raw.items()}
    fl = {k: int(v) for k, v in exact.items()}
    for k in sorted(exact, key=lambda k: -(exact[k] - fl[k]))[:total - sum(fl.values())]:
        fl[k] += 1
    return {k: fl[k] / 10 for k in parts}

for s, d in DISHES.items():
    rows = []
    for m in d['mv']:
        c, o = CIX.get((m['k'], d['l'])) or {}, OPP.get((m['k'], d['l']))
        m = dict(m, lo=c.get('lo'), hi=c.get('hi'))
        if o:
            m.update(score=round(o['score'] / 10, 1), tier=o['tier'], parts=split_parts(o), fat=round((o.get('fat') or 0) / 10, 1))
        it = next((x for x in ALL(P['trends'][m['k']]) if (x.get('l') or lab(x['c'])) == d['l']), None)
        if it is not None:
            m['shift'] = shifts(m['k'], it)
        if it is not None:
            m['ins'] = partner_insights(m['k'], it, m)
        rows.append({k: v for k, v in m.items() if v is not None and k != 'k'})
    MOVES[s] = rows
MOVE_META = dict(last=P['last'], early=P['method']['early'], late=P['method']['late'], test=P['method']['test'], min_n=P.get('min_n') or 100)
with open('partner/dish-moves.js', 'w', encoding='utf-8') as f:
    f.write('/* Generated by tools/build_venue_pages.py. Partner only (behind sign-in). */\nwindow.DM_DISHMOVES='
            + json.dumps(dict(meta=MOVE_META, d=MOVES), ensure_ascii=False, separators=(',', ':')) + ';\n')

# dish index
idx_cols = ''
for k in P['order']:
    T = P['trends'][k]
    def _li(it):
        nm, sl = E(it.get("l") or lab(it["c"])), slugify(it.get("l") or lab(it["c"]))
        pr = (T.get('parts') or {}).get(it['c'])
        if not pr or len(pr) < 2:
            return f'<li><a href="/trends/{sl}">{nm}</a><span>{it["pct"]:.1f}%</span></li>'
        # a family dish opens into the kinds inside it (sub layer); each answer is counted once, in the dish
        sub = ''.join(f'<li>{E(x["l"])}<span>{100 * x["n"] / T["n"]:.1f}%</span></li>' for x in pr)
        return (f'<li class="pg-fam"><details><summary><a href="/trends/{sl}">{nm}</a> <b class="pg-tg" title="Show the kinds inside">{len(pr)} kinds</b><span>{it["pct"]:.1f}%</span></summary>'
                f'<ol class="pg-parts">{sub}</ol></details></li>')
    lis = ''.join(_li(it) for it in ALL(T))
    idx_cols += f'<div class="card"><h2>{E(T["label"])}</h2><p class="pg-mut">{fmt(T["n"])} answers</p><ol class="pg-idx">{lis}</ol></div>'
body = f'''<section class="pg-hero"><div class="wrap"><p class="eyebrow">Dish trends</p><h1>Every dish we <em>track</em></h1>
<p class="lede">{len(DISHES)} dishes and drinks across six courses: every food dish at least ten guests have named, and the top drinks. Dishes with a &#9656; open to show the kinds inside them (steak by cut, chips and fries by kind), each answer counted once. Each has its share of guests, its quarter-by-quarter trend, where people go for it and which markets name it most. Pick one to open its page.</p></div></section>
<section><div class="wrap pg-grid">{idx_cols}</div></section>
<section><div class="wrap">{SRC}</div></section>'''
written.append(page('/trends', 'Dish trends: every dish we track | Dream Menu', f'{len(DISHES)} dishes and drinks from {fmt(P["n_all"])} Dream Menu interviews, course by course, with a page for each.', body))

# ---------------------------------------------------------------- venue pages
# city guides exist for cities with 5 or more venues named (see the city guides block below)
_cnt = {}
for _v in VENUES:
    if _v.get('c') and _v.get('m') and _v.get('y') != 'area':
        _cnt[(_v['c'], _v['co'])] = _cnt.get((_v['c'], _v['co']), 0) + 1
_mk = {(m['n'], m['co']) for m in D['markets'] if m['k'] == 'city'}
city_url = lambda v: (f"/city/{slugify(v['c'] if v['co'] == 'United Kingdom' else v['c'] + ' ' + v['co'])}" if _cnt.get((v['c'], v['co']), 0) >= 5 and (v['c'], v['co']) in _mk else '')
by_city = {}
for v in PUBLIC_V:
    by_city.setdefault((v['c'], v['co']), []).append(v)
for lst in by_city.values():
    lst.sort(key=lambda v: (-(v.get('m') or 0), v['n']))
AW = D.get('aw') or {}
OA = load('other-awards.js', 'DM_OA')['v']   # tools/build_other_awards.py
STOP = {'the', 'restaurant', 'kitchen', 'house', 'cafe', 'glasgow', 'edinburgh', 'london', 'grill', 'and', 'with', 'street', 'road'}
_cm_v = {(m['n'], m['co']): m for m in D['markets'] if m['k'] == 'city'}
for v in PUBLIC_V:
    s = vslug(v)
    n = VIDX[v['i']]
    city = by_city[(v['c'], v['co'])]
    rank = city.index(v) + 1
    _ctot = (_cm_v.get((v['c'], v['co'])) or {}).get('mn') or sum(x.get('m') or 0 for x in city) or 1
    _cg = (_cm_v.get((v['c'], v['co'])) or {}).get('g') or 0
    _ms = 100 * (v['m'] or 0) / _ctot
    _gs = 100 * (v.get('g') or v['m']) / _cg if _cg else 0
    _pc = lambda x: f'{x:.1f}%' if x >= 0.1 else '<0.1%'
    _vt = sum((v.get('cs') or {}).values()) or 1
    cats = sorted(C['v'].get(str(n)) or [], key=lambda x: -x[1])[:10]
    cat_items = [(f'<a href="/trends/{DISH_OF_CAT[C["c"][ci]]}">{E(lab(C["c"][ci]))}</a>' if C['c'][ci] in DISH_OF_CAT else E(lab(C['c'][ci])), k) for ci, k in cats]
    courses = sorted(((COURSE.get(c, c), k) for c, k in (v.get('cs') or {}).items()), key=lambda x: -x[1])
    words = ''.join(f'<span class="pg-chip">{E(w)}</span>' for w in (v.get('d') or [])[:8])
    # only quotes that name the venue: the matching that attached them can pick up answers about another place
    keys = [w for w in re.findall(r"[a-z0-9']+", slugify(v['n']).replace('-', ' ')) if len(w) >= 4 and w not in STOP]
    own = [(c, t) for c, t in (v.get('q') or []) if keys and any(k in slugify(t).replace('-', ' ') for k in keys)]
    quotes = ''.join(f'<blockquote class="quote">{E(t)}<small>Guest answer, {E(COURSE.get(c, c).lower())}</small></blockquote>' for c, t in own[:4])
    aw = AW.get(v['i'])
    other = OA.get(v['i'], [])
    lis = [f'<li>{E(a)}</li>' for a in (aw['a'] if aw else [])]
    lis += [f'<li>{E(t)}' + (f' <a class="pg-src-l" href="{E(u)}" rel="nofollow noopener" target="_blank">source</a>' if u.startswith('http') else '') + '</li>' for t, _, _, u in other]
    aw_html = ('<div class="card"><h2>Awards and guides</h2><ul class="pg-list">' + ''.join(lis) +
               '</ul><p class="pg-mut"><a href="/map">All award winners</a>' + (' · Includes Scottish, UK and bar awards matched by hand. Spotted something missing? <a href="mailto:contact.dreammenu@gmail.com">Tell us</a>' if other else '') + '</p></div>') if lis else ''
    near = [x for x in city if x is not v][:6]
    near_html = ''.join(f'<li>{vlink(x)} <b>{_pc(100 * x["m"] / _ctot)}</b></li>' for x in near)
    addr = E(v['ad']) if v.get('ad') and v.get('p') == 'exact' else E(place(v))
    closed = ' <span class="mk-tag early">Closed</span>' if v.get('s') == 'closed' else ''
    _gn = v.get("g") or v["m"]
    lede = ((f'{_pc(_gs)} of Dream Menu guests in {E(v["c"])} name it, and it takes {_pc(_ms)} of all venue mentions there: '
             if _cg else f'{_pc(_ms)} of all venue mentions in {E(v["c"])}: ')
            + (f'number {rank} of {len(city)} venues named in {E(v["c"])}.' if len(city) > 1 else f'the only venue named in {E(v["c"])} so far.'))
    body = f'''<section class="pg-hero"><div class="wrap">
  <p class="eyebrow"><a href="/rankings">Venues</a> · {('<a href="' + city_url(v) + '">' + E(place(v)) + '</a>') if city_url(v) else E(place(v))}</p>
  <h1>{E(v["n"])}{closed}</h1>
  <p class="lede">{lede}</p>
  <p class="pg-mut">{addr} · <a href="/map#venue-{v["i"]}">See it on the map</a></p>
  <div class="pg-facts"><div><b>{_pc(_ms)}</b><span>of {E(v["c"])} mentions</span></div>{f'<div><b>{_pc(_gs)}</b><span>of {E(v["c"])} guests name it</span></div>' if _cg else ''}<div><b>#{rank}</b><span>in {E(v["c"])}</span></div><div><b>{_pc(100 * courses[0][1] / _vt) if courses else '0%'}</b><span>of its mentions: {E(courses[0][0].lower()) if courses else 'no course'}</span></div></div>
</div></section>
<section><div class="wrap pg-grid">
  <div class="card"><h2>What guests name here</h2>{bars(cat_items, fmtv=lambda k: _pc(100 * k / _vt)) if cat_items else '<p class="pg-mut">No dish coded yet.</p>'}{('<div class="pg-chips" style="margin-top:12px">' + words + '</div>') if words else ''}</div>
  <div class="card"><h2>For which course</h2>{bars([(E(c), k) for c, k in courses], fmtv=lambda k: _pc(100 * k / _vt)) if courses else '<p class="pg-mut">No course recorded.</p>'}</div>
  {aw_html}
  <div class="card"><h2>Also named in {E(v["c"])}</h2><ol class="pg-list">{near_html}</ol><p class="pg-mut">{('<a href="' + city_url(v) + '">The ' + E(v["c"]) + ' guide</a> · ') if city_url(v) else ''}<a href="/rankings">Full rankings</a></p></div>
</div></section>
<section class="rc-sec"><div class="wrap pg-grid">{venue_ideas(v, cat_items)}<div class="card rc-card" id="dm-rep" data-venue="{s}" hidden></div></div></section>
{('<section><div class="wrap"><h2 class="pg-h2">In guests&rsquo; words</h2><div class="pg-quotes">' + quotes + '</div></div></section>') if quotes else ''}
<section><div class="wrap">{SRC}</div></section>
<script src="/partner/sell-data.js" defer></script><script src="/partner/play-data.js" defer></script><script src="/rep-card.js" defer></script>'''
    ld = {'@context': 'https://schema.org', '@type': 'Restaurant', 'name': v['n'], 'url': f'{SITE}/venue/{s}'}
    if v.get('ad') and v.get('p') == 'exact':
        ld['address'] = v['ad']
    if v.get('la') is not None and v.get('t') == 'L':
        ld['geo'] = {'@type': 'GeoCoordinates', 'latitude': v['la'], 'longitude': v['lo']}
    written.append(page(f'/venue/{s}', f'{v["n"]}, {place(v)} | Dream Menu',
                        f'{v["n"]} in {place(v)}: ' + (f'named by {_pc(_gs)} of Dream Menu guests in {v["c"]}, ' if _cg else '') + f'number {rank} in {v["c"]}. What guests order there and why.', body, ld))

# remove pages for venues that dropped below the threshold
for fn in glob.glob('venue/*.html'):
    if fn not in written:
        os.remove(fn)

# 8 Dec 2026 (Gordon): the venue badge and the Restaurant MOT are gone; /badge forwards to the operator toolkit
for _f in ('badge.html', 'badge.svg'):
    if os.path.exists(_f):
        os.remove(_f)

# the audited dish categories for one venue, as [code, mentions] (dm-cat.js); the raw "k" list predates the audit
def vk(v):
    return [[C['c'][ci], n] for ci, n in (C['v'].get(str(VIDX[v['i']])) or [])] if v['i'] in VIDX else (v.get('k') or [])


# ---------------------------------------------------------------- rankings data: only the fields /rankings uses (dm-data.js is ~830 KB)
KEEP_V = ('i', 'n', 'c', 'co', 'r', 'na', 'tw', 'y', 's', 'm', 'g', 'cs', 'k', 'd')
KEEP_M = ('id', 'k', 'n', 'co', 'v', 'g', 'so')
rk = dict(markets=[{k: m[k] for k in KEEP_M if k in m} for m in D['markets']],
          venues=[dict({k: v[k] for k in KEEP_V if k in v and v[k] not in (None, '', [])}, **({'pg': 1} if v['i'] in HAS_PAGE else {}), k=vk(v))
                  for v in VENUES if v.get('m') and v['i'] not in NOT_VENUE],
          aw={i: {'a': a['a'][:1]} for i, a in AW.items()},
          # Off Menu podcast picks (tools/add_offmenu_venues.py), ranked separately by how many of the show's guests recommend each one
          om=[[v['i'], v['n'], v.get('c') or '', v.get('co') or '', v.get('r') or '', v.get('na') or '', len(v['om']['g']),
               1 if v.get('m') else 0, 1 if v['i'] in HAS_PAGE else 0, (v['om'].get('cu') or ''), 1 if v.get('s') == 'closed' else 0,
               ', '.join(v['om']['g'][:3])]
              for v in VENUES if v.get('om') and v.get('y') != 'not-venue'])
open('rank-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_venue_pages.py for /rankings. */\nwindow.DM=' + json.dumps(rk, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---------------------------------------------------------------- city guides
# One page per city with enough venues named. Shares are of the city's own mentions, so cities compare fairly.
from vinfo import vinfo as _vi
CITY_MIN_V, DEEP_G = 5, 30
_cm = {(m['n'], m['co']): m for m in D['markets'] if m['k'] == 'city'}
_allk = {}
for v in VENUES:
    for k, n in v.get('k') or []:
        _allk[k] = _allk.get(k, 0) + n
_allt = sum(_allk.values()) or 1
_bc = {}
for v in sorted(VENUES, key=lambda v: -(v.get('m') or 0)):
    if v.get('c') and v.get('m'):
        _bc.setdefault((v['c'], v['co']), []).append(v)
# places on Dream Menu's own Google Maps list that no guest has named yet (shown on city guides, never counted)
_bl = {}
for v in sorted(VENUES, key=lambda v: v['n'].lower()):
    if v.get('c') and not v.get('m') and v.get('s') != 'closed' and v.get('y') != 'area' and v.get('os') != 'om':
        _bl.setdefault((v['c'], v['co']), []).append(v)
# Off Menu podcast picks (tools/add_offmenu_venues.py): shown on the guides for cities Dream Menu covers thinly
_omc = {}
for v in sorted(VENUES, key=lambda v: (-len((v.get('om') or {}).get('g') or []), v['n'].lower())):
    if v.get('om') and v.get('c') and v.get('s') != 'closed':
        _omc.setdefault((v['c'], v['co']), []).append(v)
cslug = lambda c, co: slugify(c if co == 'United Kingdom' else f'{c} {co}')
CITIES = sorted([(c, co) for (c, co), lst in _bc.items() if c and (c, co) in _cm and len([v for v in lst if v.get('y') != 'area']) >= CITY_MIN_V],
                key=lambda k: -_cm[k]['g'])
CPICK = [('s', 'Starter'), ('m', 'Main'), ('d', 'Side'), ('p', 'Dessert'), ('k', 'Soft drink'), ('a', 'Drink')]

# "Best for": the venues guests name most for each dish or drink group. The groups live in dish-groups.js,
# shared with /rankings and /map, so the three always agree.
import ast as _ast
from urllib.parse import quote
_DGT = open('dish-groups.js', encoding='utf-8').read()
DGROUPS = _ast.literal_eval(re.search(r'var G=(\[.*?\n\]);', _DGT, re.S).group(1))
# The map and /rankings read the audited categories; map each one to a filter group by its food group, so the
# filters count every dish (26 Nov 2026: the filters only knew the old labels and missed most mentions on the map).
_PG = {'Shellfish and squid': 'seafood', 'Fish': 'seafood', 'Seafood platters and mixed': 'seafood', 'Steak and beef': 'steak', 'Chicken': 'burgers', 'Burgers and fried food': 'burgers', 'Lamb': 'grill',
       'Pork': 'grill', 'Game and duck': 'grill', 'Pasta and Italian': 'italian', 'Pizza': 'italian', 'Asian': 'asian', 'Indian': 'indian',
       'Mexican and Latin': 'mexican', 'Mediterranean and Middle Eastern': 'mideast', 'Scottish and British classics': 'british',
       'Soup': 'british', 'Pâté and charcuterie': 'small', 'Cheese': 'small', 'Brunch, sandwiches and eggs': 'cafe',
       'Vegetables and salad': 'sides', 'Potatoes and fries': 'sides', 'Bread': 'sides', 'Rice and grains': 'sides',
       'Tiramisu and creamy desserts': 'desserts', 'Cakes and bakes': 'desserts', 'Puddings': 'desserts', 'Chocolate desserts': 'desserts',
       'Cheesecake': 'desserts', 'Tarts and pies': 'desserts', 'Fruit and meringue': 'desserts', 'Ice cream and frozen': 'icecream',
       'Cocktails': 'cocktails', 'Wine and fizz': 'wine', 'Beer and cider': 'wine', 'Spirits': 'wine',
       'Soft drinks': 'coffee', 'Coffee and tea': 'coffee', 'No and low alcohol': 'coffee'}
_PC = {'Sushi': 'japanese', 'Sushi / sashimi': 'japanese', 'Tempura': 'japanese', 'Donburi / teriyaki / Japanese': 'japanese', 'Ramen': 'japanese',
       'Vegetarian / vegan main': 'veg', 'Vegetable starters (other)': 'veg', 'Cheese board': 'desserts', 'Mocktail / alcohol-free': 'coffee'}
_LBL = json.JSONDecoder().raw_decode(open('dm-labels.js', encoding='utf-8').read().split('window.DML=', 1)[1])[0]
RF = {c: _PC.get(c) or _PG.get(v[1]) for c, v in _LBL.items() if _PC.get(c) or _PG.get(v[1])}
for c in C['c']:
    if c not in RF and _PC.get(c):
        RF[c] = _PC[c]
_DGT = re.sub(r'/\*refined\*/.*?/\*/refined\*/', '/*refined*/var RF=' + json.dumps(RF, ensure_ascii=False, separators=(',', ':')) + ';/*/refined*/', _DGT, flags=re.S)
open('dish-groups.js', 'w', encoding='utf-8').write(_DGT)
_DGEX = {r.lower(): g[1] for g in DGROUPS for r in g[3]}
_DGK = list(_DGEX)


def dgroup(raw):
    if str(raw or '').strip() in RF:
        return RF[str(raw).strip()]
    k = str(raw or '').lower().strip()
    if k in _DGEX:
        return _DGEX[k]
    if len(k) >= 6:
        return next((_DGEX[x] for x in _DGK if x.startswith(k)), None)
    return None


def dcounts(v):
    o = {}
    for k, n in vk(v):
        g = dgroup(k)
        if g:
            o[g] = o.get(g, 0) + (n or 0)
    return o


def best_for(vs, place, market_id, min_v=2, n_show=5):
    # One panel per group with at least min_v venues named for it; tabs switch panels (best-for.js), and without
    # JavaScript every panel shows in turn.
    vc = [(v, dcounts(v)) for v in vs]
    panels, tabs = [], []
    for side, gid, lab, _raw in DGROUPS:
        rows = sorted(((v, c[gid]) for v, c in vc if c.get(gid)), key=lambda x: (-x[1], -(x[0].get('m') or 0), x[0]['n'].lower()))
        if len(rows) < min_v:
            continue
        gt = sum(n for _, n in rows) or 1
        lis = ''.join(f'<li>{vlink(v)}<span class="bf-n">{100 * n / gt:.0f}%</span></li>' for v, n in rows[:n_show])
        more = f'/rankings?dish={gid}&amp;market={quote(market_id)}'
        tabs.append(f'<button type="button" class="pg-chip" data-bf="{gid}" aria-pressed="false">{E(lab)}</button>')
        panels.append(f'<div class="bf-p" id="bf-{gid}" data-bf="{gid}"><h3>{E(lab)}</h3><p class="pg-mut">Share of {fmt(gt)} {E(lab.lower())} mention{"s" if gt != 1 else ""} in {E(place)}, across {fmt(len(rows))} venue{"s" if len(rows) != 1 else ""}.</p>'
                      f'<ol class="pg-list bf-list">{lis}</ol><p class="pg-mut"><a href="{more}">Full ranking</a> · <a href="/map?dish={gid}">On the map</a></p></div>')
    if len(panels) < 3:
        return ''
    return (f'<section id="best-for"><div class="wrap"><h2 class="pg-h2">Best for&hellip;</h2><p class="pg-mut" style="margin:-6px 0 12px">Pick a dish or drink to see where guests in {E(place)} go for it.</p>'
            f'<div class="bf"><div class="bf-tabs pg-chips" role="group" aria-label="Dish or drink">{"".join(tabs)}</div>{"".join(panels)}</div></div></section>'
            '<script src="/best-for.js" defer></script>')



import sketch as _sk
_SK = json.load(open(os.path.join(ROOT, 'tools/data/city-sketches.json'), encoding='utf-8'))['cities']


OM_CREDIT = ('<p class="pg-mut" style="font-size:12px;margin-top:10px">From the <a href="https://www.offmenupodcast.co.uk/restaurants" rel="noopener">Recommended Restaurants list</a> '
             'of the Off Menu podcast with Ed Gamble and James Acaster, &copy; Plosive. Dishes picked on air from <a href="https://offmenurecs.com/" rel="noopener">Off Menu Recs</a>, '
             'a fan project. An outside source, never counted in Dream Menu figures. Dream Menu is not affiliated with the show.</p>')


def om_card(c, vs, n=15, wide=True):
    """Off Menu podcast picks for a city: who recommended each place on the show, its cuisine and the dishes picked on air."""
    if not vs:
        return ''
    rows = []
    for v in vs[:n]:
        o = v['om']; g = o.get('g') or []
        dishes, seen = [], set()
        for p in (o.get('p') or []):
            for d in p[2]:
                key = ' '.join(sorted(set(re.findall(r'[a-z]+', d.lower())) - {'with', 'and', 'the', 'of', 'a'}))[:40]
                if key and key not in seen and not any(key in k2 or k2 in key for k2 in seen):
                    seen.add(key); dishes.append(d)
        dishes = dishes[:3]
        eps = sorted({p[1] for p in (o.get('p') or [])})
        meta = ' · '.join(x for x in [E(o.get('cu') or ''), E(', '.join(g[:3]) + (f' and {len(g) - 3} more' if len(g) > 3 else ''))] if x)
        rows.append(f'<li><div class="om-h">{vlink(v)}<span class="om-n">{len(g)} guest{"" if len(g) == 1 else "s"}</span></div>'
                    f'<div class="pg-mut">{meta}{(" · episode" + ("s " if len(eps) > 1 else " ") + ", ".join(map(str, eps[:4]))) if eps else ""}</div>'
                    + (f'<div class="om-d">{"".join(f"<span>{E(d)}</span>" for d in dishes)}</div>' if dishes else '') + '</li>')
    more = f'<p class="pg-mut"><a href="/map">{fmt(len(vs) - n)} more on the map</a> · <a href="/rankings">Rank them all</a></p>' if len(vs) > n else '<p class="pg-mut"><a href="/rankings">Off Menu rankings</a></p>'
    return (f'<div class="card{" ct-wide" if wide else ""} om-card" id="off-menu"><h2>Recommended on the Off Menu podcast</h2>'
            f'<p class="pg-mut" style="margin-top:-4px">{fmt(len(vs))} place{"s" if len(vs) != 1 else ""} in {E(c)} recommended by guests on the podcast, most recommended first.</p>'
            f'<ol class="om-list">{"".join(rows)}</ol>{more}{OM_CREDIT}</div>')


def city_art(c, co):
    """A fun fact and an original line sketch of the city's skyline, for the guide's header (8 Dec 2026)."""
    k = cslug(c, co); spec = _SK.get(k)
    if not spec:
        return ''
    svg = _sk.skyline(k, [tuple(i) if isinstance(i, list) else i for i in spec['items']], water=spec['water'], label=f'A line sketch of {c}')
    return (f'<p class="ct-fact"><b>Did you know?</b><span>{E(spec["fact"])}</span></p>'
            f'<figure class="ct-sky">{svg}</figure>')


def city_page(c, co):
    M, vs = _cm[(c, co)], [v for v in _bc[(c, co)] if v.get('y') != 'area' and v.get('s') != 'closed']
    deep, tot = M['g'] >= DEEP_G, sum(v['m'] for v in vs) or 1
    pc = lambda n: f'{100 * n / tot:.1f}%'
    name = c if co == 'United Kingdom' else f'{c}, {co}'
    aw_n = sum(1 for v in vs if v['i'] in AW)
    # the city's dream menu: the venue most named for each course
    picks = []
    for k, lab in CPICK:
        best = max(vs, key=lambda v: ((v.get('cs') or {}).get(k, 0), v['m']))
        n = (best.get('cs') or {}).get(k, 0)
        if n >= (2 if deep else 1):
            picks.append(f'<article><span>{lab}</span><h3>{vlink(best)}</h3><p>Known for {E((best.get("k") or [["its cooking"]])[0][0].lower())}</p><small>{100 * n / max(1, sum((x.get('cs') or {}).get(k, 0) for x in vs)):.1f}% of {lab.lower()} mentions here</small></article>')
    top = vs[:15 if deep else 10]
    top_html = bars([(vlink(v), v['m']) for v in top], fmtv=pc)
    gems = sorted([v for v in vs if v not in vs[:10] and (v.get('cs') or {}).get('h', 0) >= 2], key=lambda v: -(v['cs']['h']))[:8]
    gems_html = ''.join(f'<li>{vlink(v)} <span class="pg-mut">{E((v.get("k") or [[""]])[0][0])}</span></li>' for v in gems)
    _lv = _bl.get((c, co), [])
    list_html = (f'<div class="card"><h2>Also on Dream Menu&rsquo;s list</h2><p class="pg-mut" style="margin-top:-4px">{fmt(len(_lv))} place{"s" if len(_lv) != 1 else ""} in {E(c)} {"are" if len(_lv) != 1 else "is"} saved on Dream Menu&rsquo;s list '
                 f'but not yet named by a guest, so {"they are" if len(_lv) != 1 else "it is"} not counted above.</p><ul class="pg-list">'
                 + ''.join(f'<li>{vlink(v)}</li>' for v in _lv[:12]) + '</ul>'
                 + (f'<p class="pg-mut"><a href="/map">{fmt(len(_lv) - 12)} more on the map</a></p>' if len(_lv) > 12 else '') + '</div>') if _lv else ''
    _ov = _omc.get((c, co), [])
    om_html = om_card(c, _ov)
    # what this city names more than everywhere else (points of share), deep markets only
    over = ''
    if deep:
        ck = {}
        for v in vs:
            for k, n in v.get('k') or []:
                ck[k] = ck.get(k, 0) + n
        ct = sum(ck.values()) or 1
        rows = sorted(((100 * n / ct - 100 * (_allk[k] - n) / max(1, _allt - ct), k, 100 * n / ct) for k, n in ck.items() if n >= 8 and k != 'Other'), reverse=True)
        up, dn = [r for r in rows if r[0] > 0][:5], [r for r in rows[::-1] if r[0] < 0][:3]
        if up:
            over = ('<div class="card"><h2>What ' + E(c) + ' names more than everywhere else</h2>'
                    + _vi(f'Each figure is the gap, in percentage points, between a food’s share of {c}’s venue mentions and its share everywhere else. Plus means {c} names it more.\nShares keep a big city and a small one comparable. Gaps under a point or two are not worth acting on.')
                    + '<ol class="pg-idx">' + ''.join(f'<li>{E(k)}<span>+{d:.1f} pts ({s:.1f}% here)</span></li>' for d, k, s in up) + '</ol>'
                    + ('<p class="pg-mut">Named less here: ' + ', '.join(f'{E(k).lower()} ({d:.1f} pts)' for d, k, s in dn) + '.</p>' if dn else '') + '</div>')
    awv = [v for v in vs if v['i'] in AW][:6]
    aw_html = ('<div class="card"><h2>Where guests and guides agree</h2><ol class="pg-list">' + ''.join(f'<li>{vlink(v)} <span class="pg-mut">{E(AW[v["i"]]["a"][0])}</span></li>' for v in awv)
               + '</ol><p class="pg-mut"><a href="/map">All award winners</a></p></div>') if awv else ''
    qs = []
    for v in vs[:12]:
        keys = [w for w in re.findall(r"[a-z0-9']+", slugify(v['n']).replace('-', ' ')) if len(w) >= 4 and w not in STOP]
        for cc, t in v.get('q') or []:
            if keys and any(k in slugify(t).replace('-', ' ') for k in keys) and 40 < len(t) < 240:
                qs.append(f'<blockquote class="quote">{E(t)}<small>Guest answer, {E(COURSE.get(cc, cc).lower())}</small></blockquote>')
                break
    others = ''.join(f'<a class="pg-chip" href="/city/{cslug(*k)}">{E(k[0])}</a>' for k in CITIES if k != (c, co))
    early = '' if deep else f'<p class="pg-early"><b>Early signal.</b> {M["g"]} guest{" has" if M["g"] == 1 else "s have"} named venues in {E(c)} so far. Read this as a list of pointers, not a ranking. <a href="/take-part">Add your dream menu</a>.</p>'
    lede = (f'{fmt(M["g"])} food-led guests have named {fmt(len(vs))} places in {E(c)} as part of their dream menu. These are the ones they name most, the hidden gems, and what sets the city’s taste apart.'
            if deep else f'The places in {E(c)} that Dream Menu guests name when asked for their dream menu.')
    body = f'''<section class="pg-hero"><div class="wrap">
  <p class="eyebrow"><a href="/cities">City guides</a> · {E(co if co != "United Kingdom" else (M.get("na") or co))}</p>
  <h1>Where {E(c)}&rsquo;s foodies <em>eat</em></h1>
  <p class="lede">{lede}</p>{early}
  <div class="pg-facts"><div><b>{fmt(M["g"])}</b><span>guests</span></div><div><b>{fmt(len(vs))}</b><span>venues named</span></div><div><b>{100 * tot / max(1, D["meta"]["mentions"]):.1f}%</b><span>of all mentions</span></div><div><b>{aw_n}</b><span>hold a guide award</span></div>{f'<div><b>{fmt(len(_ov))}</b><span><a href="#off-menu">Off Menu picks</a></span></div>' if _ov else ''}</div>
  <p class="pg-mut"><a href="#best-for">Best for seafood, cocktails and more</a> · {(f'<a href="/map?transit=1#city-{c.lower()}-united-kingdom">Open {E(c)} on the map, with {TRANSIT_WORDS[c]}</a>' if c in TRANSIT_WORDS else f'<a href="/map">Open {E(c)} on the map</a>')} · <a href="/rankings?market={quote(M['id'])}">Rankings</a></p>
  {city_art(c, co)}
</div></section>
{('<section><div class="wrap"><h2 class="pg-h2">The ' + E(c) + ' dream menu</h2><p class="pg-mut" style="margin:-6px 0 12px">The venue guests name most for each course.</p><div class="ct-menu">' + ''.join(picks) + '</div></div></section>') if len(picks) >= 3 else ''}
{best_for(vs, c, M['id'], min_v=2 if deep else 1)}
<section><div class="wrap pg-grid">
  <div class="card ct-wide"><h2>Most named in {E(c)}</h2>{_vi(f'Each bar is a venue’s share of all venue mentions in {c}. One guest can name several venues, so this measures how often a place comes to mind, not how good it is.' + ('' if deep else chr(10) + 'With few guests so far, the order can change with a handful of interviews.'))}{top_html}</div>
  {om_html}
  {('<div class="card"><h2>Hidden gems and next stops</h2><p class="pg-mut" style="margin-top:-4px">Outside the top ten, named by guests as a gem or the place they want to try next.</p><ol class="pg-list">' + gems_html + '</ol></div>') if gems else ''}
  {over}
  {aw_html}
  {list_html}
</div></section>
{__import__('r26').glasgow_depth() if (c, co) == ('Glasgow', 'United Kingdom') else ''}
{('<section><div class="wrap"><h2 class="pg-h2">In guests&rsquo; words</h2><div class="pg-quotes">' + ''.join(qs[:4]) + '</div></div></section>') if qs else ''}
<section><div class="wrap pg-grid">
  <div class="card"><h2>Run a venue in {E(c)}?</h2><p>See how {E(c)}&rsquo;s taste differs from other cities, and check whether your venue has a page.</p><p><a class="go" href="/analysis/cities">Every city&rsquo;s appetite</a> · <a class="go" href="/operators">Operator toolkit</a></p></div>
  {('<div class="card"><h2>By neighbourhood</h2><div class="pg-chips">' + AREA_CHIPS[(c, co)] + '</div></div>') if AREA_CHIPS.get((c, co)) else ''}
  <div class="card"><h2>Other city guides</h2><div class="pg-chips">{others}</div></div>
</div>{SRC}</section>'''
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Where {c}’s foodies eat', 'numberOfItems': len(top),
          'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': v['n'], 'url': f'{SITE}/venue/{vslug(v)}' if v['i'] in HAS_PAGE else f'{SITE}/map#venue-{v["i"]}'} for i, v in enumerate(top, 1)]}
    return page(f'/city/{cslug(c, co)}', f'Where {c}’s foodies eat: {len(vs)} places named | Dream Menu',
                f'The restaurants, bars and cafes in {name} that {M["g"]} Dream Menu guests name most: the city’s dream menu course by course, hidden gems and award holders.', body, ld)


# neighbourhoods: postcode districts grouped into the areas people actually use. Only venues with a confirmed address count.
AREAS = {('Glasgow', 'United Kingdom'): [('City Centre and Merchant City', ['G1', 'G2']), ('Finnieston and Charing Cross', ['G3']), ('West End', ['G11', 'G12', 'G20']),
                                         ('Woodlands and St George’s Cross', ['G4']), ('Southside', ['G41', 'G42', 'G43', 'G44', 'G46']), ('East End and Dennistoun', ['G31', 'G40'])],
         ('Edinburgh', 'United Kingdom'): [('Old Town', ['EH1']), ('New Town', ['EH2']), ('Stockbridge and the West End', ['EH3']), ('Leith and Leith Walk', ['EH6', 'EH7']),
                                           ('Southside, Bruntsfield and Morningside', ['EH8', 'EH9', 'EH10'])]}
_pcd = lambda v: (re.search(r'\b((?:G|EH)\d{1,2})\s?\d[A-Z]{2}\b', v.get('ad') or '') or [None, None])[1]
aslug = lambda c, a: slugify(f'{c} {a}')
AREA_V = {}
for _ck, _lst in AREAS.items():
    for _an, _ds in _lst:
        _vs = [v for v in _bc.get(_ck, []) if v.get('y') != 'area' and v.get('s') != 'closed' and v.get('p') == 'exact' and _pcd(v) in _ds]
        if len(_vs) >= 8:
            AREA_V[(_ck, _an)] = _vs
AREA_CHIPS = {ck: ''.join(f'<a class="pg-chip" href="/area/{aslug(ck[0], an)}">{E(an)}</a>' for (c2, an) in AREA_V if c2 == ck) for ck in AREAS}


def area_page(ck, an):
    c, vs = ck[0], AREA_V[(ck, an)]
    tot, ctot = sum(v['m'] for v in vs) or 1, sum(v['m'] for v in _bc[ck]) or 1
    pc = lambda n: f'{100 * n / tot:.1f}%'
    picks = []
    for k, lab in CPICK[:4]:
        best = max(vs, key=lambda v: ((v.get('cs') or {}).get(k, 0), v['m']))
        n = (best.get('cs') or {}).get(k, 0)
        if n >= 2:
            picks.append(f'<article><span>{lab}</span><h3>{vlink(best)}</h3><p>Known for {E((best.get("k") or [["its cooking"]])[0][0].lower())}</p><small>{100 * n / max(1, sum((x.get('cs') or {}).get(k, 0) for x in vs)):.1f}% of {lab.lower()} mentions here</small></article>')
    gems = sorted([v for v in vs[6:] if (v.get('cs') or {}).get('h', 0) >= 2], key=lambda v: -(v['cs']['h']))[:6]
    kk = {}
    for v in vs:
        for k, n in v.get('k') or []:
            kk[k] = kk.get(k, 0) + n
    kt = sum(kk.values()) or 1
    known = ', '.join(f'{E(k).lower()} ({100 * n / kt:.0f}%)' for k, n in sorted(kk.items(), key=lambda x: -x[1])[:4] if k != 'Other')
    others = ''.join(f'<a class="pg-chip" href="/area/{aslug(c, a2)}">{E(a2)}</a>' for (c2, a2) in AREA_V if c2 == ck and a2 != an)
    body = f"""<section class="pg-hero"><div class="wrap">
  <p class="eyebrow"><a href="/city/{cslug(*ck)}">{E(c)}</a> · Neighbourhood guide</p>
  <h1>{E(an)}: <em>where foodies eat</em></h1>
  <p class="lede">The {len(vs)} places in {E(an)} that Dream Menu guests name most. What they name here: {known}.</p>
  <div class="pg-facts"><div><b>{len(vs)}</b><span>venues named</span></div><div><b>{100 * tot / ctot:.1f}%</b><span>of {E(c)} mentions</span></div><div><b>{sum(1 for v in vs if v["i"] in AW)}</b><span>hold a guide award</span></div></div>
  <p class="pg-mut">Areas follow postcode districts, so edges are approximate, and only venues with a confirmed address are counted.</p>
</div></section>
{('<section><div class="wrap"><h2 class="pg-h2">The ' + E(an) + ' dream menu</h2><div class="ct-menu">' + ''.join(picks) + '</div></div></section>') if len(picks) >= 2 else ''}
{best_for(vs, an, _cm[ck]['id'], min_v=2, n_show=4)}
<section><div class="wrap pg-grid">
  <div class="card ct-wide"><h2>Most named in {E(an)}</h2>{_vi(f'Each bar is a venue’s share of all venue mentions in {an}. It measures how often a place comes to mind, not how good it is.')}{bars([(vlink(v), v['m']) for v in vs[:12]], fmtv=pc)}</div>
  {('<div class="card"><h2>Hidden gems and next stops</h2><ol class="pg-list">' + ''.join(f'<li>{vlink(v)} <span class="pg-mut">{E((v.get("k") or [[""]])[0][0])}</span></li>' for v in gems) + '</ol></div>') if gems else ''}
  <div class="card"><h2>More of {E(c)}</h2><div class="pg-chips">{others}</div><p style="margin-top:12px"><a class="go" href="/city/{cslug(*ck)}">The full {E(c)} guide</a> · <a class="go" href="/map">Map</a></p></div>
</div>{SRC}</section>"""
    return page(f'/area/{aslug(c, an)}', f'{an}, {c}: where foodies eat | Dream Menu',
                f'The {len(vs)} restaurants, bars and cafes in {an}, {c} that Dream Menu guests name most, with the area’s dream menu and hidden gems.', body,
                {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Where foodies eat in {an}, {c}',
                 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': v['n']} for i, v in enumerate(vs[:12], 1)]})


# Early guides (8 Dec 2026, Gordon: "build city guides as placeholders with smaller numbers"): every other city with at
# least EARLY_MIN places between Dream Menu guests and the Off Menu podcast's list. Counts only, no shares: too few guests.
EARLY_MIN = 3
_cset = set(CITIES)
EARLY = sorted([k for k in set(_bc) | set(_omc) if k[0] and k not in _cset
                and len([v for v in _bc.get(k, []) if v.get('y') != 'area']) + len(_omc.get(k, [])) >= EARLY_MIN],
               key=lambda k: (-len(_bc.get(k, [])), -len(_omc.get(k, [])), k[0]))


def early_page(c, co):
    M = _cm.get((c, co)) or {}
    dm = [v for v in _bc.get((c, co), []) if v.get('y') != 'area' and v.get('s') != 'closed']
    om = _omc.get((c, co), [])
    g = M.get('g') or 0
    where = co if co != 'United Kingdom' else (M.get('na') or (dm or om)[0].get('na') or co)
    lede = (f'{fmt(g)} Dream Menu guest{" has" if g == 1 else "s have"} named {fmt(len(dm))} place{"" if len(dm) == 1 else "s"} in {E(c)} so far'
            if dm else f'No Dream Menu guest has named a place in {E(c)} yet')
    lede += (f', and guests on the Off Menu podcast recommend {fmt(len(om))} more.' if om and dm else
             f'. Guests on the Off Menu podcast recommend {fmt(len(om))}.' if om else '.')
    dm_html = ('<div class="card ct-wide"><h2>Named by Dream Menu guests</h2><ol class="pg-list">'
               + ''.join(f'<li>{vlink(v)} <span class="pg-mut">{fmt(v["m"])} mention{"" if v["m"] == 1 else "s"}'
                         f'{(" · " + E((v.get("k") or [[""]])[0][0])) if v.get("k") else ""}</span></li>' for v in dm[:15]) + '</ol></div>') if dm else ''
    om_html = om_card(c, om)
    others = ''.join(f'<a class="pg-chip" href="/city/{cslug(*k)}">{E(k[0])}</a>' for k in CITIES[:12])
    body = f'''<section class="pg-hero"><div class="wrap">
  <p class="eyebrow"><a href="/cities">City guides</a> · {E(where)}</p>
  <h1>Where {E(c)}&rsquo;s foodies <em>eat</em></h1>
  <p class="lede">{lede}</p>
  <p class="pg-early"><b>Early guide.</b> There aren&rsquo;t enough interviews here yet for shares or rankings, so this page lists places rather than ranking them. It fills in as more guests take part. <a href="/take-part">Add your dream menu</a>.</p>
  <div class="pg-facts"><div><b>{fmt(g)}</b><span>guest{"" if g == 1 else "s"}</span></div><div><b>{fmt(len(dm))}</b><span>named by guests</span></div><div><b>{fmt(len(om))}</b><span>Off Menu picks</span></div></div>
  <p class="pg-mut">{(f'<a href="/map?transit=1#city-{c.lower()}-united-kingdom">Open {E(c)} on the map, with {TRANSIT_WORDS[c]}</a>' if c in TRANSIT_WORDS else f'<a href="/map">Open {E(c)} on the map</a>')}{(" · <a href=" + chr(34) + "/rankings?market=" + quote(M["id"]) + chr(34) + ">Rankings</a>") if M.get("id") else ""}</p>
  {city_art(c, co)}
</div></section>
<section><div class="wrap pg-grid">
  {dm_html}
  {om_html}
  <div class="card"><h2>Fuller city guides</h2><div class="pg-chips">{others}</div></div>
</div>{SRC}</section>'''
    return page(f'/city/{cslug(c, co)}', f'Where {c}’s foodies eat: early guide | Dream Menu',
                f'An early guide to {c}: the places Dream Menu guests have named so far, with restaurants recommended on the Off Menu podcast.', body)


cwritten = [city_page(*k) for k in CITIES]
cwritten += [early_page(*k) for k in EARLY]
cwritten += [area_page(ck, an) for (ck, an) in AREA_V]
for fn in glob.glob('area/*.html'):
    if fn not in cwritten:
        os.remove(fn)
for fn in glob.glob('city/*.html'):
    if fn not in cwritten:
        os.remove(fn)
_cards = ''.join(
    f'<a class="ct-card" href="/city/{cslug(*k)}"><b>{E(k[0])}</b><span>{E(k[1] if k[1] != "United Kingdom" else (_cm[k].get("na") or ""))}</span>'
    f'<em>{fmt(len([v for v in _bc[k] if v.get("y") != "area"]))} venues · {fmt(_cm[k]["g"])} guest{"" if _cm[k]["g"] == 1 else "s"}</em>'
    f'<small>{E(_bc[k][0]["n"])} leads</small>{"" if _cm[k]["g"] >= DEEP_G else "<i>Early signal</i>"}</a>' for k in CITIES)
_early_cards = ''.join(
    f'<a class="ct-card" href="/city/{cslug(*k)}"><b>{E(k[0])}</b><span>{E(k[1] if k[1] != "United Kingdom" else ((_cm.get(k) or {}).get("na") or ""))}</span>'
    f'<em>{fmt(len(_bc.get(k, [])))} named · {fmt(len(_omc.get(k, [])))} Off Menu</em><i>Early guide</i></a>' for k in EARLY)
cwritten.append(page('/cities', 'City guides: where foodies eat, city by city | Dream Menu',
    f'{len(CITIES)} city guides and {len(EARLY)} early guides built from Dream Menu interviews: the venues food-led guests name most, hidden gems and what sets each city apart.',
    f'''<section class="pg-hero"><div class="wrap"><p class="eyebrow">Where to eat</p><h1>City guides, <em>by the people who eat there</em></h1>
<p class="lede">No critics and no paid placements. Each guide is built from the venues guests name when asked for their dream menu. Cities appear once guests have named at least {CITY_MIN_V} places there.</p></div></section>
<section><div class="wrap"><div class="ct-grid">{_cards}</div>
<h2 class="pg-h2" style="margin-top:26px">Early guides</h2><p class="pg-mut" style="margin:-6px 0 12px">Cities with too few interviews to rank yet: the places guests have named so far, with Off Menu podcast picks.</p>
<div class="ct-grid">{_early_cards}</div>
<p class="pg-mut">Your city missing or thin? <a href="/take-part">Add your dream menu</a>, or explore every venue on the <a href="/map">map</a>.</p>{SRC}</div></section>''',
    {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Dream Menu city guides', 'url': f'{SITE}/cities'}))
written += cwritten
_css = open('pages.css', encoding='utf-8').read()
_blk = """/* city */
.ct-menu{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:0 22px}
.ct-menu article{border-top:1px solid var(--ink);padding:12px 0 14px;position:relative}
.ct-menu article::before{content:"";position:absolute;top:-1px;left:0;width:40px;height:5px;background:var(--gold)}
.ct-menu span{font:800 11px/1 var(--display);letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.ct-menu h3{font-size:19px;line-height:1.2;margin:8px 0 4px}.ct-menu p{margin:0;font-size:14.5px}.ct-menu small{color:var(--muted);font-size:12.5px}
.ct-wide{grid-column:1/-1}.ct-wide .pg-bars li{grid-template-columns:minmax(0,1fr) 38% 52px}
.pg-early{border-left:3px solid var(--gold);padding:2px 0 2px 12px;font-size:14.5px;max-width:720px}
.ct-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:0 22px;margin-bottom:18px}
.ct-card{display:grid;gap:3px;border-top:1px solid var(--ink);padding:12px 0 16px;text-decoration:none;color:var(--ink);position:relative}
.ct-card b{font:700 21px/1.15 var(--display)}.ct-card span,.ct-card em,.ct-card small{font-style:normal;font-size:13.5px;color:var(--muted)}
.ct-card i{font-style:normal;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.ct-card:hover b{text-decoration:underline}
.bf-tabs{display:none;margin-bottom:12px}.js .bf-tabs{display:flex}
.bf-tabs .pg-chip{cursor:pointer;font:inherit;font-size:13.5px;background:none}
.bf-tabs .pg-chip[aria-pressed="true"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.bf-p{border-top:1px solid var(--ink);padding:12px 0 6px;max-width:720px}.js .bf-p:not(.on){display:none}
.bf-p h3{margin:0 0 2px;font-size:19px}
.bf-list li{display:flex;justify-content:space-between;gap:12px}.bf-n{color:var(--muted);font-variant-numeric:tabular-nums}
/* /city */
"""
open('pages.css', 'w', encoding='utf-8').write(re.sub(r'/\* city \*/.*?/\* /city \*/\n', '', _css, flags=re.S) + _blk)

# ---------------------------------------------------------------- interactive tools: /menu-check and /my-dream-menu
# Public data only: each tracked dish's overall share of its course, the steady staples, and the city index.
def _jsload(fn):
    t = open(fn, encoding='utf-8').read()
    return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]


_TPUB, _AD = _jsload('trend-public.js'), _jsload('analysis-data.js')
_stap = {(x['course'], x['l']) for x in _TPUB['staples']}
_crow = {r['l']: [c['idx'] if not c['thin'] else None for c in r['cells']] for r in _AD['cities']['rows']}
PICK = dict(n=P['n_all'], last=P['last'], markets=_AD['cities']['markets'], courses=[
    dict(k=k, label=P['trends'][k]['label'], base=P['trends'][k]['n'],
         items=[dict(s=slugify(it.get('l') or lab(it['c'])), l=it.get('l') or lab(it['c']), g=it.get('g') or grp(it['c']), p=it['pct'],
                     st=1 if (k, it.get('l') or lab(it['c'])) in _stap else 0, ci=_crow.get(it.get('l') or lab(it['c'])))
                for it in ALL(P['trends'][k]) if (it.get('l') or lab(it['c'])) != 'Other'])
    for k in P['order']])
open('pick-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_venue_pages.py for /menu-check and /my-dream-menu. Public shares only. */\nwindow.DM_PICK='
                                                  + json.dumps(PICK, ensure_ascii=False, separators=(',', ':')) + ';\n')
_TS = '<script src="/pick-data.js"></script>\n<script src="/tools.js" defer></script>'
written.append(page('/menu-check', 'Check my menu against what guests want | Dream Menu',
    f'A free tool for venues: tick the dishes on your menu and see how much of what {fmt(P["n_all"])} food-led guests ask for you already cover, which staples are missing and where the gaps are.',
    f'''<section class="pg-hero"><div class="wrap"><p class="eyebrow">For venues · Free tool</p><h1>Check my menu <em>against what guests want</em></h1>
<p class="lede">Tick what is on your menu. You will see how much of what guests name for each course you already cover, which steady staples are missing, and the biggest gaps. Nothing you tick leaves your browser.</p></div></section>
<section><div class="wrap"><div id="mc" class="tl" data-tool="check"><noscript>This tool needs JavaScript.</noscript></div>{SRC}</div></section>
{_TS}'''))
written.append(page('/my-dream-menu', 'Build your dream menu and see who agrees | Dream Menu',
    f'Pick your dream starter, main, side, dessert and drinks, then see what share of {fmt(P["n_all"])} guests chose the same, which city you eat like, and share your menu.',
    f'''<section class="pg-hero"><div class="wrap"><p class="eyebrow">Food trends · Play</p><h1>Build your <em>dream menu</em></h1>
<p class="lede">Six choices, no wrong answers. Pick one for each course and see how your taste compares with {fmt(P["n_all"])} guests who have answered the same question.</p></div></section>
<section><div class="wrap"><div id="dm" class="tl" data-tool="dream"><noscript>This tool needs JavaScript.</noscript></div>{SRC}</div></section>
{_TS}'''))
_css = open('pages.css', encoding='utf-8').read()
_blk = """/* tools */
.tl{margin:26px 0 18px}
.tl-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(300px,1fr);gap:34px;align-items:start}
@media (max-width:900px){.tl-grid{grid-template-columns:1fr}}
.tl-course{border-top:1px solid var(--ink);padding:12px 0 18px;position:relative}
.tl-course::before{content:"";position:absolute;top:-1px;left:0;width:40px;height:5px;background:var(--gold)}
.tl-course h2{font-size:19px;margin:6px 0 2px}.tl-course p{margin:0 0 10px;font-size:13.5px;color:var(--muted)}
.tl-opts{display:flex;flex-wrap:wrap;gap:8px}
.tl-opt{font:500 14.5px/1.2 var(--body);border:1.5px solid var(--rule-strong);background:var(--card);color:var(--ink);border-radius:4px;padding:9px 12px;cursor:pointer;display:inline-flex;gap:8px;align-items:baseline}
.tl-opt small{color:var(--muted);font-size:12px;font-variant-numeric:tabular-nums}
.tl-opt:hover{border-color:var(--ink)}
.tl-opt[aria-pressed="true"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}.tl-opt[aria-pressed="true"] small{color:inherit;opacity:.7}
.tl-opt:focus-visible{outline:2px solid var(--navy);outline-offset:2px}
.tl-out{position:sticky;top:calc(var(--hh,62px) + 14px);border-top:1px solid var(--ink);padding-top:14px}
.tl-out h2{font-size:22px;line-height:1.2;margin:4px 0 6px}.tl-out h3{font-size:14px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:18px 0 6px}
.tl-big{font:800 54px/1 var(--display);margin:6px 0 2px}.tl-big small{font-size:18px;color:var(--muted);font-weight:600}
.tl-rows{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:7px}
.tl-rows li{display:grid;grid-template-columns:78px minmax(0,1fr) 48px;gap:10px;align-items:center;font-size:14px}
.tl-rows .t{height:9px;background:var(--rule);overflow:hidden}.tl-rows .t i{display:block;height:100%;background:var(--navy)}
.tl-rows .v{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
.tl-list{margin:0;padding-left:18px;font-size:14.5px;display:grid;gap:4px}
.tl-mut{color:var(--muted);font-size:13.5px}
.tl-acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.tl-btn{font:700 14px/1 var(--body);border:1.5px solid var(--ink);background:var(--ink);color:var(--paper);border-radius:99px;padding:11px 16px;cursor:pointer;text-decoration:none}
.tl-btn.alt{background:none;color:var(--ink)}
.tl-lock{border-left:3px solid var(--gold);padding:2px 0 2px 12px;font-size:14px;margin-top:14px}
.tl-picks{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:0}
.tl-picks li{display:grid;grid-template-columns:86px minmax(0,1fr) auto;gap:10px;padding:9px 0;border-bottom:1px solid var(--rule);font-size:15px;align-items:baseline}
.tl-picks span{font:800 11px/1 var(--display);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}.tl-picks b{font-weight:600}.tl-picks em{font-style:normal;font-variant-numeric:tabular-nums;color:var(--muted);font-size:13.5px}
/* /tools */
"""
open('pages.css', 'w', encoding='utf-8').write(re.sub(r'/\* tools \*/.*?/\* /tools \*/\n', '', _css, flags=re.S) + _blk)

# ---------------------------------------------------------------- sitemap
sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'\s*<url><loc>https://www\.dream-menu\.com/(?:venue|trends|badge|city|cities|area|menu-check|my-dream-menu)[^<]*</loc>[^\n]*</url>', '', sm)
add = ''.join(f'\n  <url><loc>{SITE}/{fn[:-5]}</loc><lastmod>{P["last"]}</lastmod></url>' for fn in sorted(written))
sm = sm.replace('\n</urlset>', add + '\n</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print(f'wrote {len(written)} pages: {len(PUBLIC_V)} venues, {len(DISHES)} dishes, trends index, badge')

# the menu audit compares pick-data.js (written above) with tools/data/menu-audit.json, so it runs last
import subprocess, sys
subprocess.run([sys.executable, 'tools/build_menu_audit.py'], check=True)
# the partner rep sheet and market watch read partner/dish-moves.js (written above), so they rebuild here too
subprocess.run([sys.executable, 'tools/build_status.py'], check=True)   # hygiene register and Glasgow licences (keeps the last file if offline)
subprocess.run([sys.executable, 'tools/build_accounts.py'], check=True)
# per-page share images: the pages above are rewritten without them, and the Monday refresh does not call build_og.py itself
subprocess.run([sys.executable, 'tools/build_og.py'], check=True)
