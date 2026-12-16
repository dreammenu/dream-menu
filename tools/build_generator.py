#!/usr/bin/env python3
"""Insights generator (/generator): pick who you are, why you are here and a subject; get findings and recommendations.

  python3 tools/build_generator.py      (after build_venue_pages.py; before build_nav.py)

Writes partner/generator-data.js (behind sign-in: aggregates only, never a row per person) and generator.html (the open
page: the form and an explanation; results need a sign-in). The wording is in partner/generator.js.

One set of figures with the rest of the site:
  * dishes: tools/data/respondent-rows.json, the coded rows behind the trend data. Shares and ranks for everyone, and
    the late 2025 to since-April comparison (weighted, tested), are read straight from partner-data.js.
  * drinks: the published soft and alcoholic lists in partner-data.js; groups and venues from the coded rows.
  * places: the checked ledgers (venue-ledger.json, gem-ledger.json). Areas use the neighbourhood guides' postcodes.
  * ingredients, praise words, trends, kinds of venue, operator survey: tools/data/generator-rows.json
    (tools/make_generator_rows.py). add_interviews.py does not extend that file, so rerun it after a data refresh.
"""
import collections, html, json, math, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'data'))
from category_recodes_2026_11_26 import DRINK_FAMILY
C = collections.Counter
GROUPS = ['Industry', 'Creators', 'Enthusiasts']
WHO = [''] + GROUPS
COURSE = dict(s='Starter', m='Main', d='Side', p='Dessert', k='Soft drink', a='Alcoholic drink')


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


P, D, DML = load('partner-data.js', 'DM_PARTNER'), load('dm-data.js', 'DM'), load('dm-labels.js', 'DML')
J = lambda fn: json.load(open('tools/data/' + fn, encoding='utf-8'))
G = J('generator-rows.json')
gx = {r['row']: r for r in G['rows']}
R = [dict(r, x=gx.get(r['row'], {})) for r in J('respondent-rows.json')['rows']]
by = {r['row']: r for r in R}
missing = [r['row'] for r in R if r['row'] not in gx]
if missing:
    print('  note:', len(missing), 'interviews have no generator row yet (run tools/make_generator_rows.py)')
VN = {v['i']: v for v in D['venues']}
T = P['trends']
lab = lambda it: it.get('l') or it['c']
q_of = lambda mo: f'{mo[:4]}-Q{(int(mo[5:]) - 1) // 3 + 1}'
EARLY, LATE = set(P['method']['early']), set(P['method']['late'])
REF = {g: sum(r['g'] == g for r in R) / len(R) for g in GROUPS}

# ---------------------------------------------------------------- page links
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', __import__('unicodedata').normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')
DISH_PAGES = {f[:-5] for f in os.listdir('trends')}
def vpage(v):
    for s in (v['i'], re.sub(r'-x$', '', v['i']), slug(f"{v['n']} {v.get('c') or ''}"), slug(v['n'])):
        if os.path.exists(f'venue/{s}.html'):
            return '/venue/' + s
    return ''
LINK = {}
def venue_name(i):
    v = VN[i]
    if i not in LINK:
        LINK[i] = vpage(v)
    return v['n']

# ---------------------------------------------------------------- areas (same postcode districts as the area guides)
src = open('tools/build_venue_pages.py', encoding='utf-8').read()
AREAS = eval(src[src.index('AREAS = {') + 8:src.index('\n_pcd')])
PCD = {d: (c[0], a) for c, lst in AREAS.items() for a, ds in lst for d in ds}
def areas_of(i):
    v = VN.get(i)
    if not v or v.get('y') == 'area' or not v.get('c'):
        return []
    out = [v['c']]
    m = re.search(r'\b((?:G|EH)\d{1,2})\s?\d[A-Z]{2}\b', v.get('ad') or '')
    if m and v.get('p') == 'exact' and m.group(1) in PCD and PCD[m.group(1)][0] == v['c']:
        out.append(f"{v['c']}: {PCD[m.group(1)][1]}")
    return out

