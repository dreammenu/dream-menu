#!/usr/bin/env python3
"""Apply checked venue-mention corrections (tools/data/venue-mention-fixes-*.json) to the venue data.

Run from the repository root, after clean_venues.py and before the page builds:
  python3 tools/fix_venue_mentions.py tools/data/venue-mention-fixes-2026-12-04.json

Ops: move (same venue, another course and dish), remove (the guest did not name that venue for that dish),
add (a venue the tagging missed), link (the mention is counted but its dish was never linked to the venue),
unlink (the mention stands but the dish was miscoded, e.g. oyster mushrooms coded as oysters).
A fix file may also carry set_guests ({venue: distinct guests naming it}, from the checked ledgers) and quote_drops ({venue: [quote starts]}): venue-page quotes taken from answers that do not credit the venue. Updates dm-data.js (venue mentions, guests, course split, quotes, market
venue counts and course split, headline mention total) and dm-cat.js (refined dish counts per venue).
Records listed under not_venues (dish words, brands, people, whole regions) have their mentions cleared and pins
removed. Safe to rerun: a fix file already applied is recorded in DM.meta.fixes and skipped.
"""
import json, os, re, sys, unicodedata
from collections import Counter
sys.path.insert(0, os.path.dirname(__file__))
import add_venues as av  # noqa: E402

fn = sys.argv[1]
spec = json.load(open(fn, encoding='utf-8'))
dparts = av.load('dm-data.js', 'DM'); D = dparts[1]
cparts = av.load('dm-cat.js', 'DMC'); C = cparts[1]
tag = os.path.basename(fn)
if tag in D['meta'].get('fixes', []):
    print('already applied:', tag); sys.exit(0)
STOP = {'the', 'and', 'restaurant', 'bar', 'kitchen', 'glasgow', 'edinburgh', 'cafe', 'of', 'at', 'in', 'co', 'by', 'london'}
# new venues named by a guest that the data had missed (8 Dec 2026): inserted before any Off Menu rows, which carry no
# dm-cat.js entries, so no existing position-keyed entry moves
_new = [dict(nv, t='A', tw='', m=0, g=0, cs={}) for nv in spec.get('new_venues', []) if nv['i'] not in {v['i'] for v in D['venues']}]
if _new:
    _cut = next((n for n, v in enumerate(D['venues']) if v.get('os') == 'om'), len(D['venues']))
    D['venues'][_cut:_cut] = _new
    C['n'] = len(D['venues'])
V = D['venues']; byid = {v['i']: v for v in V}; vidx = {v['i']: n for n, v in enumerate(V)}


def cat_add(v, cat, n):
    if not cat:
        return
    if cat not in C['c']:
        C['c'].append(cat)
    ci = C['c'].index(cat)
    key = str(vidx[v['i']])
    cnt = Counter(dict((a, b) for a, b in C['v'].get(key, [])))
    if n < 0 and cnt[ci] <= 0:
        print('  warn: no', cat, 'on', v['i']); return
    cnt[ci] += n
    C['v'][key] = [[a, b] for a, b in sorted(cnt.items(), key=lambda x: -x[1]) if b > 0]


def cs_add(v, c, n):
    cs = v.setdefault('cs', {})
    if n < 0 and cs.get(c, 0) <= 0:
        print('  warn: no course', c, 'on', v['i']); return
    cs[c] = cs.get(c, 0) + n
    if not cs[c]:
        del cs[c]


def names(v, text):
    t = re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', text.lower()).encode('ascii', 'ignore').decode().replace("'", ''))
    toks = [w for w in re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', v['n'].lower()).encode('ascii', 'ignore').decode().replace("'", '')).split()
            if len(w) > 2 and w not in STOP]
    return any(w in t or (len(w) >= 6 and w[:5] in t) for w in toks)


def drop_quotes(v, c):
    # quotes on the corrected course came from the wrong answer when they do not name the venue
    v['q'] = [x for x in v.get('q', []) if x[0] != c or names(v, x[1])]


def put_quote(v, c, q):
    if not q:
        return
    qs = v.setdefault('q', [])
    if len(qs) < 2:
        qs.append([c, q])


