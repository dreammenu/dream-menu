#!/usr/bin/env python3
"""Data consistency check (11 Dec 2026, Gordon: "I don't want to be manually identifying them").

Fails (exit 1) when any level of the venue and dish data disagrees with another. Needs no answer text, so it runs
after every build:  python3 tools/check_data.py

  1. venue dish links (dm-cat.js) match the checked venue ledger, dish for dish, at the level the site publishes
  2. every venue's mentions and course split match the two ledgers; guests match distinct guests
  3. every ledger dish is a code used on its course (no starter coded with a side-only code, and so on)
  4. a venue credited for an answer that names one venue carries the answer's food code, unless the venue is named
     for another dish in that answer (listed, read by hand, in tools/fix_coding_2026_12_14.py: KEEP and SET)
  5. every coded food answer has a code (no answered course left blank)
  6. every venue on /rankings with coded dishes shows them (rank-data.js)
"""
import json, os, re, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools/data')
from category_recodes_2026_11_26 import FAMILY, MERGE, DRINK_FAMILY, LABEL2  # noqa: E402
try:
    from category_recodes_2026_11_26 import LABEL as LABEL1
except ImportError:
    LABEL1 = {}


def load(fn, var):
    s = open(fn, encoding='utf-8').read(); m = re.search(r'window\.' + var + r'\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


D, C, LB = load('dm-data.js', 'DM'), load('dm-cat.js', 'DMC'), load('dm-labels.js', 'DML')
RR = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
LED = [r for r in json.load(open('tools/data/venue-ledger.json', encoding='utf-8'))['records'] if r.get('venue')]
GEM = [r for r in json.load(open('tools/data/gem-ledger.json', encoding='utf-8'))['records']
       if r.get('venue') and not str(r['venue']).startswith('NEW:')]
fails = defaultdict(list)

up = {}
for fam in list(FAMILY.values()) + list(DRINK_FAMILY.values()):
    up.update(fam)
up.update({s: d for (k, s), d in MERGE.items()})


def pub(c):
    for _ in range(6):
        c2 = up.get(c, c)
        if c2 == c:
            break
        c = c2
    return LABEL2.get(c, LABEL1.get(c, (LB.get(c) or [c])[0]))


# 1
idx = {v['i']: i for i, v in enumerate(D['venues'])}
led = defaultdict(Counter)
for r in LED:
    led[r['venue']][pub(r['dish'])] += 1
for vid, i in idx.items():
    site = Counter()
    for ci, n in C['v'].get(str(i), []):
        site[pub(C['c'][ci])] += n
    if site != led.get(vid, Counter()) and (site or vid in led):
        fails['1 venue dishes differ from the ledger'].append(f"{D['venues'][i]['n']}: site {dict(site)} ledger {dict(led.get(vid, {}))}")

# 2
cs, rows = defaultdict(Counter), defaultdict(set)
for r in LED + GEM:
    cs[r['venue']][r.get('course') or 'h'] += 1; rows[r['venue']].add(r['row'])
for v in D['venues']:
    if v.get('m', 0) <= 0 and v['i'] not in cs:
        continue
    want = dict(cs.get(v['i'], {}))
    if (v.get('cs') or {}) != want or v.get('m', 0) != sum(want.values()) or v.get('g', 0) != len(rows.get(v['i'], ())):
        fails['2 mentions, courses or guests differ from the ledgers'].append(f"{v['n']}: m={v.get('m')} g={v.get('g')} cs={v.get('cs')} ledger {want}, {len(rows.get(v['i'], ()))} guests")

# 3
vocab = defaultdict(set)
for r in RR:
    for k in 'smdp':
        if r.get(k + 'r'):
            vocab[k].add(r[k + 'r'])
drinks = {c for c, x in LB.items() if len(x) > 1 and x[1] in ('Soft drinks', 'Coffee and tea', 'No and low alcohol', 'Cocktails', 'Wine and fizz', 'Beer and cider', 'Spirits')}
drinks |= set(DRINK_FAMILY['k']) | set(DRINK_FAMILY['a']) | {'Soft drink (other)', 'Other', 'Pepsi', 'French 75 / sparkling cocktails'}
sys.path.insert(0, 'tools')
from dish_keywords import DRINK_P  # noqa: E402  (every drink code the sheet uses)
drinks |= set(DRINK_P)
for r in LED:
    ok = vocab[r['course']] if r['course'] in 'smdp' else drinks
    if r['dish'] not in ok:
        fails['3 ledger dish is not a code used on its course'].append(f"row {r['row']} {r['course']} {r['venue']}: {r['dish']}")

# 4
src = open('tools/fix_coding_2026_12_14.py', encoding='utf-8').read()
grab = lambda name: eval(src[src.index(name + ' = {') + len(name) + 3: src.index('}\n', src.index(name + ' = {')) + 1])
KEEP, SET = grab('KEEP'), grab('SET')
food = {(k, r['row']): r.get(k + 'r') for r in RR for k in 'smdp'}
per = Counter((r['row'], r['course']) for r in LED if r['course'] in 'smdp')
for r in LED:
    k = r['course']
    if k not in 'smdp' or per[(r['row'], k)] != 1 or r['source'] == 'queue+':
        continue
    if (r['row'], k) in KEEP or (r['row'], k, r['venue']) in SET:
        continue
    fc = food.get((k, r['row']))
    if fc and r['dish'] != fc:
        fails['4 single-venue credit differs from the food code'].append(f"row {r['row']} {k} {r['venue']}: venue {r['dish']} / food {fc}")

# 5
for r in RR:
    for k in 'smdp':
        if r.get(k) and not r.get(k + 'r'):
            fails['5 food answer without a code'].append(f"row {r['row']} {k}")

# 6
R = load('rank-data.js', 'DM')
for v in R['venues']:
    coded = [c for c, n in (v.get('k') or []) if c != 'Other']
    if coded and not v.get('d'):
        fails['6 rankings row hides coded dishes'].append(v['n'])

for name in sorted(fails):
    print(f'FAIL {name}: {len(fails[name])}')
    for x in fails[name][:15]:
        print('   ', x)
n = len(D['venues']); m = sum(v.get('m', 0) for v in D['venues'])
print(f'checked {n} venues, {m} mentions, {len(LED)} dish credits, {len(GEM)} hidden-gem credits, {len(RR)} interviews:',
      'all consistent' if not fails else f'{sum(len(x) for x in fails.values())} problems')
sys.exit(1 if fails else 0)
