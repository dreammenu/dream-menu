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
_miss = [r['row'] for r in R if r['row'] not in gx]
if _miss:
    raise SystemExit(f'sheet rows {_miss} are not in generator-rows.json: run tools/make_generator_rows.py --add first')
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

# ---------------------------------------------------------------- evidence for the charts (everyone interviewed)
AU, PICK = load('menu-audit-public.js', 'DM_AUDIT'), load('pick-data.js', 'DM_PICK')
AUR = {(x['course'], x['l']): x for x in AU['rows']}
CI = {(c['k'], i['l']): i['ci'] for c in PICK['courses'] for i in c['items'] if i.get('ci')}
QS = T['s']['q']
DIST = [f'{c[0]}: {a}' for c, lst in AREAS.items() for a, _ in lst]
PARENT = lambda c: (DML.get(c) or [c, 'Other'])[1]


def quarters(base, hit):
    out = []
    for q in QS:
        rows = [r for r in base if q_of(r['mo']) == q]
        if len(rows) < 30:
            out.append(None); continue
        a, n = pool(rows, hit)
        out.append([round(100 * a, 1), round(n), len(rows)])
    return out


def published_q(k, it):
    t = T[k]; neff = t.get('neff_q') or t['n_q']
    return [None if v is None or n < 30 else [v, e, n] for v, e, n in zip(it['share'], neff, t['n_q'])]


def ownership(mt, places):
    c = C(v for r in mt for v in set(places(r)))
    named = sum(bool(places(r)) for r in mt)
    return [named, len(c), [[venue_name(a), b] for a, b in top(c, 3)]] if named >= 10 else None


def districts(mt, places, base_c):
    """District index: the subject's share of placed namings in a district against the same for every answer of its kind."""
    c = C(a for r in mt for a in {x for v in places(r) for x in areas_of(v)} if a in DIST)
    n, N = sum(c.values()), sum(base_c.values())
    return [[c[d], round(100 * (c[d] / n) / (base_c[d] / N)) if base_c[d] >= 20 else None] for d in DIST] if n >= 15 else None


def meal(mt, skip):
    """The likeliest pick for every other course among these people, with everyone's share beside it."""
    out = []
    for k in 'smdp':
        if k == skip:
            continue
        m, b = [r[k] for r in mt if r.get(k) and r[k] != 'Other'], [r[k] for r in R if r.get(k) and r[k] != 'Other']
        c, cb = C(x for x in m if x in NAME[k]), C(b)
        if len(m) < 20 or not c:
            return None
        x, n = sorted(c.items(), key=lambda z: (-z[1], z[0]))[0]
        out.append([COURSE[k], NAME[k][x], pct(n, len(m)), pct(cb[x], len(b)), n])
    return out


# ---------------------------------------------------------------- what people say about it, and what menus print
import statistics as st
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import make_generator_rows as MG
from ranges import RANGE_OF
MA = [v for v in J('menu-audit.json')['venues'] if v.get('dishes') and (VN.get(v['id']) or {}).get('na') == 'Scotland']   # Scottish menus, as in build_menu_audit.py
assert len(MA) == AU['n'], (len(MA), AU['n'])
PRINT = collections.defaultdict(list)
for v in MA:
    for d in v['dishes']:
        PRINT[(d.get('course'), d.get('dish'))].append((str(d.get('name') or '').strip(), d.get('price'), v['name'], v.get('city') or ''))
ALLPRINT = [(k, x) for (k, _), xs in PRINT.items() for x in xs]
WORDS = {**{k: ('i', k) for k in MG.ING}, **{k: ('s', k) for k in MG.STYLE}}
ING_M = {t: sum(bool(rx.search(x[0])) for _, x in ALLPRINT) for t, rx in MG.ING_RE.items()}


def said(mt, ks, f, own, base):
    """Words these people use, with the share of them and the share of every answer to the same question."""
    c = C(t for r in mt for t in {t for k in ks for t in r['x'].get(f, {}).get(k, [])})
    b = C(t for r in base for t in {t for k in ks for t in r['x'].get(f, {}).get(k, [])})
    skip = lambda t: any(w in own for w in t.lower().replace(' or ', ' ').split() if len(w) > 3)
    return [[t, n, pct(n, len(mt)), pct(b[t], len(base))] for t, n in sorted(c.items(), key=lambda x: (-x[1], x[0])) if n >= 3 and not skip(t)][:6] or None