touched = set()
for o in spec['ops']:
    v = byid[o['v']]; touched.add(v['i'])
    if o['op'] == 'move':
        cs_add(v, o['c'], -1); cs_add(v, o['to_c'], 1)
        cat_add(v, o['cat'], -1); cat_add(v, o['to_cat'], 1)
        drop_quotes(v, o['c'])
        if o.get('q'):
            v.setdefault('q', []).insert(0, [o['to_c'], o['q']]); v['q'] = v['q'][:2]
    elif o['op'] == 'remove':
        v['m'] -= 1; cs_add(v, o['c'], -1); cat_add(v, o['cat'], -1)
        v['g'] = min(v.get('g', 0), v['m'])
        drop_quotes(v, o['c'])
    elif o['op'] == 'add':
        v['m'] += 1; v['g'] = v.get('g', 0) + 1; cs_add(v, o['c'], 1); cat_add(v, o['cat'], 1)
        put_quote(v, o['c'], o.get('q'))
    elif o['op'] == 'link':
        cat_add(v, o['cat'], 1)
    elif o['op'] == 'unlink':
        cat_add(v, o['cat'], -1)
    print(o['row'], o['op'], v['i'], o.get('c'), o.get('cat'), '->', o.get('to_c', ''), o.get('to_cat', ''))

for vid in spec.get('not_venues', []):
    v = byid.get(vid)
    if not v:
        continue
    touched.add(vid)
    v['m'] = 0; v['g'] = 0; v['cs'] = {}; v.pop('q', None); v.pop('d', None); v.pop('k', None)
    v.pop('la', None); v.pop('lo', None); v['t'] = 'U'; v['p'] = 'none'; v['y'] = 'not-venue'
    C['v'].pop(str(vidx[vid]), None)
    print('not a venue:', vid)

# quotes from answers that, on checking, do not credit this venue (any course; matched on the start of the quote)
for vid, prefixes in spec.get('quote_drops', {}).items():
    v = byid.get(vid)
    if not v:
        continue
    v['q'] = [x for x in v.get('q', []) if not any(x[1].startswith(p) for p in prefixes)]
    touched.add(vid)

# guest counts recomputed from the checked ledgers: distinct respondents naming the venue anywhere
if 'set_guests' in spec:
    for v in V:
        if v['m'] <= 0:
            continue
        g = spec['set_guests'].get(v['i'])
        if g is None:
            print('  warn: no guest count for', v['i']); continue
        if g != v.get('g'):
            v['g'] = min(g, v['m']); touched.add(v['i'])

for vid, fixes in spec.get('quote_fixes', {}).items():
    v = byid[vid]
    for old, new in fixes:
        qs = []
        for c, q in v.get('q', []):
            if c == 'h' and q.startswith(old):
                if new:
                    qs.append([c, new])
            else:
                qs.append([c, q])
        v['q'] = qs

# market venue counts and course split for markets holding a touched venue
for mk in D['markets']:
    vs = [v for v in V if av.member(mk, v)]
    if not any(v['i'] in touched for v in vs):
        continue
    mk['mn'] = sum(v['m'] for v in vs)
    mk['pn'] = sum(1 for v in vs if 'la' in v)
    cs = Counter()
    for v in vs:
        cs.update(v.get('cs', {}))
    mk['cs'] = dict(cs)
    mk['top'] = [v['i'] for v in sorted((v for v in vs if v['m'] > 0), key=lambda v: (-v['m'], -v['g']))][:10]
named = [v for v in V if v['m'] > 0]
D['meta']['mentions'] = sum(v['m'] for v in V)
D['meta']['venues'] = len(named)
D['meta']['pinned'] = sum(1 for v in named if 'la' in v)
D['meta']['on_map_pinned'] = sum(1 for v in V if 'la' in v)
D['meta'].setdefault('fixes', []).append(tag)
av.save('dm-data.js', 'DM', dparts, D)
av.save('dm-cat.js', 'DMC', cparts, C)
print('applied', len(spec['ops']), 'ops; touched', len(touched), 'venues')
