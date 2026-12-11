#!/usr/bin/env python3
"""Second follow-up to fix_coding_2026_12_14.py (11 Dec 2026), from tools/check_data.py check 3 (a venue credited with
a dish that is not a code on that course). Run once, after fix_coding_2026_12_14b.py and before build_weights.py;
safe to rerun.
  row 181 dessert: "Could I just have an extra slice of Teglia's Porchetta pizza instead?" is a savoury choice in place
      of dessert, not pastries (the bakery is the guest's job); the answer and Teglia's credit are both
      "Savoury instead of dessert"
  row 448 side: the Lodge on Loch Lomond is named for a roast beetroot and butternut squash dish, a roasted veg side
      (the answer itself stays Aubergine, the first dish named)
  row 1288 starter: the Freemasons at Wiswell is named for a slow-cooked ox cheek brioche pie; on the starter list that
      is "Beef (other)" (the answer itself stays Oysters, the first dish named)
  row 1149 alcoholic drink: Caley Bar is named for ceviche, a food, so its drink credit is Other
Writes tools/data/venue-mention-fixes-2026-12-13h.json for fix_venue_mentions.py."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools/data')
import category_recodes_2026_11_26 as CR  # noqa: E402
TAG = 'fix_coding_2026_12_14c'
SC_FN = 'tools/data/static-counts.json'
SC = json.load(open(SC_FN, encoding='utf-8'))
if TAG in SC['applied']:
    print('already applied'); sys.exit(0)

FOOD = {('p', 181): 'Savoury instead of dessert'}
RR_FN = 'tools/data/respondent-rows.json'
RR = json.load(open(RR_FN, encoding='utf-8'))
for r in RR['rows']:
    for k in 'smdp':
        raw = FOOD.get((k, r['row']))
        if raw:
            c = CR.MERGE.get((k, raw), raw); r[k + 'r'] = raw; r[k] = CR.FAMILY.get(k, {}).get(c, c)
json.dump(RR, open(RR_FN, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# (row, course, venue) -> (new dish, reason)
MOVE = {
    (181, 'p', 'teglia-pizza-x'): ('Savoury instead of dessert', 'porchetta pizza in place of dessert'),
    (448, 'd', 'lodge-on-loch-lomond-x'): ('Carrots / roasted veg', 'roast beetroot and butternut squash side'),
    (1288, 's', 'the-freemasons-at-wiswell'): ('Beef (other)', 'ox cheek brioche pie; no pie code on the starter list'),
    (1149, 'a', 'caley-bar-edinburgh'): ('Other', 'named for ceviche, a food, in the drink answer'),
}
LG_FN = 'tools/data/venue-ledger.json'
LG = json.load(open(LG_FN, encoding='utf-8'))
ops = []
for r in LG['records']:
    hit = MOVE.get((r['row'], r['course'], r['venue']))
    if hit:
        ops.append(dict(row=r['row'], op='move', v=r['venue'], c=r['course'], to_c=r['course'], cat=r['dish'], to_cat=hit[0], why=hit[1]))
        r['dish'] = r['dish_label'] = hit[0]
assert len(ops) == len(MOVE), ops
LG['note'] += ' Follow-up (11 Dec 2026): rows 181, 448, 1288 and 1149 credited with a code from their own course (tools/fix_coding_2026_12_14c.py).'
open(LG_FN, 'w', encoding='utf-8').write(json.dumps(LG, ensure_ascii=False, indent=0))

json.dump(dict(note='Venue credits given a code from their own course (11 Dec 2026, tools/fix_coding_2026_12_14c.py).', ops=ops),
          open('tools/data/venue-mention-fixes-2026-12-13h.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
SC['applied'].append(TAG)
json.dump(SC, open(SC_FN, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('applied', len(ops), 'venue fixes and', len(FOOD), 'food recode')