def printed(k, label, mt):
    """How audited menus print and price the dish, and the gap between guests' words and menus' words."""
    xs = PRINT.get((k, label), [])
    if len(xs) < 3:
        return None, None
    pr = sorted((x for x in xs if x[1]), key=lambda x: x[1])
    own = label.lower()
    rows = []
    for t, (f, _) in WORDS.items():
        rx = (MG.ING_RE if f == 'i' else MG.ST_RE)[t]
        if any(w in own for w in t.lower().replace(' and ', ' ').replace(' or ', ' ').split() if len(w) > 3):
            continue
        g = sum(t in r['x'].get('i' if f == 'i' else 'st', {}).get(k, []) for r in mt)
        m = sum(bool(rx.search(x[0])) for x in xs)
        if g >= 3 or m >= 3:
            rows.append([t, pct(g, len(mt)), pct(m, len(xs)), g, m])
    rows.sort(key=lambda x: -max(x[1], x[2]))
    q = [round(x, 2) for x in st.quantiles([x[1] for x in pr], n=4)] if len(pr) >= 4 else None
    step = max(1, len(pr) / 60)
    show = [pr[int(i * step)] for i in range(min(60, len(pr)))]
    return dict(n=len(xs), nv=len({x[2] for x in xs}), q=q, p=[[x[1], x[0][:70], x[2], x[3]] for x in show]) if pr else None, rows[:9] if len(xs) >= 8 and len(mt) >= 10 else None


# 18 Dec 2026 (Gordon: the ingredient and price layers "should all feature in the insights generator"). A dish result now
# carries its typical recipe (what it is usually made of, how it is cooked, the ranges and allergens that follow) and the
# Glasgow to Edinburgh price gap. Both files are written earlier in tools/refresh_all.py; without them a dish simply has neither.
TR, CG = {}, {}
if os.path.exists('tools/data/dish-components.json'):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import build_components as _BC
    for _key, _t in J('dish-components.json').items():
        _k, _code = _key.split('|', 1)
        _core = list(_t['core']); _us = [u for u in _t['usual'] if u not in _core]
        _al = sorted({a for i in _core for a in _BC.V.get(i, ('', '', []))[2]})
        _mn = _BC.main_of(_k, _code, set(_core), _core[0] if _core else None)
        TR[(_k, _code)] = dict(core=_core, mn=[i for i in _core if i in _mn], usual=[u for u in _us if u not in _BC.BASIC], m=_t['method'], al=_al,
                               alu=sorted({a for i in _us for a in _BC.V.get(i, ('', '', []))[2]} - set(_al)), rg=sorted({_BC.V[i][0] for i in _core if i in _BC.V}))
from drink_recipes import DRINKS as DRINK_TR
DLAYERS, DSEEN, PBAND, PCOURSE = {}, {}, {}, {}
if os.path.exists('tools/data/prices-summary.json'):
    PBAND, PCOURSE = J('prices-summary.json').get('bands_by', {}), J('prices-summary.json').get('course', {})
    CG = {(x['c'], x['l']): [round(x['g'], 2), round(x['e'], 2), round(x['d'])] for x in J('prices-summary.json').get('city', [])}

# each food group's share of its course and its trend, as published
GRP = {(k, lab(x)): dict(p=x['pct'], mv=[x['early'], x['late'], x['move'], int(x['sig'])], q=published_q(k, x)) for k in 'smdp' for x in T[k]['groups'] if lab(x) not in ('Other', '')}
OUT, OPT = {}, []
def emit(focus, group, key, label, n, per_who, **extra):
    OPT.append([focus, group, key, label, n])
    OUT[focus + '|' + key] = dict(extra, l=label, w=per_who)


