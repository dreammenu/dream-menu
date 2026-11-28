"""Dietary scores for the map (28 Nov 2026): reads tools/data/diet/*.json (own.json from Dream Menu interviews and
curated lists, b###.json from the venue-by-venue web checks) and writes diet.js. Per venue: vegan, vegetarian,
gluten free, halal, each 0 (no evidence), 1 (good options) or 2 (dedicated), with sources. Where files disagree the
higher score wins only if it carries a source; sources are merged."""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ['vg', 'v', 'gf', 'h']
def load():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'data', 'diet', '*.json'))):
        try:
            rows = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            print('skip', f, e); continue
        for r in rows:
            if not isinstance(r, dict) or not r.get('i'):
                continue
            o = out.setdefault(r['i'], {'s': [0, 0, 0, 0], 'src': [], 'note': '', 'closed': False})
            src = [x for x in (r.get('src') or []) if isinstance(x, dict) and str(x.get('u', '')).startswith('http')]
            have = {x.get('d') for x in src}
            for k, key in enumerate(KEYS):
                try: val = int(r.get(key) or 0)
                except Exception: val = 0
                val = max(0, min(2, val))
                if val and (key in have or (key == 'v' and 'vg' in have)):
                    o['s'][k] = max(o['s'][k], val)
            for x in src:
                t = (x.get('d'), (x.get('t') or 'Source')[:60], x['u'])
                if t not in o['src']:
                    o['src'].append(t)
            if r.get('note') and (not o['note'] or os.path.basename(f) == 'own.json'):
                o['note'] = re.sub(r'\s*[—–]\s*', ', ', str(r['note']))[:120]
            if r.get('closed'):
                o['closed'] = True
    for o in out.values():          # vegan dedicated means vegetarian dedicated; good vegan options mean vegetarian too
        if o['s'][0] > o['s'][1]:
            o['s'][1] = o['s'][0]
    return out
def main():
    D = load()
    v = {}
    for i, o in sorted(D.items()):
        if o['closed'] or not any(o['s']):
            continue
        src = [[d, t, u] for d, t, u in o['src'] if d in KEYS and o['s'][KEYS.index(d)] or (d == 'vg' and o['s'][1])][:6]
        v[i] = o['s'] + [src, o['note']]
    js = 'window.DM_DIET=' + json.dumps({'u': '2026-11-28', 'checked': len(D), 'v': v}, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open(os.path.join(ROOT, 'diet.js'), 'w', encoding='utf-8').write(js)
    n = [sum(1 for x in v.values() if x[k] >= 1) for k in range(4)]
    d = [sum(1 for x in v.values() if x[k] >= 2) for k in range(4)]
    try:
        _s = open(os.path.join(ROOT, 'dm-data.js'), encoding='utf-8').read()
        ids = [v['i'] for v in json.loads(_s[_s.find('{'):_s.rstrip().rstrip(';').rfind('}') + 1])['venues']]
        todo = [i for i in ids if i not in D]
        json.dump(todo, open(os.path.join(ROOT, 'tools', 'data', 'diet', 'todo.txt'), 'w'))
        print(f'{len(todo)} venues still to check (tools/data/diet/todo.txt)')
    except Exception as e:
        print('todo list skipped', e)
    print(f'{len(D)} venues checked, {len(v)} with a dietary score | vegan {n[0]} ({d[0]} dedicated), vegetarian {n[1]} ({d[1]}), gluten free {n[2]} ({d[2]}), halal {n[3]} ({d[3]})')
if __name__ == '__main__':
    main()