# ---------------------------------------------------------------- dish codes: ledger code -> the code trends are counted on
fold = {k: {} for k in 'smdp'}
for k in 'smdp':
    c = collections.defaultdict(C)
    for r in R:
        if r.get(k + 'r') and r.get(k):
            c[r[k + 'r']][r[k]] += 1
    fold[k] = {a: b.most_common(1)[0][0] for a, b in c.items()}
code = lambda k, c: DRINK_FAMILY[k].get(c, c) if k in 'ka' else fold[k].get(c, c)
LED = [x for x in J('venue-ledger.json')['records'] if x['row'] in by and x['venue'] in VN]
GEM = [x for x in J('gem-ledger.json')['records'] if x['row'] in by and x['venue'] in VN]
PUB = {k: {x['c'] for x in T[k]['cats']} for k in 'ka'}
DRINK_SIDE = {}
for k in 'ka':
    for c in PUB[k] | {a for a, b in DRINK_FAMILY[k].items() if b in PUB[k]}:
        DRINK_SIDE[c] = k
plain = {v[0]: c for c, v in DML.items()}        # published label -> category, for sheets that carry labels
for r in R:
    r['dr'] = {(DRINK_SIDE[c], code(DRINK_SIDE[c], c)) for c in r['x'].get('dk', []) if c in DRINK_SIDE}
    r['places'], r['gems'] = {}, []
for x in LED:
    k = x['course']
    if k in 'ka' and code(k, x['dish']) not in PUB[k]:
        o = 'a' if k == 'k' else 'k'
        k = o if code(o, x['dish']) in PUB[o] else k
    by[x['row']]['places'].setdefault((k, code(k, x['dish'])), set()).add(x['venue'])
for x in GEM:
    by[x['row']]['gems'].append(x['venue'])
for r in R:
    r['allv'] = {v for s in r['places'].values() for v in s} | set(r['gems'])
    r['ar'] = {a for v in r['allv'] for a in areas_of(v)}
    r['ing'] = {t for x in r['x'].get('i', {}).values() for t in x}


# ---------------------------------------------------------------- statistics
def ztest(p1, n1, p2, n2):
    if not n1 or not n2:
        return 1.0
    pp = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return 1.0 if se == 0 else math.erfc(abs(p2 - p1) / se / math.sqrt(2))


def pool(rows, hit):
    """Share weighted to the survey's respondent mix, and the effective sample (as build_weights.py)."""
    n = len(rows)
    cnt = C(r['g'] for r in rows)
    w = {g: min(3.0, REF[g] / (cnt[g] / n)) if cnt[g] else 0 for g in GROUPS}
    ws = [w[r['g']] for r in rows]
    return (sum(a for a, r in zip(ws, rows) if hit(r)) / sum(ws), sum(ws) ** 2 / sum(a * a for a in ws)) if n else (0, 0)


def movement(base, hit):
    e, l = [r for r in base if q_of(r['mo']) in EARLY], [r for r in base if q_of(r['mo']) in LATE]
    if len(e) < 50 or len(l) < 50:
        return None
    (a, na), (b, nb) = pool(e, hit), pool(l, hit)
    p = ztest(a, na, b, nb)
    a, b = round(100 * a, 1), round(100 * b, 1)
    return [a, b, round(b - a, 1), int(p < .05)]


top = lambda c, n=6, lo=1: [[a, b] for a, b in sorted(c.items(), key=lambda x: (-x[1], str(x[0]))) if b >= lo][:n]
pct = lambda a, b: round(100 * a / b, 1) if b else 0