ALLV = {}   # every venue named for a subject, for the sales role's accounts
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
                if not g:
                    ALLV[id(res)] = C(v for r in mt for v in places(r))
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
BASE_D = {k: C(a for r in R for (j, c), vs in r['places'].items() if j == k for a in {x for v in vs for x in areas_of(v)} if a in DIST) for k in 'smdpka'}
BASE_D['*'] = sum(BASE_D.values(), C())
BASE_D['g'] = C(a for r in R for a in {x for v in r['gems'] for x in areas_of(v)} if a in DIST)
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
        s, e = slug(lab(it)), w['']
        mt = [r for r in base if hit(r)]
        e['q'] = published_q(k, it) if it['n'] >= 10 else None
        gname = it.get('g') or PARENT(c)
        if gname and (k, gname) in GRP:
            e['gr'] = gname
        e['own'], e['gd'] = ownership(mt, pl), districts(mt, pl, BASE_D[k])
        e['meal'] = meal(mt, k)
        if it.get('ss') and it['n'] >= 20:
            e['ss'] = [it['ss']['s0'], it['ss']['s1'], int(it['ss']['p'] < .05)]
        a = AUR.get((COURSE[k], lab(it)))
        if a:
            e['su'] = [a['demand'], a['menus'], a['read'], a.get('price')]
        e['ci'] = CI.get((k, lab(it)))
        kinds = T[k]['cuts'] if lab(it) == 'Steak' and T[k].get('cuts') else (T[k].get('parts') or {}).get(c)
        if kinds and len(kinds) > 1:
            e['kd'] = [[lab(x), x['n']] for x in sorted(kinds, key=lambda x: -x['n'])]
        e['st'], e['wy'] = said(mt, k, 'st', lab(it).lower(), base), said(mt, k, 'wy', '', base)
        e['pm'], e['gw'] = printed(k, lab(it), mt)
        e['tr'] = TR.get((k, c))                       # the typical recipe behind the dish (tools/build_components.py)
        e['cg'] = CG.get((k, lab(it)))                 # Glasgow against Edinburgh on the printed price (tools/build_prices.py)
        e['rg'] = RANGE_OF.get(it.get('g') or PARENT(c))
        w[''] = {a: b for a, b in e.items() if b not in (None, [])}
        emit('dish', COURSE[k] + 's', k + '|' + s, lab(it), it['n'], w, c=COURSE[k], u='/trends/' + s if s in DISH_PAGES else '')
        # v140: the same two layers, per dish page, for tools/build_dish_layers.py (partners only, never in page HTML)
        DSEEN[s] = DSEEN.get(s, []) + [(it['n'], k)]
        # a dish named on two courses has one page: the page takes the course most guests name it on
        if s in DISH_PAGES and (e.get('tr') or PBAND.get(k + '|' + lab(it))) and it['n'] >= DLAYERS.get(s, {}).get('n', 0):
            DLAYERS[s] = dict(n=it['n'], l=lab(it), cw=COURSE[k].lower(), cm=(PCOURSE.get(k) or {}).get('a'), tr=e.get('tr'),
                              pb=PBAND.get(k + '|' + lab(it)), cg=e.get('cg'))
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
        s, e = slug(lab(it)), w['']
        mt = [r for r in R if hit(r)]
        e['q'], e['own'], e['gd'], e['meal'] = published_q(k, it), ownership(mt, pl), districts(mt, pl, BASE_D['k'] + BASE_D['a']), meal(mt, '')
        db = [r for r in R if base_f(r)]
        e['st'], e['wy'] = said(mt, 'ka', 'st', lab(it).lower(), db), said(mt, 'ka', 'wy', '', db)
        e['ig2'] = said(mt, 'ka', 'i', lab(it).lower(), db)
        e['rg'] = RANGE_OF.get(it.get('g') or PARENT(c))
        e['tr'] = DRINK_TR.get(s)                      # v147: how the drink is usually made (tools/drink_recipes.py); no price is on file for drinks
        if c in (T[k].get('parts') or {}):
            e['kd'] = [[lab(x), x['n']] for x in sorted(T[k]['parts'][c], key=lambda x: -x['n'])]
        w[''] = {a: b for a, b in e.items() if b not in (None, [])}
        emit('drink', COURSE[k] + 's', k + '|' + s, lab(it), it['n'], w, c=COURSE[k], u='/trends/' + s if s in DISH_PAGES else '')
        if s in DISH_PAGES and e.get('tr') and it['n'] >= DLAYERS.get(s, {}).get('n', 0):
            DSEEN[s] = DSEEN.get(s, []) + [(it['n'], k)]
            DLAYERS[s] = dict(n=it['n'], l=lab(it), cw=COURSE[k].lower(), cm=None, tr=e.get('tr'), pb=None, cg=None, dk=1)

