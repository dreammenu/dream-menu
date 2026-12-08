#!/usr/bin/env python3
"""Whole-menu analysis from the respondent-level Responses sheet (6 Dec 2026): how guests pair courses, and where the
trade's dream menu differs from everyone else's, dish by dish.

The site's other data files hold totals, not rows, so this needs a fresh export of four columns of the "MENU RESPONSES"
tab (rows 2 to the last coded row), made through the Google Sheets connector:
  /tmp/audit/rows.json     [{row, course (s m d p), cat}] from columns J, M, P, S (row = sheet row)
  /tmp/audit/groups.json   {row: respondent group} from column AU
  /tmp/audit/catlist.json  the "Category list" tab (A:E), read by the recode helpers
  /tmp/audit/venues.json  {row: {s, m, d, p}} venue named for each course, from columns I, L, O, R (optional)
  /tmp/audit/drinks.json  {row: {v, y}} drink categories from columns V (original drink question, then soft drinks)
                           and Y (alcoholic drink, from 23 Aug 2026) (optional)
  /tmp/audit/ts.json       may be {} (not used here)
Answers are recoded exactly as in tools/rebuild_food_trends.py (the 26 Nov 2026 category audit), so every label matches
partner-data.js; the script checks that each course total agrees with partner-data.js within 3 answers.

Writes tools/data/menu-pairs.json: aggregate counts only, no answers or names. tools/openings.py reads it.
Only pairings with p < 0.01 are kept, because many pairs are tested at once (about 1 in 100 would pass by chance).
Usage: python3 tools/build_menu_pairs.py
"""
import collections, json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
OUT = ROOT + 'tools/data/menu-pairs.json'
P_PAIR, MIN_GROUP, MIN_DISH, MIN_TRADE = 0.01, 12, 9, 25