def groups(base, hit):
    out, ns = [], []
    for g in GROUPS:
        b = [r for r in base if r['g'] == g]
        m = sum(map(hit, b))
        out.append([pct(m, len(b)), m]); ns.append(len(b))
    i = max(range(3), key=lambda i: out[i][0])
    m, n = out[i][1], ns[i]
    M, N = sum(x[1] for x in out) - m, sum(ns) - n
    lead = i if m >= 5 and n and N and m / n > M / N and ztest(M / N, N, m / n, n) < .01 else -1   # leads the other two together, p < 0.01
    return out, lead


def pairs(base_all, mt, skip):
    out = []
    for k in 'smdp':
        if k == skip:
            continue
        allr = [r for r in base_all if r.get(k) and r[k] != 'Other']
        m = [r for r in mt if r.get(k) and r[k] != 'Other']
        ca, cm = C(r[k] for r in allr), C(r[k] for r in m)
        for c, n in cm.items():
            rest, nr = ca[c] - n, len(allr) - len(m)
            if n < 5 or nr < 30 or c not in NAME[k]:
                continue
            lift = (n / len(m)) / (ca[c] / len(allr))
            p = ztest(rest / nr, nr, n / len(m), len(m))
            if lift >= 1.4 and p < .01:
                out.append([f'{NAME[k][c]} ({COURSE[k].lower()})', round(lift, 1), n])
    return sorted(out, key=lambda x: -x[1] * math.sqrt(x[2]))[:4]


# the published dish names, per course, for everything with at least 5 answers
ITEMS, NAME = {}, {}
for k in 'smdpka':
    seen = {}
    for it in T[k]['cats'] + (T[k].get('all') or []) + (T[k].get('few') or []):
        if it['c'] != 'Other' and it['n'] >= 5 and it['c'] not in seen:
            seen[it['c']] = it
    ITEMS[k] = sorted(seen.values(), key=lambda x: (-x['n'], lab(x)))
    NAME[k] = {c: lab(it) for c, it in seen.items()}

OUT, OPT = {}, []
def emit(focus, group, key, label, n, per_who, **extra):
    OPT.append([focus, group, key, label, n])
    OUT[focus + '|' + key] = dict(extra, l=label, w=per_who)


def block(allrows, base_f, hit, places=None, ar=None, ing=None, pk=None, more=None, rankf=None):
    """One subject's figures for everyone and for each respondent group."""
    res = {}
    for g in WHO:
        rows = [r for r in allrows if not g or r['g'] == g]
        base = [r for r in rows if base_f(r)]
        mt = [r for r in base if hit(r)]
        o = dict(n=len(mt), b=len(base), p=pct(len(mt), len(base)))
        if rankf:
            c = C(x for r in base for x in rankf(r))
            if len(mt):
                o['r'], o['of'] = 1 + sum(v > len(mt) for v in c.values()), len(c)
        if mt:
            if places:
                o['pl'] = [[venue_name(a), b, LINK[a]] for a, b in top(C(v for r in mt for v in places(r)), 6, 2)]
            if ar:
                c = C(a for r in mt for a in {x for v in ar(r) for x in areas_of(v)} if ':' in a or a not in ('Glasgow', 'Edinburgh'))
                o['ar'] = top(c, 5, 2)
            if ing:
                o['ig'] = top(C(t for r in mt for t in ing(r)), 6, 2)
            if pk is not None and len(mt) >= 15:
                o['pr'] = pairs(rows, mt, pk)
            if more:
                o.update(more(rows, mt))
        res[g[:1]] = {k: v for k, v in o.items() if v not in ([], None)}
    return res


def finish(per, base, hit, mv='calc'):
    per['']['g'], per['']['lead'] = groups(base, hit)
    if mv == 'calc':
        mv = movement(base, hit) if per['']['n'] >= 10 else None
    if mv:
        per['']['mv'] = mv
    return per