# ---------------------------------------------------------------- ingredients
FIELD = dict(s='Starters', m='Mains', d='Sides', p='Desserts', k='Drinks', a='Drinks', u='Guilty pleasures', h='Home cooking')
cnt = C(t for r in R for t in r['ing'])
CHEESY = {'Cheese', 'Parmesan', 'Mozzarella', 'Burrata', 'Halloumi', 'Feta', "Goat's cheese", 'Ricotta'}   # cheeses count as cheese, so they always go together
CELLS = sum(len(r['x'].get('i', {})) for r in R)
CELLS_T = C(t for r in R for x in r['x'].get('i', {}).values() for t in x)
for t, n in sorted(cnt.items()):
    if n < 10:
        continue
    hit = lambda r, t=t: t in r['ing']
    def more(rows, mt, t=t):
        wh = C(f for r in mt for f in {FIELD[k] for k, x in r['x'].get('i', {}).items() if t in x})
        ds = C(NAME[k][r[k]] for r in mt for k in 'smdp' if r.get(k) in NAME[k] and t.lower() not in NAME[k][r[k]].lower() and t in r['x'].get('i', {}).get(k, []) and r.get(k) in NAME[k])
        return dict(wh=top(wh), ds=top(ds, 6, 2))
    def pl(r, t=t):
        return {v for (k, c), vs in r['places'].items() if t in r['x'].get('i', {}).get(k, []) and (k in 'ka' or len(vs) == 1) for v in vs}
    w = block(R, lambda r: True, hit, pl, pl, more=more, rankf=lambda r: r['ing'])
    w['']['ch'] = [sum(t in c for c in G['chefs']), len(G['chefs'])]
    # over time: food answers only. The drink question became two in August 2026, so drink mentions rose for that reason alone
    fhit = lambda r, t=t: any(t in x for f, x in r['x'].get('i', {}).items() if f not in 'ka')
    fn = sum(map(fhit, R))
    mv = movement(R, fhit) if fn >= 10 and fn >= .9 * n else None
    e = w['']
    if mv:
        e['q'] = quarters(R, fhit)
    e['own'], e['gd'] = ownership([r for r in R if hit(r)], pl), districts([r for r in R if hit(r)], pl, BASE_D['*'])
    # how often it comes up per course, and the ingredients it keeps company with in the same answer
    e['hc'] = [[COURSE[k] if k in COURSE else lb, pct(sum(t in r['x'].get('i', {}).get(k, []) for r in R), nb), sum(t in r['x'].get('i', {}).get(k, []) for r in R)]
               for k, lb, nb in [(k, '', T[k]['n']) for k in 'smdp'] + [('h', 'Home cooking', len(R)), ('u', 'Guilty pleasure', len(R))]]
    co = []
    inn = [set(x) for r in R for f, x in r['x'].get('i', {}).items() if t in x]
    for o, m in C(o for x in inn for o in x if o != t).items():
        if m >= 5 and not {o, t} <= CHEESY and m / len(inn) > CELLS_T[o] / CELLS and ztest(CELLS_T[o] / CELLS, CELLS, m / len(inn), len(inn)) < .01:
            co.append([o, m, round((m / len(inn)) / (CELLS_T[o] / CELLS), 1)])
    # only the answers that name the ingredient: how they describe it, and how often menus print it
    sc, wc, bs, bw, cells = C(), C(), C(), C(), 0
    for r_ in R:
        for f_, x_ in r_['x'].get('i', {}).items():
            if f_ in 'smdp':
                hitc = t in x_; cells += hitc
                for a_ in r_['x'].get('st', {}).get(f_, []): bs[a_] += 1; sc[a_] += hitc
                for a_ in r_['x'].get('wy', {}).get(f_, []): bw[a_] += 1; wc[a_] += hitc
    nb = sum(1 for r_ in R for f_ in r_['x'].get('i', {}) if f_ in 'smdp')
    if cells >= 10:
        e['st'] = [[a_, n_, pct(n_, cells), pct(bs[a_], nb)] for a_, n_ in sc.most_common() if n_ >= 3][:6]
        e['wy'] = [[a_, n_, pct(n_, cells), pct(bw[a_], nb)] for a_, n_ in wc.most_common() if n_ >= 3][:6]
    e['mi'] = [ING_M[t], len(ALLPRINT), round(100 * len({x[2] for _, x in ALLPRINT if MG.ING_RE[t].search(x[0])}) / len(MA))]
    md = C(d_ for (k_, d_), xs_ in PRINT.items() for x_ in xs_ if d_ and t.lower() not in d_.lower() and MG.ING_RE[t].search(x_[0]))
    e['md'] = [[a_, b_] for a_, b_ in md.most_common(6) if b_ >= 2]
    pr_ = [x for _, x in ALLPRINT if x[1] and MG.ING_RE[t].search(x[0])]
    if len(pr_) >= 6:
        pr_.sort(key=lambda x: x[1]); sp = max(1, len(pr_) / 40)
        e['ex'] = [[x[1], x[0][:70], x[2], x[3]] for x in (pr_[int(i * sp)] for i in range(min(40, len(pr_))))]
    e['co'] = sorted(co, key=lambda x: -x[2] * math.sqrt(x[1]))[:8]
    w[''] = {a: b for a, b in e.items() if b not in (None, [])}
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
    s, e = slug(a.replace(':', '').replace('’', '-')), w['']
    mt = [r for r in R if hit(r)]
    cred = [(k, c) for r in R for (k, c), vs in r['places'].items() for v in vs]
    here = [(k, c) for r in R for (k, c), vs in r['places'].items() for v in vs if inA(v)]
    gh, ga = C(PARENT(c) for k, c in here if k in 'smdp' and c != 'Other'), C(PARENT(c) for k, c in cred if k in 'smdp' and c != 'Other')
    nh, na = sum(gh.values()), sum(ga.values())
    if nh >= 30:
        ix = [[x, round(100 * (gh[x] / nh) / (ga[x] / na)), gh[x]] for x in ga if nh * ga[x] / na >= 4 and x not in ('', 'Other', 'Other answers')]
        ix.sort(key=lambda x: -x[1])
        e['gi'] = [x for x in ix if x[2] >= 4][:5] + [x for x in ix[-4:] if x not in ix[:5] and x[1] < 100]
    ch, ca = C(k if k in 'smdp' else 'a' for k, _ in here), C(k if k in 'smdp' else 'a' for k, _ in cred)
    if len(here) >= 30:
        e['cm'] = [[dict(COURSE, a='Drink')[k], pct(ch[k], len(here)), pct(ca[k], len(cred)), ch[k]] for k in 'smdpa']
    dm = []
    for k in 'smdp':
        x = top(C(c for j, c in here if j == k and c in NAME[k]), 1, 2)
        if x:
            dm.append([COURSE[k], NAME[k][x[0][0]], x[0][1]])
    e['dm'] = dm if len(dm) >= 2 else None
    vc = C(v for r in mt for v in r['allv'] if inA(v))
    kf = []
    for v, n_ in top(vc, 8, 2):
        ds = C(NAME[k][c] for r in R for (k, c), vs in r['places'].items() if v in vs and c in NAME.get(k, {}))
        kf.append([venue_name(v), n_, LINK[v], [x[0] for x in top(ds, 3, 1)]])
    e['kf'] = kf
    if nh >= 30:
        miss = [[x, gh[x], round(nh * ga[x] / na, 1)] for x in ga if x not in ('', 'Other', 'Other answers') and nh * ga[x] / na >= 4 and gh[x] <= .5 * nh * ga[x] / na]
        e['ms'] = sorted(miss, key=lambda x: x[1] - x[2])[:4]
    e['own'] = ownership(mt, lambda r, inA=inA: [v for v in r['allv'] if inA(v)])
    if ':' in a:
        e['dz'] = [[d, pct(ac[d], sum(bool(r['ar']) for r in R)), int(d == a)] for d in DIST]
    w[''] = {x: y for x, y in e.items() if y not in (None, [])}
    u = f'/area/{s}' if ':' in a and os.path.exists(f'area/{s}.html') else f'/city/{s}' if os.path.exists(f'city/{s}.html') else ''
    emit('area', 'Glasgow' if city == 'Glasgow' else 'Edinburgh' if city == 'Edinburgh' else 'Elsewhere', s, a + (' (all)' if a in ('Glasgow', 'Edinburgh') else ''), n,
         finish(w, [r for r in R if r['ar']], hit, None), c='District'   # no movement: it would track where guests live, not demand
         if ':' in a else 'City or town', u=u)

