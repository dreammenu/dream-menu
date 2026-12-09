"""Adds Glasgow Subway, Edinburgh Trams and Manchester Metrolink to transit-london.js (window.DM_TRANSIT).
Lines are drawn stop to stop (no track geometry was reachable), so they follow each route between stops
rather than every curve. Run after tools/build_transit.py. Data: tools/data/transit/other-cities.json."""
import json, re, sys, math, collections
root = sys.argv[1] if len(sys.argv) > 1 else '.'
D = json.load(open(root + '/tools/data/transit/other-cities.json'))
N = json.load(open(root + '/tools/data/transit/metrolink-naptan-2018.json'))
ALIAS = {"Besses o'th'barn": ["Besses o'th'barn", "Besses O'Th Barn Metrolink Station Nth", "Besses O'Th Barn Metrolink Station Sth"],
         "St Peters Square": ["St Peters Square"], "Deansgate-Castlefield": ["Deansgate-Castlefield", "G-Mex & Deansgate"],
         "Pomona": ["Pomona", "Pomon"], "Eccles": ["Eccles Metrolink Interchange"]}
g = collections.defaultdict(list)
for x in N:
    n = re.sub(r'\s*\(?Manchester Metrolink\)?', '', x['name'])
    n = re.sub(r'\s*(Metrolink( Station| Stop)?|Tram Stop|Station)?\s*(East|West|North|South|Main|Platform|Entrance|Exit|Access|Footpath|Ramp|Stairs|Lift|[0-9AB])*(\s+(Entrance|Exit|Platform|Access))*\s*$', '', n, flags=re.I).strip()
    g[n].append((float(x['location']['lat']), float(x['location']['lng'])))
def stop(name):
    if name in D['metrolink_extra']: return D['metrolink_extra'][name]
    pts = [p for a in ALIAS.get(name, [name]) for p in g.get(a, [])]
    if not pts: raise SystemExit('no coordinates for ' + name)
    return [round(sum(p[0] for p in pts) / len(pts), 5), round(sum(p[1] for p in pts) / len(pts), 5)]
def km(a, b): return math.hypot((a[0]-b[0])*111, (a[1]-b[1])*111*math.cos(math.radians(a[0])))
js = open(root + '/transit-london.js').read()
pre, data = js.split('window.DM_TRANSIT=', 1)
T = json.loads(data.rstrip().rstrip(';'))
T['lines'] = T['lines'][:16]
T['seg'] = [s for s in T['seg'] if max(s[0]) < 16]
T['st'] = [s for s in T['st'] if max(s[3]) < 16]
T['lines'] += ['Glasgow Subway', 'Edinburgh Trams', 'Metrolink']
GS, ET, ML = 16, 17, 18
def add(idx, seq, loop=False):
    pts = seq + ([seq[0]] if loop else [])
    for a, b in zip(pts, pts[1:]):
        d = km(a[1:], b[1:])
        if d > 4.5: print('long hop', a[0], b[0], round(d, 1))
    flat = []
    for s in pts: flat += [s[1], s[2]]
    T['seg'].append([[idx], flat])
add(GS, D['glasgow'], loop=True)
add(ET, D['edinburgh'])
seen = {}
for r in D['metrolink_routes']:
    seq = []
    for n in r:
        if n not in seen: seen[n] = stop(n)
        seq.append([n] + seen[n])
    add(ML, seq)
NAME = {'Ashton': 'Ashton West', 'Kingsway': 'Kingsway Business Park', 'Rochdale Interchange': 'Rochdale Town Centre', 'Rochdale Railway': 'Rochdale Railway Station',
        "St Werburgh's Rd": "St Werburgh's Road", 'Robinswood Rd': 'Robinswood Road', 'St Peters Square': "St Peter's Square", 'Oldham King St': 'Oldham King Street',
        "Besses o'th'barn": "Besses o' th' Barn", 'Shaw and Crompton': 'Shaw and Crompton', 'Bury Interchange': 'Bury'}
for s in D['glasgow']: T['st'].append([s[0], s[1], s[2], [GS]])
for s in D['edinburgh']: T['st'].append([s[0], s[1], s[2], [ET]])
for n, (la, lo) in seen.items(): T['st'].append([NAME.get(n, n), la, lo, [ML]])
out = 'window.DM_TRANSIT=' + json.dumps(T, separators=(',', ':'), ensure_ascii=False) + ';\n'
pre = pre.replace('/* London rail transit', '/* Rail and tram lines for the venue map. London').replace(
    'Built by tools/build_transit.py', 'Glasgow Subway, Edinburgh Trams and Manchester Metrolink added by tools/build_transit_cities.py, drawn stop to stop.\n   Built by tools/build_transit.py')
open(root + '/transit-london.js', 'w').write(pre + out)
print(len(seen), 'metrolink stops;', len(T['seg']), 'segments;', len(out), 'bytes')
