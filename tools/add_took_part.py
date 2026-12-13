#!/usr/bin/env python3
"""Puts the venues that took part in Dream Menu on the map (13 Dec 2026).

Run from the repository root:
  python3 tools/add_took_part.py

Reads tools/data/took-part-venues.json. That file lists every venue whose own account, owner,
operator, manager or team member answered a Dream Menu interview, read by hand from MENU RESPONSES
column F (the username) and column G (the guest's introduction), because the venue is often named
only in the introduction. Each venue carries the sheet rows and a role: 'o' (the venue's account,
owner, founder, operator or manager) or 't' (a chef, bartender or other team member).

1. Venues not yet on the map are added through add_venues.py as places with no guest mentions, so
   no count in the analysis changes (the same way as the Google Maps list in add_list_venues.py).
2. Every listed venue gets "tp": "o" or "t" in dm-data.js, and meta.took_part holds the count.
   map.html reads "tp" for the "Took part" filter, the ringed pin and the note in the venue panel.

Safe to rerun: venues already added are skipped and "tp" is rewritten from the file.
No names are stored, only sheet rows.
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SPEC = 'tools/data/took-part-venues.json'


def load(fn, var):
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.' + var + r'\s*=\s*', s)
    obj, end = json.JSONDecoder().raw_decode(s[m.end():])
    return s[:m.end()], obj, s[m.end() + end:]


spec = json.load(open(SPEC, encoding='utf-8'))
with tempfile.TemporaryDirectory() as tmp:
    vf, rf = os.path.join(tmp, 'v.json'), os.path.join(tmp, 'r.json')
    json.dump(dict(new_venues=spec['new_venues'], fix_venues={}, mentions=[]), open(vf, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(dict(rows=[]), open(rf, 'w'))
    subprocess.run([sys.executable, 'tools/add_venues.py', vf, rf], check=True)

head, D, tail = load('dm-data.js', 'DM')
tp = spec['took_part']
byid = {v['i']: v for v in D['venues']}
missing = [k for k in tp if k not in byid]
if missing:
    sys.exit('Not on the map: ' + ', '.join(missing))
for v in D['venues']:
    v.pop('tp', None)
    if v['i'] in tp:
        v['tp'] = tp[v['i']]['role']
D['meta']['took_part'] = len(tp)
D['meta']['took_part_rows'] = len({r for x in tp.values() for r in x['r']})
open('dm-data.js', 'w', encoding='utf-8').write(head + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + tail)
print(f"took part: {len(tp)} venues ({sum(1 for x in tp.values() if x['role'] == 'o')} owner or venue account), "
      f"{D['meta']['took_part_rows']} interviews")
