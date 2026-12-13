#!/usr/bin/env python3
"""Move venues to the city their confirmed address is in, then rerun clean_venues.py to recount markets.

  python3 tools/fix_venue_city.py tools/data/venue-city-fixes-2026-12-08.json && python3 tools/clean_venues.py
Corrected names are also queued under 'rename' in venue-cleanup.json so the partner extract rows are rewritten.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import add_venues as av  # noqa: E402

spec = json.load(open(sys.argv[1], encoding='utf-8'))['fix']
parts = av.load('dm-data.js', 'DM'); D = parts[1]
V = {v['i']: v for v in D['venues']}
rules = json.load(open('tools/data/venue-cleanup.json', encoding='utf-8'))
n = 0
for vid, f in spec.items():
    v = V.get(vid)
    if not v:
        continue
    v['c'] = f['c']; v['na'] = f['na']; v['tw'] = ''
    if f.get('la') is not None:
        v['la'] = f['la']; v['lo'] = f['lo']; v['p'] = f.get('p', 'street')   # re-pinned to the confirmed address (13 Dec 2026)
    if f.get('co'):
        v['co'] = f['co']   # venues abroad filed under a UK city (13 Dec 2026)
        v['cc'] = av.CC.get(f['co'], v.get('cc', ''))
    if f.get('no'):
        v['no'] = f['no']
    if f.get('n'):
        v['n'] = f['n']
    rules['rename'][vid] = v['n']   # also makes clean_venues rewrite the partner row
    n += 1
av.save('dm-data.js', 'DM', parts, D)
open('tools/data/venue-cleanup.json', 'w', encoding='utf-8').write(json.dumps(rules, indent=1, ensure_ascii=False) + '\n')
print('moved', n, 'venues to their address city')
