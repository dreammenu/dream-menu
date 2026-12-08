#!/usr/bin/env python3
"""Pin venues that had no location, and fold misspellings into the venue they belong to.

  python3 tools/place_unpinned.py tools/data/unpinned-placements-2026-12-08.json && python3 tools/clean_venues.py

'pin' entries get an approximate pin (t='A') at the precision given, a city/country that matches where the place
really is (so market counts follow it out of the guest's home city), and a note saying what the pin stands for.
'merge' pairs are added to tools/data/venue-cleanup.json; clean_venues.py then folds them in and recounts every
market, the headline totals and the partner venue extract. Pinned ids are also listed under 'rename' (with their
display name) so clean_venues.py rewrites their rows in partner/data/venues-base.csv. Safe to rerun.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import add_venues as av  # noqa: E402

spec = json.load(open(sys.argv[1], encoding='utf-8'))
parts = av.load('dm-data.js', 'DM'); D = parts[1]
V = {v['i']: v for v in D['venues']}
n = 0
for vid, p in spec['pin'].items():
    v = V.get(vid)
    if not v:
        continue
    if p['n']:
        v['n'] = p['n']
    v.update(la=p['la'], lo=p['lo'], p=p['p'], t='A', c=p['c'], co=p['co'], cc=p['cc'], r=p['r'],
             na=p['na'] if p['co'] == 'United Kingdom' else '', tw='', no=p['no'])
    v.pop('al', None); v.pop('ar', None)
    if v.get('y') == 'not-venue':
        v.pop('y')
    n += 1
av.save('dm-data.js', 'DM', parts, D)

rules = json.load(open('tools/data/venue-cleanup.json', encoding='utf-8'))
have = {tuple(x) for x in rules['merge']}
rules['merge'] += [list(x) for x in spec['merge'] if tuple(x) not in have]
for vid in spec['pin']:
    if vid in V:
        rules['rename'][vid] = V[vid]['n']
open('tools/data/venue-cleanup.json', 'w', encoding='utf-8').write(json.dumps(rules, indent=1, ensure_ascii=False) + '\n')
print(f'pinned {n}; {len(spec["merge"])} merges queued for clean_venues.py')
