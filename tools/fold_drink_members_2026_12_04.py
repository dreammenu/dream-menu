"""Third audit (4 Dec 2026): fold three drink variants that sat below the published list into their family.
Tommy's margarita into Margarita, Hugo and other spritzes into Spritz (with Aperol), prosecco, cava and sparkling into
Champagne and fizz. Their answers come from a recount of the Responses sheet (tools/data/drink-members-2026-12-04.json:
all answers, and the original-question answers by quarter for the trend lines). Run once, after merge_drink_families.py.
Safe to rerun: a member already in a family's parts is skipped."""
import json, math, re, sys
sys.path.insert(0, 'tools/data')
from category_recodes_2026_11_26 import DRINK_FAMILY, LABEL2, PARTL3
def load(fn, var):
    s = open(fn, encoding='utf-8').read(); m = re.search(r'window\.' + var + r'\s*=\s*', s)
    obj, end = json.JSONDecoder().raw_decode(s[m.end():]); return s[:m.end()], obj, s[m.end() + end:]
def ztest(c1, n1, c2, n2):
    if not n1 or not n2: return 1.0
    pp = (c1 + c2) / (n1 + n2); se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return 1.0 if se == 0 else math.erfc(abs((c2 / n2 - c1 / n1) / se) / math.sqrt(2))
h, P, t_ = load('partner-data.js', 'DM_PARTNER')
RAW = json.load(open('tools/data/drink-members-2026-12-04.json'))
early, late = P['method']['early'], P['method']['late']
t = P['trends']['a']; q, nq, N = t['q'], t['n_q'], t['n']
ei = [i for i, x in enumerate(q) if x in early]; li = [i for i, x in enumerate(q) if x in late]
n1, n2 = sum(nq[i] for i in ei), sum(nq[i] for i in li)
def item(c, n, cq):
    it = dict(c=c, n=n, pct=round(100 * n / N, 1), share=[round(100 * a / b, 1) if b else None for a, b in zip(cq, nq)],
              early=round(100 * sum(cq[i] for i in ei) / n1, 1), late=round(100 * sum(cq[i] for i in li) / n2, 1))
    it['move'] = round(it['late'] - it['early'], 1); it['p'] = round(ztest(sum(cq[i] for i in ei), n1, sum(cq[i] for i in li), n2), 3)
    it['sig'] = it['p'] < 0.05; it['l'] = PARTL3.get(c, c); it['g'] = 'Cocktails' if 'spritz' in c.lower() or 'margarita' in c.lower() else 'Wine and fizz'
    return it
by = {x['c']: x for x in t['cats']}
t.setdefault('parts', {})
for m in ["Tommy's margarita", 'Hugo / limoncello / other spritz', 'Prosecco / cava / sparkling']:
    tgt = DRINK_FAMILY['a'][m]; T = by[tgt]
    parts = t['parts'].get(tgt) or [dict(T, l=T.get('l'))]
    if any(p['c'] == m for p in parts):
        continue
    mi = item(m, RAW[m]['n'], RAW[m]['q'])
    parts = sorted(parts + [mi], key=lambda x: -x['n'])
    t['parts'][tgt] = parts
    T['n'] = sum(p['n'] for p in parts); T['pct'] = round(100 * T['n'] / N, 1)
    T['share'] = [None if all(p['share'][i] is None for p in parts) else round(sum(p['share'][i] or 0 for p in parts), 1) for i in range(len(q))]
    T['early'] = round(sum(p['early'] for p in parts), 1); T['late'] = round(sum(p['late'] for p in parts), 1)
    T['move'] = round(T['late'] - T['early'], 1)
    T['p'] = round(ztest(round(T['early'] * n1 / 100), n1, round(T['late'] * n2 / 100), n2), 3); T['sig'] = T['p'] < 0.05
    T['l'] = LABEL2.get(tgt, T.get('l'))
for p in t['parts'].get('Aperol spritz', []):
    if p['c'] == 'Aperol spritz': p['l'] = 'Aperol spritz'
for p in t['parts'].get('Champagne', []):
    if p['c'] == 'Champagne': p['l'] = 'Champagne'
t['cats'].sort(key=lambda x: -x['n'])
print([(x['l'], x['n'], x['pct']) for x in t['cats']])
mv = []
for k in P['order']:
    tt = P['trends'][k]
    for level, lst in (('Group', tt['groups']), ('Dish', tt['cats'])):
        for it in lst:
            if it['sig']: mv.append(dict(level=level, course=tt['label'], c=it['c'], l=it.get('l') or it['c'], move=it['move'], p=it['p']))
P['movers'] = sorted(mv, key=lambda x: -x['move'])
open('partner-data.js', 'w', encoding='utf-8').write(h + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + t_)


# ---- The home and quarterly "Drink" card (tools/data/static-counts.json) uses the same families (5 Dec 2026):
# Tommy's margarita into Margarita, Hugo and other spritzes into Spritz with Aperol, prosecco, cava and sparkling into
# Champagne and fizz. Same answers, so the base (n) does not change. Idempotent: skipped once Spritz is there.
SCF = 'tools/data/static-counts.json'
SC = json.load(open(SCF, encoding='utf-8'))
dc = SC['drink_card']
rows = {r[0]: r for r in dc['c']}
if 'Spritz' not in rows:
    M = json.load(open('tools/data/drink-members-2026-12-04.json', encoding='utf-8'))
    rows['Margarita'][1] += M["Tommy's margarita"]['n']
    if 'Aperol spritz' in rows:
        rows['Aperol spritz'][0] = 'Spritz'; rows['Aperol spritz'][1] += M['Hugo / limoncello / other spritz']['n']
    if 'Champagne' in rows:
        rows['Champagne'][0] = 'Champagne and fizz'; rows['Champagne'][1] += M['Prosecco / cava / sparkling']['n']
    for k, v in list(dc['map'].items()):
        if v == 'Aperol spritz': dc['map'][k] = 'Spritz'
        if v == 'Champagne': dc['map'][k] = 'Champagne and fizz'
    dc['map'].update({"Tommy's margarita": 'Margarita', 'Hugo / limoncello / other spritz': 'Spritz', 'Prosecco / cava / sparkling': 'Champagne and fizz'})
    dc['c'].sort(key=lambda x: -x[1])
    json.dump(SC, open(SCF, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('static-counts drink card folded:', dc['c'][:12])