# ---------------------------------------------------------------- kinds of venue, praise, food trends
ELS = [x for x, n in C(e for r in R for e in r['x'].get('el', [])).items() if n >= 10]
TYPES = [x for x, n in C(r['x'].get('t') for r in R).items() if x and x != 'Other' and n >= 20]
onegem = lambda r: r['gems'] if len(r['gems']) == 1 else ()
for t, n in C(r['x'].get('t') for r in R).most_common():
    if not t or t == 'Other' or n < 10:
        continue
    hit = lambda r, t=t: r['x'].get('t') == t
    base_f = lambda r: r['x'].get('t') not in (None, 'Other')
    w = block(R, base_f, hit, onegem, onegem, None, '', rankf=lambda r: [r['x']['t']])
    b, e = [r for r in R if base_f(r)], w['']
    mt = [r for r in b if hit(r)]
    e['q'], e['gd'], e['meal'] = quarters(b, hit), districts(mt, onegem, BASE_D['g']), meal(mt, '')
    pr = [[x, pct(sum(x in r['x'].get('el', []) for r in mt), len(mt)), pct(sum(x in r['x'].get('el', []) for r in b), len(b)), sum(x in r['x'].get('el', []) for r in mt)] for x in ELS]
    e['er'] = sorted([x for x in pr if x[3] >= 2], key=lambda x: -x[1])[:6]
    w[''] = {x: y for x, y in e.items() if y not in (None, [])}
    emit('venuetype', 'Kinds of venue', slug(t), t, n, finish(w, b, hit), c='Kind of venue')
