#!/usr/bin/env python3
"""Follow-up to fix_coding_2026_12_14.py (11 Dec 2026): venue names used as ordinary words, found by scanning every
answer for a venue name after "a", "my", "your", "local" and similar, and by reading every answer credited to a venue
whose name is made of everyday words (Corner Shop, Table, Medium Rare, The Pastry Section ...). Run once, after
fix_coding_2026_12_14.py and before build_weights.py; safe to rerun.
  row 1028 drink: "a half pint ... at Table 2 ... in Bearsden Athletic Club" is a table number, not the venue Table
  row 1018 hidden gem: "Mini grill is always a great shout. Medium rare." is how the steak is cooked, not Medium Rare (Ayr)
  row 805 dessert: "I started on a pastry section" is a kitchen station, not The Pastry Section; the dessert itself is a
      custard tart (with ginger crumb and poached pear), coded to pastries
  row 996 main: the dish is Junk's "Ode to Pierre Victoire" at Edinburgh Street Food; "the sizzle and the steak" is
      about street food in general, so the dish is Other, not steak
Writes tools/data/venue-mention-fixes-2026-12-13g.json for fix_venue_mentions.py."""
import json, os, sys
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools/data')
import category_recodes_2026_11_26 as CR  # noqa: E402
TAG = 'fix_coding_2026_12_14b'
SC_FN = 'tools/data/static-counts.json'
SC = json.load(open(SC_FN, encoding='utf-8'))
if TAG in SC['applied']:
    print('already applied'); sys.exit(0)
FOOD = {('p', 805): 'Custard tart / pastel de nata', ('m', 996): 'Other'}
RR_FN = 'tools/data/respondent-rows.json'
RR = json.load(open(RR_FN, encoding='utf-8'))
for r in RR['rows']:
    for k in 'smdp':
        raw = FOOD.get((k, r['row']))
        if raw:
            c = CR.MERGE.get((k, raw), raw); r[k + 'r'] = raw; r[k] = CR.FAMILY.get(k, {}).get(c, c)
json.dump(RR, open(RR_FN, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

LG_FN = 'tools/data/venue-ledger.json'
LG = json.load(open(LG_FN, encoding='utf-8'))
ops = []
for r in LG['records']:
    if r['row'] == 1028 and r['course'] == 'k' and r['venue'] == 'table-gb':
        ops.append(dict(row=1028, op='remove', v='table-gb', c='k', cat=r['dish'], why='"Table 2" is a table number at Bearsden Athletic Club'))
        r['venue'] = None; r['new_place'] = 'Bearsden Athletic Club'
    elif r['row'] == 805 and r['course'] == 'p' and r['venue'] == 'the-pastry-section-x':
        ops.append(dict(row=805, op='remove', v='the-pastry-section-x', c='p', cat=r['dish'], why='"a pastry section" is a kitchen station'))
        r['venue'] = None; r['dish'] = r['dish_label'] = FOOD[('p', 805)]
    elif r['row'] == 996 and r['course'] == 'm' and r['venue'] == 'edinburgh-street-food-edinburgh':
        ops.append(dict(row=996, op='move', v=r['venue'], c='m', to_c='m', cat=r['dish'], to_cat='Other', why="Junk's Ode to Pierre Victoire, not steak"))
        r['dish'] = r['dish_label'] = 'Other'
LG['note'] += ' Follow-up (11 Dec 2026): rows 1028 (Table 2) and 805 (a pastry section) name no venue; row 996 dish is Other (tools/fix_coding_2026_12_14b.py).'
open(LG_FN, 'w', encoding='utf-8').write(json.dumps(LG, ensure_ascii=False, indent=0))

GM_FN = 'tools/data/gem-ledger.json'
GM = json.load(open(GM_FN, encoding='utf-8'))
s0 = json.dumps(GM, ensure_ascii=False)
for r in GM['records']:
    if r['row'] == 1018 and r['venue'] == 'medium-rare-ayr':
        ops.append(dict(row=1018, op='remove', v='medium-rare-ayr', c='h', cat=None, why='"Medium rare." describes the Mini Grill steak'))
GM['records'] = [r for r in GM['records'] if not (r['row'] == 1018 and r['venue'] == 'medium-rare-ayr')]
GM['note'] += ' Row 1018: "Medium rare." describes the Mini Grill steak, so Medium Rare (Ayr) is not credited (11 Dec 2026).'
json.dump(GM, open(GM_FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=0 if s0 else None)

# guest counts for the venues touched: distinct guests across both ledgers
rows = defaultdict(set)
for r in LG['records'] + GM['records']:
    if r.get('venue') and not str(r['venue']).startswith('NEW:'):
        rows[r['venue']].add(r['row'])
assert len(ops) == 4, ops
json.dump(dict(note='Venue names used as ordinary words (11 Dec 2026, tools/fix_coding_2026_12_14b.py).', ops=ops,
               set_guests={v: len(rows[v]) for v in rows}),
          open('tools/data/venue-mention-fixes-2026-12-13g.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
SC['applied'].append(TAG)
json.dump(SC, open(SC_FN, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('applied', len(ops), 'venue fixes and', len(FOOD), 'food recodes')