def ztest(c1, n1, c2, n2):
    if not n1 or not n2:
        return 1.0
    p = (c1 + c2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if 0 < p < 1 else 0
    return 1.0 if se == 0 else math.erfc(abs((c1 / n1 - c2 / n2) / se) / math.sqrt(2))


def recoded():
    cwd = os.getcwd(); os.chdir(ROOT)
    src = open(ROOT + 'tools/rebuild_food_trends.py', encoding='utf-8').read()
    ns = {'__name__': 'rft'}
    exec(compile(src[:src.index('b1281 = ')], 'rebuild_food_trends', 'exec'), ns)
    os.chdir(cwd)
    rec, merged, FAMILY, lab, par, EXCLUDE, P = ns['rec'], ns['merged'], ns['FAMILY'], ns['lab'], ns['par'], ns['EXCLUDE'], ns['P']
    per = collections.defaultdict(dict)
    for r in json.load(open('/tmp/audit/rows.json')):
        k = r['course']
        if not r['cat'] or r['row'] > 1280:
            continue
        c0 = rec.get((k, r['row']), r['cat']); c0 = merged.get(c0, c0) if merged.get(c0) != 'Steak (unspecified cut)' else c0
        c = merged.get(c0, c0); c = FAMILY.get(k, {}).get(c, c)
        if c == 'Other':
            continue
        per[r['row']][k] = (None, None) if c in EXCLUDE else (lab(k, c), par(k, c))
    for k in 'smdp':   # the same answers as the published shares
        n = sum(1 for d in per.values() if k in d)
        assert abs(n - P['trends'][k]['n']) <= 3, (k, n, P['trends'][k]['n'])
    return per, P


def pairs(per, a, b, level, min_n):
    i = 0 if level == 'dish' else 1
    rs = [d for d in per.values() if a in d and b in d and d[a][i] and d[b][i]]
    N = len(rs)
    ca = collections.Counter(d[a][i] for d in rs); cb = collections.Counter(d[b][i] for d in rs)
    cab = collections.Counter((d[a][i], d[b][i]) for d in rs)
    out = []
    for (x, y), n in cab.items():
        if n < min_n:
            continue
        p = ztest(n, ca[x], cb[y] - n, N - ca[x])
        if p < P_PAIR:
            out.append(dict(a=x, b=y, n=n, na=ca[x], within=round(100 * n / ca[x], 1), base=round(100 * cb[y] / N, 1),
                            lift=round(n / (ca[x] * cb[y] / N), 2), p=round(p, 4)))
    return dict(n=N, pairs=sorted(out, key=lambda x: -x['lift']))


def main():
    per, P = recoded()
    G = {int(k): v for k, v in json.load(open('/tmp/audit/groups.json')).items()}
    out = {'built': P['last'], 'source': 'Responses sheet rows to 1280, recoded as partner-data.js', 'p_pair': P_PAIR,
           'pairs': {}, 'trade': []}
    for a, b in (('s', 'm'), ('m', 'd'), ('m', 'p')):
        out['pairs'][a + b] = {'group': pairs(per, a, b, 'group', MIN_GROUP), 'dish': pairs(per, a, b, 'dish', MIN_DISH)}
    # what follows the most-chosen starter group (seafood), and how often starter and main share a food group
    rs = [d for d in per.values() if 's' in d and 'm' in d and d['s'][1] and d['m'][1]]
    cs = collections.Counter(d['s'][1] for d in rs); cm = collections.Counter(d['m'][1] for d in rs)
    sea = [d for d in rs if d['s'][1] == 'Shellfish and squid']
    out['seafood_starter'] = dict(n=len(sea), mains=[[g, n] for g, n in collections.Counter(d['m'][1] for d in sea).most_common(5)])
    out['same_group'] = dict(n=len(rs), same=sum(1 for d in rs if d['s'][1] == d['m'][1]),
                             expected=round(sum(cs[g] * cm[g] for g in cs) / len(rs), 1))
    # trade (Industry) against creators and enthusiasts, dish by dish
    for k in 'smdp':
        T = [d[k] for r, d in per.items() if k in d and G.get(r) == 'Industry']
        O = [d[k] for r, d in per.items() if k in d and G.get(r) in ('Creators', 'Enthusiasts')]
        ct = collections.Counter(x[0] for x in T if x[0]); co = collections.Counter(x[0] for x in O if x[0])
        for l in set(ct) | set(co):
            a, b = ct[l], co[l]
            if a + b < MIN_TRADE:
                continue
            p = ztest(a, len(T), b, len(O))
            out['trade'].append(dict(k=k, l=l, trade=round(100 * a / len(T), 1), others=round(100 * b / len(O), 1),
                                     n_trade=len(T), n_others=len(O), p=round(p, 4)))
    out['trade'].sort(key=lambda x: x['p'])
    out['groups'] = dict(collections.Counter(v for v in G.values() if v))
    # how often an answer names a venue, one count per answer (the venue file can hold two venues for one answer)
    try:
        V = {int(k): v for k, v in json.load(open('/tmp/audit/venues.json')).items()}
        none = {'', 'n/a', 'na', 'none', '-', 'no', 'home', 'homemade', 'my house', 'at home'}
        out['venue_tie'] = {}
        for k in 'smdp':
            rs = [r for r, d in per.items() if k in d]
            t = sum(1 for r in rs if (V.get(r, {}).get(k) or '').strip().lower() not in none)
            out['venue_tie'][k] = dict(n=len(rs), named=t, p=round(100 * t / len(rs), 1))
        dt = collections.defaultdict(lambda: [0, 0])
        for r, d in per.items():
            for k, (l, _) in d.items():
                if l:
                    dt[l][0] += 1
                    dt[l][1] += (V.get(r, {}).get(k) or '').strip().lower() not in none
        out['dish_tie'] = {l: dict(n=a, named=b, p=round(100 * b / a, 1)) for l, (a, b) in dt.items() if a >= 25}
    except OSError:
        pass
    # what guests drink with each main: the alcoholic answer (column Y), or the original single drink answer (column V)
    # when that was an alcoholic or alcohol-free drink. Families come from the Category list tab.
    try:
        DR = {int(k): v for k, v in json.load(open('/tmp/audit/drinks.json')).items()}
        F = {r[2]: r[4] for r in json.load(open('/tmp/audit/catlist.json'))[1:] if len(r) > 4 and r[0] == 'V and Y'}
        ALC = {'Cocktails', 'Wine and fizz', 'Beer and cider', 'Spirits', 'No and low alcohol'}
        fam = {}
        for r, x in DR.items():
            f_ = F.get(x['y']) if x['y'] else None
            if f_ not in ALC:
                f_ = F.get(x['v']) if not x['y'] else None
            if f_ in ALC and r in per and 'm' in per[r]:
                fam[r] = f_
        base = collections.Counter(fam.values()); NB = len(fam)
        rows = []
        for level, i in (('group', 1), ('dish', 0)):
            by = collections.defaultdict(collections.Counter)
            for r, f_ in fam.items():
                key = per[r]['m'][i]
                if key:
                    by[key][f_] += 1
            for key, c in by.items():
                n = sum(c.values())
                if n < 30:
                    continue
                for f_ in ALC:
                    a = c[f_]
                    p = ztest(a, n, base[f_] - a, NB - n)
                    rows.append(dict(level=level, main=key, fam=f_, n=n, k=a, share=round(100 * a / n, 1),
                                     rest=round(100 * (base[f_] - a) / (NB - n), 1), p=round(p, 4)))
        out['drinks'] = dict(n=NB, base={f_: round(100 * base[f_] / NB, 1) for f_ in ALC}, rows=rows)
    except OSError:
        pass
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('menu pairs:', {k: (len(v['group']['pairs']), len(v['dish']['pairs'])) for k, v in out['pairs'].items()},
          '| trade rows', len(out['trade']), 'clear', sum(1 for t in out['trade'] if t['p'] < 0.05))


if __name__ == '__main__':
    main()