for t, n in C(e for r in R for e in r['x'].get('el', [])).most_common():
    if n < 10:
        continue
    hit = lambda r, t=t: t in r['x'].get('el', [])
    base_f = lambda r: bool(r['x'].get('rec'))
    more = lambda rows, mt: dict(ty=top(C(r['x']['t'] for r in mt if r['x'].get('t', 'Other') != 'Other'), 5, 2))
    w = block(R, base_f, hit, onegem, onegem, more=more, rankf=lambda r: r['x'].get('el', []))
    b, e = [r for r in R if base_f(r)], w['']
    e['q'], e['gd'] = quarters(b, hit), districts([r for r in b if hit(r)], onegem, BASE_D['g'])
    tr = [[y, pct(sum(hit(r) for r in b if r['x'].get('t') == y), sum(r['x'].get('t') == y for r in b)), sum(hit(r) for r in b if r['x'].get('t') == y)] for y in TYPES]
    e['tr'] = sorted([x for x in tr if x[2] >= 2], key=lambda x: -x[1])[:8]
    e['ce'] = top(C(x for r in b if hit(r) for x in r['x'].get('el', []) if x != t), 5, 2)
    w[''] = {x: y for x, y in e.items() if y not in (None, [])}
    emit('element', 'What people praise', slug(t), t, n, finish(w, b, hit), c='What people praise')
NOT = {'No trend to name', 'Happy with trends generally', 'Other'}
TV, TVN = {}, {}
for f in 'xw':
    c = C(r['x'].get(f) for r in R if r['x'].get(f) and r['x'][f] not in NOT)
    TVN[f] = sum(c.values()); TV[f] = {t: pct(n, TVN[f]) for t, n in c.items()}
for f, side, g, lo in (('x', 'stop', 'Trends people want gone', 10), ('w', 'more', 'Trends people want more of', 5)):
    for t, n in C(r['x'].get(f) for r in R).most_common():
        if not t or t in NOT or n < lo:
            continue
        hit = lambda r, t=t, f=f: r['x'].get(f) == t
        base_f = lambda r, f=f: r['x'].get(f) and r['x'][f] not in NOT
        w = block(R, base_f, hit, rankf=lambda r, f=f: [r['x'][f]])
        if f == 'x':
            w['']['q'] = quarters([r for r in R if base_f(r)], hit)
        w['']['tv'] = [TV['x'].get(t, 0), TV['w'].get(t, 0)]
        emit('trend', g, side + '|' + slug(t), t, n, finish(w, [r for r in R if base_f(r)], hit, 'calc' if f == 'x' else None),
             c='Trend people want gone' if f == 'x' else 'Trend people want more of', side=side)

# ---------------------------------------------------------------- operator survey
def cross(rows):
    """Of the operators under each pressure (10 or more), the share who have taken each action."""
    S = lambda r, k: set(r[k].split('|'))
    pr = [a for a, b in top(C(x for r in rows for x in S(r, 'pressures') if x), 6, 10)]
    ac = [a for a, b in top(C(x for r in rows for x in S(r, 'actions') if x), 6, 5)]
    if len(pr) < 3:
        return None
    return [pr, ac, [[round(100 * sum(a in S(r, 'actions') for r in rows if p in S(r, 'pressures')) / sum(p in S(r, 'pressures') for r in rows)) for a in ac] for p in pr],
            [sum(p in S(r, 'pressures') for r in rows) for p in pr]]


def op(rows):
    num = lambda k: [float(r[k]) for r in rows if re.fullmatch(r'\d+(\.\d+)?', str(r[k]).strip()) and float(r[k]) > 0]
    m = lambda x: round(sum(x) / len(x), 1) if x else None
    multi = lambda k, n=6: top(C(x for r in rows for x in r[k].split('|') if x and x != 'None'), n, 2)
    return dict(n=len(rows), worse=round(100 * sum(r['vs_last_year'] in ('Worse', 'Much worse') for r in rows) / len(rows)),
                better=round(100 * sum(r['vs_last_year'] in ('Better', 'Much better') for r in rows) / len(rows)),
                fast=round(100 * sum(r['supplier_prices'] == 'Rising fast' for r in rows) / len(rows)),
                vs=[sum(r['vs_last_year'] == x for r in rows) for x in ('Much worse', 'Worse', 'About the same', 'Better', 'Much better', 'Unsure')],
                sp=[sum(r['supplier_prices'] == x for r in rows) for x in ('Rising fast', 'Rising slowly', 'Stable')],
                h3=[num('conf_3m').count(i) for i in range(1, 11)], h12=[num('conf_12m').count(i) for i in range(1, 11)],
                pa=cross(rows), ps=[[a, round(100 * b / len(rows))] for a, b in multi('pressures', 8)],
                c3=m(num('conf_3m')), c12=m(num('conf_12m')), press=multi('pressures'), act=multi('actions'), sup=multi('support', 5), sig=multi('signals', 5))
