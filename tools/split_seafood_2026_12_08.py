#!/usr/bin/env python3
"""8 Dec 2026: the single Seafood food group is split into three groups a buyer and a chef would recognise.

Gordon: "Seafood still appears as a category when I wanted a clearer split where appropriate. Granularity but clarity."

  Shellfish and squid      scallops, prawns, langoustines, oysters, mussels, clams, crab, lobster, prawn cocktail,
                           prawn toast, squid, calamari, octopus
  Fish                     white fish, salmon, smoked and cured fish, tuna, sushi, sashimi, ceviche, crudo, caviar,
                           fish and chips, fish cakes, whitebait and other fried fish, other fish, Cullen skink
  Seafood platters and mixed  platters and stews, surf and turf, paella, seafood pasta, seafood soups

The mapping lives in tools/data/category_recodes_2026_11_26.py (GROUP2), so a full rebuild keeps it.
This script applies it to the data files that hold the published figures, without a sheet export:
  dm-labels.js          parent group of each seafood category
  partner-data.js       dish 'g', the group series (rebuilt from the dish series; quarterly counts are recovered exactly
                        from the published shares), movers
  tools/data/menu-audit.json   group of each menu line that was coded Seafood
Segment and course-pairing figures need respondent rows (a sheet export), so they keep one combined line, renamed
"Fish and shellfish (all)" so it is never read as a fourth group. Run once; rerunning is harmless.
"""
import collections, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, ROOT + 'tools/data')
from category_recodes_2026_11_26 import SEAFOOD_SPLIT, SHELL, FISH, MIXED, COMBINED  # noqa: E402

OLD = 'Seafood'


def load(fn, var):
    s = open(ROOT + fn, encoding='utf-8').read(); m = re.search(r'window\.' + var + r'\s*=\s*', s)
    obj, end = json.JSONDecoder().raw_decode(s[m.end():]); return s[:m.end()], obj, s[m.end() + end:]


def save(fn, head, obj, tail):
    open(ROOT + fn, 'w', encoding='utf-8').write(head + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + tail)


def ztest(c1, n1, c2, n2):
    if not n1 or not n2: return 1.0
    pp = (c1 + c2) / (n1 + n2); se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return 1.0 if se == 0 else math.erfc(abs((c2 / n2 - c1 / n1) / se) / math.sqrt(2))


# ---- dm-labels.js
h, L, t = load('dm-labels.js', 'DML')
for c, v in L.items():
    if isinstance(v, list) and len(v) > 1 and (v[1] == OLD or c in SEAFOOD_SPLIT):
        v[1] = SEAFOOD_SPLIT.get(c) or (SHELL if re.search(r'prawn|scallop|oyster|crab|lobster|mussel|clam|squid|calamari|langoustine', c, re.I) else FISH)
save('dm-labels.js', h, L, t)

# ---- partner-data.js
h, P, t = load('partner-data.js', 'DM_PARTNER')
early, late = P['method']['early'], P['method']['late']
for k in 'smd':
    T = P['trends'][k]; q, nq = T['q'], T['n_q']
    old = next((g for g in T['groups'] if g['c'] == OLD), None)
    if not old:
        continue
    cnt = lambda it: [round((s or 0) * n / 100) for s, n in zip(it['share'], nq)]
    dishes = {x['c']: x for x in T['all'] + T['few']}
    for lst in (T['cats'], T['all'], T['few']):
        for x in lst:
            if x.get('g') == OLD or x['c'] in SEAFOOD_SPLIT:
                x['g'] = SEAFOOD_SPLIT.get(x['c'], FISH)
    series = collections.defaultdict(lambda: [0] * len(q))
    for x in dishes.values():
        if x['g'] in (SHELL, FISH, MIXED):
            for i, v in enumerate(cnt(x)): series[x['g']][i] += v
    oc = cnt(old)
    assert sum(oc) == old['n'], (k, sum(oc), old['n'])
    rest = [a - sum(series[g][i] for g in (SHELL, FISH, MIXED)) for i, a in enumerate(oc)]
    assert all(r >= 0 for r in rest), (k, rest)   # answers in unranked catch-alls: "other fish"
    for i, r in enumerate(rest): series[FISH][i] += r
    ei = [i for i, x in enumerate(q) if x in early]; li = [i for i, x in enumerate(q) if x in late]
    n1, n2, N = sum(nq[i] for i in ei), sum(nq[i] for i in li), sum(nq)
    def item(c, cn):
        c1, c2 = sum(cn[i] for i in ei), sum(cn[i] for i in li)
        it = dict(c=c, n=sum(cn), pct=round(100 * sum(cn) / N, 1), share=[round(100 * a / b, 1) if b else None for a, b in zip(cn, nq)],
                  early=round(100 * c1 / n1, 1), late=round(100 * c2 / n2, 1))
        it['move'] = round(it['late'] - it['early'], 1); it['p'] = round(ztest(c1, n1, c2, n2), 3); it['sig'] = it['p'] < 0.05
        return it
    floor = min(g['n'] for g in T['groups'])   # groups below the old tenth are not known, so a new one must clear it
    keep = [g for g in T['groups'] if g['c'] != OLD]
    new = [item(g, series[g]) for g in (SHELL, FISH, MIXED) if sum(series[g])]
    keep += [g for g in new if g['n'] >= floor]
    T['groups'] = sorted(keep, key=lambda x: (-x['n'], x['c']))[:10]
    T['seafood'] = {g['c']: g for g in new}   # all three, even when one is outside the top ten
    print(k, 'Seafood', old['n'], '->', [(g['c'], g['n'], g['pct']) for g in new])
mv = []
for k in P['order']:
    tt = P['trends'][k]
    for level, lst in (('Group', tt['groups']), ('Dish', tt['cats'])):
        for it in lst:
            if it['sig']: mv.append(dict(level=level, course=tt['label'], c=it['c'], l=it.get('l') or it['c'], move=it['move'], p=it['p']))
P['movers'] = sorted(mv, key=lambda x: -x['move'])
for s in P['groups']:
    s['top_groups'] = [[COMBINED if g == OLD else g, v] for g, v in s['top_groups']]
save('partner-data.js', h, P, t)

# ---- menu audit
A = json.load(open(ROOT + 'tools/data/menu-audit.json', encoding='utf-8'))
by_label = {v[0]: v[1] for v in L.values() if isinstance(v, list) and len(v) > 1 and v[1] in (SHELL, FISH, MIXED)}
n = 0
for v in A['venues']:
    for d in v['dishes']:
        if d.get('group') == OLD:
            g = by_label.get(d.get('dish'))
            if not g:
                nm = d['name'].lower()
                g = (MIXED if re.search(r'platter|plateau|paella|zuppa|frutti|cioppino|bouillabaisse|surf', nm)
                     else SHELL if re.search(r'prawn|scallop|oyster|crab|lobster|mussel|clam|squid|calamari|octopus|langoustine|shrimp|cockle|razor', nm)
                     else FISH)
            d['group'] = g; n += 1
json.dump(A, open(ROOT + 'tools/data/menu-audit.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('menu lines regrouped', n)

# ---- course pairings: combined until the next sheet export
fn = ROOT + 'tools/data/menu-pairs.json'
s = open(fn, encoding='utf-8').read().replace(f'"{OLD}"', json.dumps(COMBINED))
open(fn, 'w', encoding='utf-8').write(s)
