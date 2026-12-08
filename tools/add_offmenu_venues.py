#!/usr/bin/env python3
"""Fold Off Menu podcast picks into the venue data where Dream Menu's own coverage is thin (8 Dec 2026).

Gordon: "include the off menu items in all my datasets for less covered cities and venues".

  python3 tools/build_offmenu.py && python3 tools/add_offmenu_venues.py && python3 tools/clean_venues.py

Reads /off-menu.js (built from the Off Menu podcast's Recommended Restaurants list, offmenupodcast.co.uk/restaurants,
(c) Plosive, plus dishes by episode from Off Menu Recs, offmenurecs.com) and:
  * venues Dream Menu guests already named: gain an 'om' field (Off Menu guests, dishes picked on air), every city
  * Off Menu venues in a city that is not a deep Dream Menu market (Glasgow, Edinburgh and London are deep), or in
    a place Dream Menu has no market for: added to dm-data.js as venues with os='om', m=0 and g=0, so they show on
    the map, the city guides and the partner extract, labelled and credited, and never count as a guest mention
  * partner/data/venues-base.csv: a 'source' column, with the Off Menu rows added
Chains are not added (no single location). Safe to rerun: earlier Off Menu rows are removed first.
clean_venues.py then recounts markets and headline totals; meta.listed keeps meaning Dream Menu's own list.
"""
import csv, io, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import add_venues as av  # noqa: E402

CREDIT = 'Off Menu podcast Recommended Restaurants list (offmenupodcast.co.uk/restaurants, Plosive)'
REC = 'dishes from Off Menu Recs (offmenurecs.com)'
s = open('off-menu.js', encoding='utf-8').read()
O = json.loads(s[s.index('{'):s.rindex('}') + 1])
dparts = av.load('dm-data.js', 'DM'); D = dparts[1]
cparts = av.load('dm-cat.js', 'DMC'); C = cparts[1]

V = [v for v in D['venues'] if v.get('os') != 'om']
for v in V:
    v.pop('om', None)
byid = {v['i']: v for v in V}
deep = {(m['n'], m['co']) for m in D['markets'] if m['k'] == 'city' and m.get('so')}
PREC = {'e': 'exact', 'c': 'citycentre', 'r': 'region'}
CC = {'United Kingdom': 'GB', 'United States': 'US'}

def om_info(o):
    rc = o[12]
    return {'i': o[0], 'g': o[8], 'cl': o[9],
            'cu': (rc or {}).get('cu', ''),
            'p': [[p[0], p[1], [d[0] for d in p[2]][:6]] for p in (rc or {}).get('p', [])]}

added, tagged = [], 0
for o in O['places']:
    if o[10] and o[10] in byid:
        byid[o[10]]['om'] = om_info(o); tagged += 1
        continue
    if (o[5], o[6]) in deep:
        continue
    cc = CC.get(o[6]) or next((v['cc'] for v in V if v['co'] == o[6] and v.get('cc')), '')
    v = {'i': 'om-' + o[0], 'n': o[1], 't': 'L' if o[4] == 'e' else 'A', 'p': PREC[o[4]], 'c': o[5], 'cc': cc, 'co': o[6],
         'r': o[14], 'na': o[7] if o[6] == 'United Kingdom' else '', 'tw': '', 'm': 0, 'g': 0, 'la': o[2], 'lo': o[3],
         'os': 'om', 'om': om_info(o),
         'no': ('Address confirmed from the awards layer. ' if o[4] == 'e' else 'The list gives the ' + ('area' if o[4] == 'r' else 'city') + ' only; pinned near its centre. ')
               + 'Source: ' + CREDIT + ('; ' + REC if o[12] else '') + '.'}
    if o[9]:
        v['s'] = 'closed'
    added.append(v)

D['venues'] = V + added            # appended at the end: dm-cat.js is keyed by position, so nothing shifts
C['n'] = len(D['venues'])
av.save('dm-data.js', 'DM', dparts, D)
av.save('dm-cat.js', 'DMC', cparts, C)

# partner venue extract: a source column, Off Menu rows replaced
fn = 'partner/data/venues-base.csv'
rows = list(csv.DictReader(io.StringIO(open(fn, encoding='utf-8-sig').read())))
cols = list(rows[0].keys())
if 'source' not in cols:
    cols.append('source')
rows = [r for r in rows if not r['venue_id'].startswith('om-')]
for r in rows:
    r['source'] = r.get('source') or 'Dream Menu interviews'
    om = (byid.get(r['venue_id']) or {}).get('om')
    if om:
        r['source'] = 'Dream Menu interviews; also on the ' + CREDIT
status = {'L': 'address confirmed', 'A': 'approximate'}
for v in added:
    rc = v['om']
    rows.append({**{c: '' for c in cols}, 'venue_id': v['i'], 'venue': v['n'], 'city': v['c'], 'country': v['co'], 'nation': v['na'],
                 'region': v['r'], 'latitude': v['la'], 'longitude': v['lo'], 'location_status': status[v['t']], 'location_precision': v['p'],
                 'mentions': 0, 'guests_naming': 0,
                 'dishes_named': '; '.join(d for p in rc['p'] for d in p[2])[:300],
                 'top_dish_categories': rc['cu'],
                 'source': CREDIT + (' and ' + REC if rc['p'] else '') + '. Recommended on the show by ' + ', '.join(rc['g'][:6])})
out = io.StringIO()
w = csv.DictWriter(out, fieldnames=cols, lineterminator='\r\n', extrasaction='ignore')
w.writeheader(); w.writerows(rows)
open(fn, 'w', encoding='utf-8-sig').write(out.getvalue())
print(f'Off Menu: {tagged} Dream Menu venues tagged, {len(added)} venues added in less-covered places '
      f'({len({(v["c"], v["co"]) for v in added})} places, {len({v["co"] for v in added})} countries)')