PU = G['pulse']
emit('trading', 'Operators', 'all', 'All operators', len(PU), {'': op(PU)}, c='Trading conditions')
L = P['look']
a = OUT['trading|all']['w']['']
assert abs(a['c3'] - L['conf3']) < .06 and abs(a['c12'] - L['conf12']) < .06, ('operator survey differs from partner-data.js', a, L['conf3'], L['conf12'])
for s, n in C(r['segment'] for r in PU).most_common():
    if n >= 10 and s != 'Other':
        emit('trading', 'By type of business', slug(s), s, n, {'': op([r for r in PU if r['segment'] == s])}, c='Trading conditions')

# ---------------------------------------------------------------- accounts for the sales role (16 Dec 2026), from the rep sheet
# ac = [name, page, town, tier, reason, kind]: kind k = guests already name it for this, p = strong in the range but not named for it
SELL = load('partner/sell-data.js', 'DM_SELL')
_norm = lambda s: re.sub(r' \(all\)$', '', s or '').lower()
_page = {}
for _i in VN:
    if vpage(VN[_i]):
        _page.setdefault(vpage(VN[_i]).split('/')[-1], _i)
ACC = []
for v in SELL['v']:
    d = [dict(x, r=r) for r, o in v['r'].items() for x in o['s']]
    ACC.append(dict(v, d=sorted(d, key=lambda x: -x['k']), ar=areas_of(_page.get(v['p'], '')) or [v['c']]))
_PROPER = {'Irn', 'Guinness', 'Caesar', 'Scottish', 'British', 'Coke', 'Negroni', 'Aperol', 'Yorkshire', 'Sunday', 'Korean', 'Vietnamese', 'Thai', 'Japanese', 'Italian', 'French', 'Greek', 'Turkish', 'Mexican', 'Spanish', 'Basque', 'Indian', 'Old', 'Victoria', 'Cullen', 'Peking', 'Beef'} - {'Beef'}
_lo = lambda d: d if d.split()[0].strip(',') in _PROPER else d[0].lower() + d[1:]
def acc(v, why, kind):
    return [v['n'], '/venue/' + v['p'], v['c'], v['tier'], why + ('. Check it is still open' if v.get('ch') else ''), kind]
_times = lambda k: 'once' if k == 1 else 'twice' if k == 2 else f'{k} times'
def accounts(o, rng, cos, label, dishes=(), nk=6, np_=6):
    allv, ds, known, pitch = {vpage(VN[i]).split('/')[-1]: n for i, n in ALLV.get(id(o['w']), {}).items() if i in VN}, {_norm(x) for x in dishes}, [], []
    for v in ACC:
        n = allv.get(v['p']) or (0 if dishes else sum(x['k'] for x in v['d'] if _norm(x['d']) == _norm(o['l'])))
        if n:
            known.append((0, n, v['sc'], acc(v, label + ' ' + _times(n), 'k')))
            continue
        s = [x for x in v['d'] if (_norm(x['d']) in ds if dishes else x['r'] == rng)]
        if s:
            b = sorted(s, key=lambda x: (x['co'] not in cos, -x['k']))[0]
            pitch.append((b['co'] in cos, b['k'] if dishes else v['r'][rng]['x'], v['sc'], acc(v, 'Named for ' + _lo(b['d']) + ' ' + _times(b['k']), 'p')))
    f = lambda L, n: [x[3] for x in sorted(L, key=lambda x: (-x[0], -x[1], -x[2], x[3][0]))[:n]]
    return f(known, nk) + f(pitch, np_)
_by = {v['n']: v for v in ACC}
_cut = (__import__('datetime').date.fromisoformat(SELL['status']['extract']) - __import__('datetime').timedelta(days=90)).isoformat()
for k, o in OUT.items():
    f, w = k.split('|')[0], o['w']['']
    if f in ('dish', 'drink'):
        a = accounts(o, w.get('rg'), (o['c'],) if f == 'dish' else ('Drink', 'Soft drink', 'Alcoholic drink'), 'Named for it')
    elif f == 'ingredient':
        a = accounts(o, None, (), 'Named with it', [x[0] for x in (w.get('ds') or [])[:3]] or ['-'])
    elif f == 'area':
        here = [v for v in ACC if _norm(o['l']) in [_norm(x) for x in v['ar']]]
        a = [acc(v, 'Open with ' + _lo(v['d'][0]['d']) + ', named ' + _times(v['d'][0]['k']), 'k') for v in sorted(here, key=lambda v: -v['sc'])[:8]]
        o['an'] = [len(here), sum(v['tier'] == 'A' for v in here)]
        mk = o['l'].split(':')[0]
        nl = sum(x['mk'] == mk and x['d'] >= _cut for x in SELL['leads'])
        if nl:
            o['nl'] = [mk, nl]
    elif f in ('venuetype', 'element'):
        a = [acc(_by[x[0]], 'Open with ' + _lo(_by[x[0]]['d'][0]['d']), 'k') for x in (w.get('pl') or []) if x[0] in _by]
    elif f == 'trading':
        a = [acc(v, 'Open with ' + _lo(v['d'][0]['d']), 'k') for v in sorted(ACC, key=lambda v: -v['sc'])[:8]]
    else:
        a = []
    if a:
        o['ac'] = a

