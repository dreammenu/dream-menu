"""Off Menu layer for the map (8 Dec 2026).

Two outside sources, kept apart from Dream Menu's own interview data and credited wherever they show:
  tools/data/off-menu-list.json  The Off Menu podcast's own Recommended Restaurants list (Plosive).
  tools/data/off-menu-recs.json  Off Menu Recs, an unofficial fan project: dishes guests picked, by episode.

Venues are pinned from Dream Menu's own confirmed addresses or the awards layer where the name and city match;
everything else sits in its city (a small, fixed spread around the centre) and is labelled as placed by city.
Chains have no single location, so they are listed rather than pinned. Writes /off-menu.js (window.DM_OM).
"""
import json, math, os, re, sys, unicodedata, datetime
sys.path.insert(0, os.path.dirname(__file__))
import offmenu_places as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *a: os.path.join(ROOT, *a)


def load_js(f):
    s = open(D(f), encoding='utf8').read()
    return json.loads(s[s.index('{'):s.rindex('}') + 1])


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = s.replace('&', ' and ').replace('+', ' and ')
    s = re.sub(r"[’'`.!]", '', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
    s = re.sub(r'^the ', '', s)
    s = re.sub(r' (restaurant|london|glasgow|edinburgh)$', '', s)
    return s


REGION_OF = {'Ghana': 'Africa', 'Morocco': 'Africa', 'Pakistan': 'Asia', 'Belgium': 'Europe', 'Norway': 'Europe'}


# spellings the show's own list uses for one venue
ALIAS = {'jenis splendid ice creams': 'jenis ice cream', 'st johns': 'st john', 'hija de sanches': 'hija de sanchez',
         'bertles salon': 'bertels', 'bertels salon': 'bertels', 'dumplings legend': 'dumplings legend'}


def km(a, b, c, d):
    p = math.pi / 180
    x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', norm(s))).strip('-')


def split_guests(g):
    g = re.sub(r'^for the [^–-]+[–-]\s*', '', g)
    g = re.sub(r'^if they .*?,\s*', '', g)
    return [x.strip() for x in re.split(r',\s*', g) if x.strip()]


def main():
    lst = json.load(open(D('tools/data/off-menu-list.json'), encoding='utf8'))['rows']
    recs = json.load(open(D('tools/data/off-menu-recs.json'), encoding='utf8'))['venues']
    dm = load_js('dm-data.js')
    aw = load_js('awards-map.js')
    reg = {m['n']: m['r'] for m in dm['markets'] if m['k'] == 'country'}
    reg.update(REGION_OF)
    dm['venues'] = [v for v in dm['venues'] if v.get('os') != 'om']   # Off Menu rows folded in by add_offmenu_venues.py
    dmv = [v for v in dm['venues'] if v.get('la') is not None and v.get('p') in ('exact', 'street')]
    awp = aw['places']

    # 1. One record per venue and city (the list repeats some venues, one row per group of guests)
    places, chains = {}, {}
    for r in lst:
        if r['sec'] == 'chains':
            k = ALIAS.get(norm(r['name']), norm(r['name']))
            c = chains.setdefault(k, {'n': r['name'], 'g': [], 'cl': False, 'recs': None})
            c['g'] += split_guests(r['guests'])
            continue
        k = (ALIAS.get(norm(r['name']), norm(r['name'])), r['city'])
        p = places.setdefault(k, {'n': r['name'], 'city': r['city'], 'g': [], 'cl': False, 'recs': None, 'off': 0})
        p['g'] += split_guests(r['guests'])
        p['cl'] = p['cl'] or r['closed']

    # 2. Dishes from Off Menu Recs, joined by name (chains) or name and city (venues)
    joined = unjoined = 0
    for v in recs:
        k = ALIAS.get(norm(v['name']), norm(v['name']))
        picks = {}
        for pk in v['picks']:
            key = (pk['guest'], pk['ep'])
            q = picks.setdefault(key, [])
            for d in pk['dishes']:
                if d['d'].lower() not in [x[0].lower() for x in q]:
                    q.append([d['d'], d['c']])
        rec = {'cu': v['cuisine'][:1].upper() + v['cuisine'][1:],
               'p': [[g, e, ds] for (g, e), ds in sorted(picks.items(), key=lambda t: t[0][1])]}
        if k in chains:
            chains[k]['recs'] = rec; joined += 1; continue
        hit = [pk for pk in places if pk[0] == k and (v['city'] is None or pk[1] == v['city'])]
        if not hit:
            hit = [pk for pk in places if pk[0] == k]
        if len(hit) == 1:
            places[hit[0]]['recs'] = rec; joined += 1; continue
        if v['city'] and v['city'] in P.G:
            places[(k, v['city'])] = {'n': v['name'], 'city': v['city'], 'g': [p[0] for p in rec['p']], 'cl': False, 'recs': rec, 'off': 1}
        else:
            chains[k] = {'n': v['name'], 'g': [p[0] for p in rec['p']], 'cl': False, 'recs': rec, 'off': 1}
        unjoined += 1

    # 3. Location: Dream Menu's confirmed address, then the awards layer, then the city with a fixed spread
    out, seen_in_city, exact = [], {}, 0
    for (k, city), p in sorted(places.items(), key=lambda t: (t[0][1], t[0][0])):
        g = P.G[city]
        lim = 80 if city in P.REGION else 35
        dm_id = aw_id = None
        la = lo = None; pc = 'r' if city in P.REGION else 'c'
        for v in dmv:
            if norm(v['n']) == k and km(g[0], g[1], v['la'], v['lo']) < lim:
                dm_id, la, lo, pc = v['i'], v['la'], v['lo'], 'e'; break
        for a in awp:
            if norm(a[1]) == k and km(g[0], g[1], a[2], a[3]) < lim:
                aw_id = a[0]
                if pc != 'e' and a[8] == 'e':
                    la, lo, pc = a[2], a[3], 'e'
                break
        if not dm_id:  # a Dream Menu venue without a confirmed address still links up
            for v in dm['venues']:
                if norm(v['n']) == k and (v.get('c') == city or v.get('c') == P.DISPLAY.get(city)):
                    dm_id = v['i']; break
        if pc == 'e':
            exact += 1
        else:
            n = seen_in_city.get(city, 0); seen_in_city[city] = n + 1
            r = (0.012 if pc == 'r' else 0.0035) * math.sqrt(n + 1)
            t = n * 2.39996
            la = g[0] + r * math.sin(t); lo = g[1] + r * math.cos(t) / max(.2, math.cos(math.radians(g[0])))
        guests = list(dict.fromkeys(p['g']))
        out.append([slug(p['n']) + '-' + slug(P.DISPLAY.get(city, city)), p['n'], round(la, 5), round(lo, 5), pc,
                    P.DISPLAY.get(city, city), g[2], g[4], guests, 1 if p['cl'] else 0,
                    dm_id or '', aw_id or '', p['recs'], p['off'], reg.get(g[2], '')])
    ch = [[c['n'], list(dict.fromkeys(c['g'])), c['recs'], c.get('off', 0)] for c in sorted(chains.values(), key=lambda c: -len(set(c['g'])))]

    names = set()
    for o in out: names.update(o[8])
    for c in ch: names.update(c[1])
    meta = {'built': datetime.date.today().isoformat(), 'venues': len(out), 'exact': exact, 'chains': len(ch),
            'places': len({o[5] + '|' + o[6] for o in out}), 'countries': len({o[6] for o in out}),
            'closed': sum(o[9] for o in out), 'with_dishes': sum(1 for o in out if o[12]) + sum(1 for c in ch if c[2]),
            'dishes': sum(len(p[2]) for o in out if o[12] for p in o[12]['p']) + sum(len(p[2]) for c in ch if c[2] for p in c[2]['p']),
            'dm_matched': sum(1 for o in out if o[10]), 'aw_matched': sum(1 for o in out if o[11]),
            'off_list': sum(o[13] for o in out) + sum(c[3] for c in ch),
            'sources': [
                {'n': 'Off Menu with Ed Gamble and James Acaster', 'what': 'Recommended Restaurants list', 'by': 'Plosive', 'url': 'https://www.offmenupodcast.co.uk/restaurants'},
                {'n': 'Off Menu Recs', 'what': 'dishes picked on air, by episode (unofficial fan project)', 'by': '', 'url': 'https://offmenurecs.com/'}]}
    js = ('/* Generated by tools/build_offmenu.py. Outside source, kept apart from Dream Menu interview data.\n'
          '   Venues: the Off Menu podcast\'s Recommended Restaurants list, (c) Plosive Limited, offmenupodcast.co.uk/restaurants.\n'
          '   Dishes and episodes: Off Menu Recs (offmenurecs.com), an unofficial fan project. Facts only; no transcript text. */\n'
          'window.DM_OM=' + json.dumps({'meta': meta, 'places': out, 'chains': ch}, ensure_ascii=False, separators=(',', ':')) + ';\n')
    open(D('off-menu.js'), 'w', encoding='utf8').write(js)
    print(json.dumps(meta, indent=1), f'recs joined {joined}, added {unjoined}', f'{len(js)//1024} KB')


if __name__ == '__main__':
    main()