# ---------------------------------------------------------------- dishes and drinks
for k in 'smdp':
    base_f = lambda r, k=k: bool(r.get(k)) and r[k] != 'Other'
    base = [r for r in R if base_f(r)]
    for it in ITEMS[k]:
        c = it['c']
        hit = lambda r, k=k, c=c: r[k] == c
        pl = lambda r, k=k, c=c: r['places'].get((k, c), ())
        own = lab(it).lower()
        w = block(R, base_f, hit, pl, pl, lambda r, k=k, own=own: [t for t in r['x'].get('i', {}).get(k, []) if t.lower() not in own and own not in t.lower()], k, rankf=lambda r, k=k: [r[k]])
        assert w['']['n'] == it['n'] and w['']['b'] == T[k]['n'] and abs(w['']['p'] - it['pct']) < .051, (k, c, w[''], it['n'], it['pct'])
        finish(w, base, hit, [it['early'], it['late'], it['move'], int(it['sig'])] if it.get('early') is not None and it['n'] >= 10 else None)
        s = slug(lab(it))
        emit('dish', COURSE[k] + 's', k + '|' + s, lab(it), it['n'], w, c=COURSE[k], u='/trends/' + s if s in DISH_PAGES else '')
dr_gap = []
for k in 'ka':
    for i, it in enumerate(ITEMS[k]):
        c = it['c']
        base_f = lambda r: bool(r['x'].get('dk')) and set(r['x']['dk']) != {'Other'}
        hit = lambda r, k=k, c=c: (k, c) in r['dr']
        pl = lambda r, k=k, c=c: r['places'].get((k, c), ())
        w = block(R, base_f, hit, pl, pl, None, k)
        dr_gap.append((lab(it), it['n'], w['']['n']))
        for g in GROUPS:                       # one drink question was asked for most of the series, so groups use all who named a drink
            w[g[:1]].pop('r', None)
        w[''].update(n=it['n'], b=T[k]['n'], p=it['pct'], r=1 + sum(x['n'] > it['n'] for x in ITEMS[k]), of=len(ITEMS[k]))
        finish(w, [r for r in R if base_f(r)], hit, [it['early'], it['late'], it['move'], int(it['sig'])])
        s = slug(lab(it))
        emit('drink', COURSE[k] + 's', k + '|' + s, lab(it), it['n'], w, c=COURSE[k], u='/trends/' + s if s in DISH_PAGES else '')

# ---------------------------------------------------------------- ingredients
FIELD = dict(s='Starters', m='Mains', d='Sides', p='Desserts', k='Drinks', a='Drinks', u='Guilty pleasures', h='Home cooking')
cnt = C(t for r in R for t in r['ing'])
for t, n in sorted(cnt.items()):
    if n < 10:
        continue
    hit = lambda r, t=t: t in r['ing']
    def more(rows, mt, t=t):
        wh = C(f for r in mt for f in {FIELD[k] for k, x in r['x'].get('i', {}).items() if t in x})
        ds = C(NAME[k][r[k]] for r in mt for k in 'smdp' if t in r['x'].get('i', {}).get(k, []) and r.get(k) in NAME[k])
        return dict(wh=top(wh), ds=top(ds, 6, 2))
    def pl(r, t=t):
        return {v for (k, c), vs in r['places'].items() if t in r['x'].get('i', {}).get(k, []) and (k in 'ka' or len(vs) == 1) for v in vs}
    w = block(R, lambda r: True, hit, pl, pl, more=more, rankf=lambda r: r['ing'])
    w['']['ch'] = [sum(t in c for c in G['chefs']), len(G['chefs'])]
    # over time: food answers only. The drink question became two in August 2026, so drink mentions rose for that reason alone
    fhit = lambda r, t=t: any(t in x for f, x in r['x'].get('i', {}).items() if f not in 'ka')
    fn = sum(map(fhit, R))
    mv = movement(R, fhit) if fn >= 10 and fn >= .9 * n else None
    emit('ingredient', 'Ingredients', slug(t), t, n, finish(w, R, hit, mv), c='Ingredient')

