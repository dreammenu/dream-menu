#!/usr/bin/env python3
"""Respondent-mix weighting and the same-season check for the food trend data (8 Dec 2026).

Run first in the build, before build_intel.py:  python3 tools/build_weights.py

Why: the people interviewed changed over time. In late 2025 about half were content creators and a fifth
worked in hospitality; since spring 2026 nearly half work in hospitality and a quarter are creators. The groups
choose differently (creators name chips and fries 27% of the time, the trade 16%), so an unweighted early-to-recent
comparison partly measures who was asked, not what changed. The early quarters are also autumn and winter only.

What it does, from tools/data/respondent-rows.json (one coded row per interview, no names):
  * weights every quarter, and the early and recent pools, to one fixed mix of respondent groups: the mix of the
    whole survey. Weight = whole-survey share of the group / that period's share of the group, capped at 3.
  * recomputes each food trend item in partner-data.js:
      share, early, late, move, p, sig   weighted (these are what every chart and clear flag reads)
      share_u, early_u, late_u, move_u, p_u, sig_u   the unweighted figures, kept for comparison
      mix     Holds / Mostly respondent mix / Clear once mix is adjusted (only where a flag changes or holds)
      ss      same season, same mix: September to December 2025 against September to December 2026, weighted
    n and pct stay unweighted counts of everyone interviewed (a level, not a comparison over time).
    The tests use the Kish effective sample size of the weighted pool, so weighting never adds confidence.
  * rebuilds the food movers list from the weighted flags (drink movers are left as they are).
  * writes P['weighting']: the reference mix, each quarter's mix, weights and effective size, and what changed.
"""
import json, math, os, re, sys
SEA = {}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAP = 3.0
GROUPS = ['Industry', 'Creators', 'Enthusiasts']
FOOD = 'smdp'
SEASON = (('2025-09', '2025-12'), ('2026-09', '2026-12'))   # the only months observed in both years


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    obj, end = json.JSONDecoder().raw_decode(s[m.end():])
    return s[:m.start()], obj, s[m.end() + end:]


def quarter(mo):
    y, m = mo.split('-')
    return f'{y}-Q{(int(m) - 1) // 3 + 1}'


def r1(x):
    return None if x is None else round(x + 0.0, 1)


def ztest(p1, n1, p2, n2):
    """Two-proportion test on shares (0-1) with effective sample sizes."""
    if not n1 or not n2:
        return 1.0
    pp = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return 1.0 if se == 0 else math.erfc(abs(p2 - p1) / se / math.sqrt(2))


class Pool:
    """Interviews answering one course in one period, weighted to the reference mix."""

    def __init__(self, rows, k, ref):
        self.k = k
        self.rows = [r for r in rows if r.get(k) and r[k] != 'Other']
        n = len(self.rows)
        cnt = {g: sum(1 for r in self.rows if r['g'] == g) for g in GROUPS}
        self.n = n
        self.mix = {g: (cnt[g] / n if n else 0) for g in GROUPS}
        self.w = {g: (min(CAP, ref[g] / self.mix[g]) if self.mix[g] else 0) for g in GROUPS}
        ws = [self.w.get(r['g'], 1.0) for r in self.rows]
        self.sw = sum(ws)
        self.neff = (self.sw ** 2 / sum(x * x for x in ws)) if ws else 0

    def share(self, f, weighted=True):
        if not self.n:
            return None
        if not weighted:
            return sum(1 for r in self.rows if f(r)) / self.n
        return sum(self.w.get(r['g'], 1.0) for r in self.rows if f(r)) / self.sw


