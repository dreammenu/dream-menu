#!/usr/bin/env python3
"""Response fixes from the 11 Dec 2026 venue audit. Run once, before build_weights.py; safe to rerun.

* Duplicate submissions: sheet rows 70 and 971 repeat rows 69 and 970 answer for answer, so they are dropped
  from tools/data/respondent-rows.json, and the sheet interview count (n_sheet), answered count (n), interviews
  per quarter, respondent groups, course card answers and the drink card lose them. The headline total (n_all,
  the latest interview number) is unchanged: it is a numbered series, not a row count.
* Miscoded dishes in the respondent rows (food courses only; the venue links are fixed in
  tools/data/venue-mention-fixes-2026-12-11.json):
    rows 278, 291 (side) and 770 (starter): Ka Pao's oyster mushrooms, coded as oysters -> Mushrooms
    rows 419 (side) and 754 (starter): Ka Pao's shrimp corn ribs, coded as prawns -> Corn ribs / elote
    row 970 (starter): "my mum's leek & potato soup", coded as chips -> Lentil / pea / veg soup
build_weights.py then recomputes every food trend figure from the respondent rows.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools/data')
import category_recodes_2026_11_26 as CR  # noqa: E402

TAG = 'fix_responses_2026_12_11'
DUP = {70: ('2025-Q4', 'Industry', 'Spicy margarita'), 971: ('2026-Q2', 'Enthusiasts', 'Soft drink (other)')}
RECODE = {(278, 'd'): 'Mushrooms', (291, 'd'): 'Mushrooms', (770, 's'): 'Mushrooms',
          (419, 'd'): 'Corn ribs / elote', (754, 's'): 'Corn ribs / elote', (970, 's'): 'Lentil / pea / veg soup'}

SC_FN = 'tools/data/static-counts.json'
SC = json.load(open(SC_FN, encoding='utf-8'))
if TAG in SC['applied']:
    print('already applied'); sys.exit(0)

RR_FN = 'tools/data/respondent-rows.json'
RR = json.load(open(RR_FN, encoding='utf-8'))
dropped = [r for r in RR['rows'] if r['row'] in DUP]
RR['rows'] = [r for r in RR['rows'] if r['row'] not in DUP]
for r in RR['rows']:
    for k in 'smdp':
        raw = RECODE.get((r['row'], k))
        if raw:
            c = CR.MERGE.get((k, raw), raw)
            r[k + 'r'] = raw
            r[k] = CR.FAMILY.get(k, {}).get(c, c)
json.dump(RR, open(RR_FN, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

s = open('partner-data.js', encoding='utf-8').read()
m = re.search(r'window\.DM_PARTNER\s*=\s*', s)
P, end = json.JSONDecoder().raw_decode(s[m.end():])
n = len(dropped)
P['n'] -= n
P['n_sheet'] -= n
q = P['trends']['s']['q']
for row, (qq, g, drink) in DUP.items():
    P['extra']['interviews_q'][q.index(qq)] -= 1
    for grp in P['groups']:
        if grp['g'] == g:
            grp['n'] -= 1
open('partner-data.js', 'w', encoding='utf-8').write(s[:m.end()] + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + s[m.end() + end:])

for k in 'smdp':
    SC['course_card_answers'][k] -= n
dc = SC['drink_card']
dc['n'] -= n
for row, (qq, g, drink) in DUP.items():
    lab = dc['map'].get(drink)
    for r in dc['c']:
        if r[0] == lab:
            r[1] -= 1
dc['c'].sort(key=lambda x: -x[1])
SC['applied'].append(TAG)
json.dump(SC, open(SC_FN, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('dropped rows', [r['row'] for r in dropped], '; recoded', len(RECODE), '; n_sheet', P['n_sheet'], 'n', P['n'])