# ---------------------------------------------------------------- areas
ac = C(a for r in R for a in r['ar'])
for a, n in sorted(ac.items(), key=lambda x: (-x[1], x[0])):
    if n < 10:
        continue
    hit = lambda r, a=a: a in r['ar']
    inA = lambda v, a=a: a in areas_of(v)
    city = a.split(':')[0]
    lvl = (lambda x: ':' in x) if ':' in a else (lambda x: ':' not in x)
    def more(rows, mt, inA=inA):
        ds = C(NAME[k][c] for r in mt for (k, c), vs in r['places'].items() if c in NAME.get(k, {}) and any(map(inA, vs)))
        one = [r for r in mt if len(r['gems']) == 1 and inA(r['gems'][0])]
        return dict(ds=top(ds, 6, 2), ty=top(C(r['x']['t'] for r in one if r['x'].get('t', 'Other') != 'Other'), 5, 2), el=top(C(e for r in one for e in r['x'].get('el', [])), 4, 2))
    w = block(R, lambda r: bool(r['ar']), hit, lambda r, inA=inA: [v for v in r['allv'] if inA(v)], more=more, rankf=lambda r, lvl=lvl: [x for x in r['ar'] if lvl(x)])
    s = slug(a.replace(':', '').replace('’', '-'))
    u = f'/area/{s}' if ':' in a and os.path.exists(f'area/{s}.html') else f'/city/{s}' if os.path.exists(f'city/{s}.html') else ''
    emit('area', 'Glasgow' if city == 'Glasgow' else 'Edinburgh' if city == 'Edinburgh' else 'Elsewhere', s, a + (' (all)' if a in ('Glasgow', 'Edinburgh') else ''), n,
         finish(w, [r for r in R if r['ar']], hit, None), c='District'   # no movement: it would track where guests live, not demand
         if ':' in a else 'City or town', u=u)

# ---------------------------------------------------------------- kinds of venue, praise, food trends
onegem = lambda r: r['gems'] if len(r['gems']) == 1 else ()
for t, n in C(r['x'].get('t') for r in R).most_common():
    if not t or t == 'Other' or n < 10:
        continue
    hit = lambda r, t=t: r['x'].get('t') == t
    base_f = lambda r: r['x'].get('t') not in (None, 'Other')
    w = block(R, base_f, hit, onegem, onegem, None, '', rankf=lambda r: [r['x']['t']])
    emit('venuetype', 'Kinds of venue', slug(t), t, n, finish(w, [r for r in R if base_f(r)], hit), c='Kind of venue')
for t, n in C(e for r in R for e in r['x'].get('el', [])).most_common():
    if n < 10:
        continue
    hit = lambda r, t=t: t in r['x'].get('el', [])
    base_f = lambda r: bool(r['x'].get('rec'))
    more = lambda rows, mt: dict(ty=top(C(r['x']['t'] for r in mt if r['x'].get('t', 'Other') != 'Other'), 5, 2))
    w = block(R, base_f, hit, onegem, onegem, more=more, rankf=lambda r: r['x'].get('el', []))
    emit('element', 'What people praise', slug(t), t, n, finish(w, [r for r in R if base_f(r)], hit), c='What people praise')
NOT = {'No trend to name', 'Happy with trends generally', 'Other'}
for f, side, g, lo in (('x', 'stop', 'Trends people want gone', 10), ('w', 'more', 'Trends people want more of', 5)):
    for t, n in C(r['x'].get(f) for r in R).most_common():
        if not t or t in NOT or n < lo:
            continue
        hit = lambda r, t=t, f=f: r['x'].get(f) == t
        base_f = lambda r, f=f: r['x'].get(f) and r['x'][f] not in NOT
        w = block(R, base_f, hit, rankf=lambda r, f=f: [r['x'][f]])
        emit('trend', g, side + '|' + slug(t), t, n, finish(w, [r for r in R if base_f(r)], hit, 'calc' if f == 'x' else None),
             c='Trend people want gone' if f == 'x' else 'Trend people want more of', side=side)