def main():
    head, P, tail = load('partner-data.js', 'DM_PARTNER')
    _, L, _ = load('dm-labels.js', 'DML')
    R = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
    for r in R:
        r['q'] = quarter(r['mo'])
    parent = lambda c: (L.get(c) or [c, ''])[1]
    global SEA
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'data'))
    import category_recodes_2026_11_26 as C
    SEA = C.SEAFOOD_SPLIT
    tot = len([r for r in R if r['g'] in GROUPS])
    ref = {g: sum(1 for r in R if r['g'] == g) / tot for g in GROUPS}
    early, late = P['method']['early'], P['method']['late']
    in_s = lambda r, a, b: a <= r['mo'] <= b
    changes, meta_q = [], {}
    for k in FOOD:
        t = P['trends'][k]
        q = t['q']
        pq = [Pool([r for r in R if r['q'] == x], k, ref) for x in q]
        pe, pl = Pool([r for r in R if r['q'] in early], k, ref), Pool([r for r in R if r['q'] in late], k, ref)
        s0 = Pool([r for r in R if in_s(r, *SEASON[0])], k, ref)
        s1 = Pool([r for r in R if in_s(r, *SEASON[1])], k, ref)
        t['n_q'] = [p.n for p in pq]
        t['n'] = sum(t['n_q'])
        t['low'] = [n < P['min_n'] for n in t['n_q']]
        t['neff_q'] = [round(p.neff) for p in pq]
        t['neff_pool'] = [round(pe.neff), round(pl.neff)]
        if k == 'm':   # one course is enough for the per-quarter description (they match within a point)
            for x, p in zip(q, pq):
                meta_q[x] = dict(n=p.n, neff=round(p.neff), mix={g: r1(100 * p.mix[g]) for g in GROUPS}, w={g: round(p.w[g], 2) for g in GROUPS})
        def weigh(it, f, level, report):
            it['n'] = sum(1 for p in pq for r in p.rows if f(r))
            it['pct'] = r1(100 * it['n'] / t['n']) if t['n'] else None
            it['share'] = [r1(100 * p.share(f)) if p.n else None for p in pq]
            it['share_u'] = [r1(100 * p.share(f, False)) if p.n else None for p in pq]
            eu, lu = pe.share(f, False), pl.share(f, False)
            ew, lw = pe.share(f), pl.share(f)
            it['early_u'], it['late_u'] = r1(100 * eu), r1(100 * lu)
            it['move_u'] = r1(it['late_u'] - it['early_u'])
            it['p_u'] = round(ztest(eu, pe.n, lu, pl.n), 3)
            it['sig_u'] = it['p_u'] < 0.05
            it['early'], it['late'] = r1(100 * ew), r1(100 * lw)
            it['move'] = r1(it['late'] - it['early'])
            it['p'] = round(ztest(ew, pe.neff, lw, pl.neff), 3)
            it['sig'] = it['p'] < 0.05
            it['mix'] = ('Holds' if it['sig'] and it['sig_u'] else 'Mostly respondent mix' if it['sig_u']
                         else 'Clear once mix is adjusted' if it['sig'] else None)
            a_, b_ = s0.share(f), s1.share(f)
            it['ss'] = dict(s0=r1(100 * a_), s1=r1(100 * b_), move=r1(100 * (b_ - a_)), n0=s0.n, n1=s1.n,
                            p=round(ztest(a_, s0.neff, b_, s1.neff), 3))
            if report and it['sig'] != it['sig_u']:
                changes.append(dict(l=it.get('l') or it['c'], c=it['c'], course=t['label'], level=level, move_u=it['move_u'],
                                    p_u=it['p_u'], move=it['move'], p=it['p'], verdict=it['mix']))

        for level, lst in (('Group', t['groups']), ('Dish', t['cats']), ('Dish', t.get('all', []))):
            for it in lst:
                c = it['c']
                f = (lambda r, c=c: parent(r[k]) == c) if level == 'Group' else (lambda r, c=c: r[k] == c)
                weigh(it, f, level, lst is not t.get('all'))
        # the finer layers: parts of a dish family and the steak cuts (code before merges), dishes under 10 answers,
        # and the three-way seafood split
        for lst in list((t.get('parts') or {}).values()) + [t.get('cuts', [])]:
            for it in lst:
                weigh(it, lambda r, c=it['c']: r.get(k + 'r') == c, 'Dish', False)
        for it in t.get('few', []):
            weigh(it, lambda r, c=it['c']: r[k] == c, 'Dish', False)
        for name, it in (t.get('seafood') or {}).items():
            weigh(it, lambda r, c=name: parent(r[k]) == c, 'Group', False)
        for lst in (t['groups'], t['cats'], t.get('all', [])):
            lst.sort(key=lambda x: -x['n'])

    # movers: drinks as they were; food from the weighted flags
    food = {P['trends'][k]['label'] for k in FOOD}
    mv = [m for m in P['movers'] if m['course'] not in food]
    for k in P['order']:
        if k not in FOOD:
            continue
        t = P['trends'][k]
        for level, lst in (('Group', t['groups']), ('Dish', t['cats'])):
            for it in lst:
                if it['sig']:
                    mv.append(dict(level=level, course=t['label'], c=it['c'], l=it.get('l') or it['c'], move=it['move'], p=it['p'],
                                   move_u=it['move_u'], mix=it['mix']))
    P['movers'] = sorted(mv, key=lambda x: -x['move'])

    seen, ch = set(), []
    for c in changes:
        key = (c['course'], c['c'], c['level'])
        if key not in seen:
            seen.add(key)
            ch.append(c)
    P['weighting'] = dict(
        built=P.get('built'), groups=GROUPS, cap=CAP,
        ref={g: r1(100 * ref[g]) for g in GROUPS}, n=tot,
        quarters=meta_q,
        season=dict(a='September to December 2025', b='September to December 2026', a_mo=list(SEASON[0]), b_mo=list(SEASON[1])),
        method=('Each quarter, and the early and recent pools, are weighted to the respondent mix of the whole survey '
                f'(Industry {100 * ref["Industry"]:.0f}%, Creators {100 * ref["Creators"]:.0f}%, Enthusiasts {100 * ref["Enthusiasts"]:.0f}%). '
                f'Weights are capped at {CAP:g}. Tests use the effective sample size of the weighted pool.'),
        changes=sorted(ch, key=lambda c: (c['verdict'] != 'Mostly respondent mix', -abs(c['move_u']))))
    open('partner-data.js', 'w', encoding='utf-8').write(head + 'window.DM_PARTNER=' + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + tail)
    print('weights: ref', P['weighting']['ref'], '| movers', len(P['movers']), '| flags changed', len(ch))
    for c in ch:
        print('  ', c['verdict'], '|', c['course'], c['level'], c['l'], c['move_u'], '->', c['move'])


if __name__ == '__main__':
    main()