tvs = sorted({*[a for a, b in top(C(TV['x']), 10)], *[a for a, b in top(C(TV['w']), 8)]}, key=lambda t: -(TV['x'].get(t, 0) - TV['w'].get(t, 0)))
data = dict(pr={x['course']: [x['median'], x['lo'], x['hi'], x['n']] for x in AU['prices']}, gr={COURSE[k] + '|' + g: v for (k, g), v in GRP.items()}, n=len(R), n_all=P['n_all'], last=P['last'], opt=OPT, d=OUT, qs=QS, dist=DIST, markets=PICK['markets'],
            tv=[[t, TV['x'].get(t, 0), TV['w'].get(t, 0)] for t in tvs], tvn=[TVN['x'], TVN['w']],
            au={c: [[r['l'], r['demand'], r['menus'], r['read']] for r in AU['rows'] if r['course'] == c] for c in ('Starter', 'Main', 'Side', 'Dessert')}, aun=AU['n'])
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
h = h.replace('</head>', '<link rel="stylesheet" href="/generator.css?v=20261218a">\n</head>', 1)
sel = lambda i, opts: f'<select id="{i}"><option value="">Choose one</option>' + ''.join(f'<option value="{a}">{b}</option>' for a, b in opts) + '</select>'
PERSONA = [('operator', 'Restaurant owner, chef or manager'), ('sales', 'Sales rep or sales team'), ('supplier', 'Supplier or distributor'), ('brand', 'Food or drink brand'), ('creator', 'Food creator, PR or marketer'),
           ('investor', 'Investor, landlord or opening a venue'), ('tourism', 'Tourism, events or local authority'), ('lover', 'Food lover')]
REASON = [('menu', 'Plan or refresh a menu'), ('sell', 'Prepare a sales call or visit'), ('stock', 'Decide what to stock or sell'), ('trends', 'Spot what is rising or falling'), ('content', 'Find content and story ideas'),
          ('location', 'Choose or understand a location'), ('benchmark', 'Benchmark against the best'), ('trading', 'Understand trading conditions'), ('eat', 'Find somewhere great to eat')]
FOCUS = [('dish', 'A dish'), ('drink', 'A drink'), ('ingredient', 'An ingredient'), ('area', 'An area'), ('venuetype', 'A kind of venue'), ('element', 'What people praise (service, value, vibe)'),
         ('trend', 'A food trend'), ('trading', 'Trading conditions')]
QUICK = [('sales|sell|dish|s|scallops', 'Sales rep: who to call about scallops?'), ('supplier|trends|dish|s|scallops', 'Supplier: is scallop demand moving?'), ('operator|menu|ingredient|truffle', 'Chef: should truffle stay on my menu?'),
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
<script src="/generator-charts.js?v=20261216c" defer></script>
<script src="/generator-plays.js?v=20261216c" defer></script>
<script src="/generator.js?v=20261219d" defer></script>
</main>'''
open('generator.html', 'w', encoding='utf-8').write(h + body + FOOT)
# drop a layer that belongs to a course other than the one most guests name the dish on
DLAYERS = {a: b for a, b in DLAYERS.items() if b['n'] == max(x[0] for x in DSEEN[a])}
print('dishes on two courses:', sorted(a for a, b in DSEEN.items() if len(b) > 1 and a in DISH_PAGES))
json.dump(DLAYERS, open('tools/data/dish-layers.json', 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True, indent=0)
sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'\s*<url><loc>https://www\.dream-menu\.com/generator</loc>[^\n]*</url>', '', sm)
open('sitemap.xml', 'w', encoding='utf-8').write(sm.replace('\n</urlset>', f'\n  <url><loc>https://www.dream-menu.com/generator</loc><lastmod>{P["last"]}</lastmod></url>\n</urlset>'))
print('generator.html written')