# ---------------------------------------------------------------- operator survey
def op(rows):
    num = lambda k: [float(r[k]) for r in rows if re.fullmatch(r'\d+(\.\d+)?', str(r[k]).strip()) and float(r[k]) > 0]
    m = lambda x: round(sum(x) / len(x), 1) if x else None
    multi = lambda k, n=6: top(C(x for r in rows for x in r[k].split('|') if x and x != 'None'), n, 2)
    return dict(n=len(rows), worse=round(100 * sum(r['vs_last_year'] in ('Worse', 'Much worse') for r in rows) / len(rows)),
                better=round(100 * sum(r['vs_last_year'] in ('Better', 'Much better') for r in rows) / len(rows)),
                fast=round(100 * sum(r['supplier_prices'] == 'Rising fast' for r in rows) / len(rows)),
                c3=m(num('conf_3m')), c12=m(num('conf_12m')), press=multi('pressures'), act=multi('actions'), sup=multi('support', 5), sig=multi('signals', 5))
PU = G['pulse']
emit('trading', 'Operators', 'all', 'All operators', len(PU), {'': op(PU)}, c='Trading conditions')
L = P['look']
a = OUT['trading|all']['w']['']
assert abs(a['c3'] - L['conf3']) < .06 and abs(a['c12'] - L['conf12']) < .06, ('operator survey differs from partner-data.js', a, L['conf3'], L['conf12'])
for s, n in C(r['segment'] for r in PU).most_common():
    if n >= 10 and s != 'Other':
        emit('trading', 'By type of business', slug(s), s, n, {'': op([r for r in PU if r['segment'] == s])}, c='Trading conditions')

data = dict(n=len(R), n_all=P['n_all'], last=P['last'], opt=OPT, d=OUT)
open('partner/generator-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_generator.py. Partner only (behind sign-in). Aggregates only. */\nwindow.DM_GEN='
    + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('partner/generator-data.js:', len(OPT), 'subjects', dict(C(o[0] for o in OPT)), os.path.getsize('partner/generator-data.js') // 1024, 'KB')
print('  drinks, published count against coded rows:', [x for x in dr_gap if abs(x[1] - x[2]) > 3])

# ---------------------------------------------------------------- the page
E = lambda s: html.escape(s, quote=True)
import datetime as dt
LAST_H = dt.date.fromisoformat(P['last']).strftime('%-d %B %Y')
NALL = f"{P['n_all']:,}"
TITLE = 'Insights generator: findings and recommendations for your role | Dream Menu'
DESC = f'Say who you are, what you need and the dish, drink, ingredient, area or trend you care about. Get findings and recommendations from {NALL} Dream Menu interviews.'
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
h, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
h = re.sub(r'<title>[^<]*</title>', f'<title>{E(TITLE)}</title>', h).replace(' aria-current="true"', '')
for prop, val in (('name="description"', DESC), ('property="og:description"', DESC), ('property="og:title"', TITLE)):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + E(val), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/generator', h)
if '/pages.css' not in h:
    h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/pages.css">', 1)
h = h.replace('</head>', '<link rel="stylesheet" href="/generator.css">\n</head>', 1)
sel = lambda i, opts: f'<select id="{i}"><option value="">Choose one</option>' + ''.join(f'<option value="{a}">{b}</option>' for a, b in opts) + '</select>'
PERSONA = [('operator', 'Restaurant owner, chef or manager'), ('supplier', 'Supplier or distributor'), ('brand', 'Food or drink brand'), ('creator', 'Food creator, PR or marketer'),
           ('investor', 'Investor, landlord or opening a venue'), ('tourism', 'Tourism, events or local authority'), ('lover', 'Food lover')]
REASON = [('menu', 'Plan or refresh a menu'), ('stock', 'Decide what to stock or sell'), ('trends', 'Spot what is rising or falling'), ('content', 'Find content and story ideas'),
          ('location', 'Choose or understand a location'), ('benchmark', 'Benchmark against the best'), ('trading', 'Understand trading conditions'), ('eat', 'Find somewhere great to eat')]
FOCUS = [('dish', 'A dish'), ('drink', 'A drink'), ('ingredient', 'An ingredient'), ('area', 'An area'), ('venuetype', 'A kind of venue'), ('element', 'What people praise (service, value, vibe)'),
         ('trend', 'A food trend'), ('trading', 'Trading conditions')]
QUICK = [('supplier|trends|dish|s|scallops', 'Supplier: is scallop demand moving?'), ('operator|menu|ingredient|truffle', 'Chef: should truffle stay on my menu?'),
         ('investor|location|area|glasgow-southside', 'Opening a venue: Glasgow Southside'), ('creator|content|trend|stop|matcha', 'Creator: the matcha backlash'), ('operator|trading|trading|all', 'Operator: how is trading?')]
for q, _ in QUICK:
    f, key = q.split('|', 3)[2:]
    assert f + '|' + key in OUT, q
body = f'''<main class="pg">
<section class="pg-hero"><div class="wrap"><p class="eyebrow">Insights generator</p><h1>Insights generator <em>for your role</em></h1>
<p class="lede">Say who you are, what you need and what you are interested in. You get what the data says, what to do about it and the evidence behind it, worked out from {NALL} interviews.</p></div></section>
<section id="generate" data-no-fresh><div class="wrap">
<form class="gn-form" id="gn-form" novalidate>
<label for="gn-persona"><span><i>1</i>I am a</span>{sel('gn-persona', PERSONA)}</label>
<label for="gn-reason"><span><i>2</i>I want to</span>{sel('gn-reason', REASON)}</label>
<label for="gn-focus"><span><i>3</i>Give me insights on</span>{sel('gn-focus', FOCUS).replace('<option value="">Choose one</option>', '')}</label>
<label for="gn-item"><span><i>4</i>Specifically</span><select id="gn-item"><option value="">Sign in to choose</option></select></label>
<label for="gn-who"><span>Whose views <small>(optional)</small></span><select id="gn-who"><option value="">Everyone</option><option value="I">Hospitality people</option><option value="C">Food creators</option><option value="E">Food lovers</option></select></label>
<button class="tl-btn" type="submit">Get my insights</button>
</form>
<p class="gn-miss" id="gn-miss" role="alert" hidden>Choose who you are, what you want to do and a subject first.</p>
<div class="gn-quick" role="group" aria-label="Quick starts"><b>Quick starts</b>{''.join(f'<button type="button" class="tl-opt" data-q="{E(a)}">{E(b)}</button>' for a, b in QUICK)}</div>
<div id="gn-out" aria-live="polite"><noscript>This tool needs JavaScript.</noscript></div>
<p class="pg-src">Source: Dream Menu, {NALL} interviews to {LAST_H}; ingredients, areas, kinds of venue and praise from the {len(R):,} on the response sheet. Trading conditions: {len(PU)} operators, 2026 Look Ahead survey. Qualitative fieldwork with a large base, not a representative survey. <a href="/how-it-works">How it works</a></p>
</div></section>
<script src="/partner/generator-data.js" defer></script>
<script src="/generator.js" defer></script>
</main>'''
open('generator.html', 'w', encoding='utf-8').write(h + body + FOOT)
sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'\s*<url><loc>https://www\.dream-menu\.com/generator</loc>[^\n]*</url>', '', sm)
open('sitemap.xml', 'w', encoding='utf-8').write(sm.replace('\n</urlset>', f'\n  <url><loc>https://www.dream-menu.com/generator</loc><lastmod>{P["last"]}</lastmod></url>\n</urlset>'))
print('generator.html written')
