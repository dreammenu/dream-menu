#!/usr/bin/env python3
"""Coding check against the answer text (11 Dec 2026). Needs a Responses sheet export, which is not kept in the repo:
  python3 tools/check_coding.py /path/to/sheet_HY.json     ([[sheet row, [H..Y cells]], ...], MENU RESPONSES H:Y)

Lists every coded answer that needs a read, in four kinds:
  keyword   the text holds no word of its code (tools/dish_keywords.py), e.g. a soup coded as chips
  conflict  a decisive dish word of another family comes first ("sweet potato soup" coded as potatoes)
  family    a pasta, noodle or soup dish coded outside its family (the 4 Dec rule: one dish in versions is one dish)
  repeat    the same short answer coded two ways
Answers already read and confirmed are in tools/data/coding-reviewed.json and are not listed again, so a run after a
new batch shows only the new answers to read. Add confirmed ones with --accept (writes the file).
"""
import json, os, re, sys
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, 'tools'); sys.path.insert(0, 'tools/data')
import dish_keywords as K  # noqa: E402
import category_recodes_2026_11_26 as CR  # noqa: E402

S = {r: v + [''] * (18 - len(v)) for r, v in json.load(open(sys.argv[1], encoding='utf-8'))}
RR = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
REV_FN = 'tools/data/coding-reviewed.json'
REV = set(tuple(x) for x in json.load(open(REV_FN))['ok']) if os.path.exists(REV_FN) else set()
TX = {'s': 0, 'm': 3, 'd': 6, 'p': 9}
HEAD = {
    r'\bsoup|broth|chowder|bisque|gazpacho|consomm': r'soup|skink|chowder|ramen|pho|laksa|stew|bisque|broth|bingsu|other',
    r'\bpizza': r'pizza|loaf|other|calzone',
    r'\bburger': r'burger|other|sandwich',
    r'\bcheesecake': r'cheesecake|biscoff|red velvet|other',
    r'\bice ?cream|gelato': r'ice cream|gelat|affogato|sundae|soft serve|sorbet|other|milkshake|cookie|brownie|crumble|fondant|waffle|pancake|churro|chocolate|pie|tart|sticky|cake|pudding|banoffee|apple|doughnut|asian|bingsu|biscoff|dubai|french toast|baklava|knafeh|pastr|gulab|fruit|caramel|soufl|meringue|pavlova',
    r'\btiramis': r'tiramis|other|biscoff',
}
FAM = {'m': [(r'spaghett|linguin|rigaton|penne|tagliat|pappardell|tortell|raviol|lasagn|\bpasta\b|gnocch|carbonara|fusill|orecchiet|bucatin|paccheri|tagliolin|fettuc|cacio|macaroni', {'Pasta (other)', 'Mac and cheese'}),
             (r'\bnoodle|ramen|\bpho\b|pad thai|laksa|chow mein|dan ?dan|udon|soba|lo mein|ho fun|kway teow', {'Noodles (other)'})],
       's': [(r'\bsoup|broth|chowder|bisque|gazpacho|salmorejo|consomm|skink', {'Soup (other)'})]}
fam = lambda k, c: CR.FAMILY.get(k, {}).get(CR.MERGE.get((k, c), c), CR.MERGE.get((k, c), c))
out = []
for r in RR:
    for k in 'smdp':
        code, t = r.get(k + 'r'), S.get(r['row'], [''] * 18)[TX[k]]
        if not code or not t.strip() or (r['row'], k, code) in REV or code in K.ALWAYS_OK:
            continue
        cm = K.pattern(code).search(t)
        if not cm:
            out.append(('keyword', r['row'], k, code, t)); continue
        for h, ok in HEAD.items():
            m = re.search(h, t, re.I)
            if m and not re.search(ok, code, re.I) and (m.start() < cm.start() or 0 <= m.start() - cm.end() <= 25):
                out.append(('conflict', r['row'], k, code, t)); break
        else:
            for pat, okset in FAM.get(k, []):
                m = re.search(pat, t, re.I)
                if m and fam(k, code) not in okset and (m.start() <= cm.start() or abs(m.start() - cm.end()) <= 30):
                    out.append(('family', r['row'], k, code, t)); break
# drinks: the sheet's codes with this audit's recodes and the drink series rows on top
src = open('tools/fix_coding_2026_12_14.py', encoding='utf-8').read()
DRK = eval(src[src.index('DRINK = {') + 8: src.index('}\n\n# ----', src.index('DRINK = {')) + 1])
NS = {r['row']: r for r in json.load(open('tools/data/drinks-new-series.json', encoding='utf-8'))['rows']}
for row, v in S.items():
    for col, a, cc in (('k', 12, 14), ('a', 15, 17)):
        t = v[a]
        if not t.strip():
            continue
        code = DRK.get((row, col), (None, NS.get(row, {}).get(col) or v[cc]))[1]
        if (row, col, code) not in REV and not K.drink_supports(code, t):
            out.append(('drink', row, col, code, t))
seen = defaultdict(Counter)
for r in RR:
    for k in 'smdp':
        t = S.get(r['row'], [''] * 18)[TX[k]]
        if t and len(t.split()) <= 6 and r.get(k + 'r'):
            seen[(k, re.sub(r'[^a-z ]', '', t.lower()).strip())][r[k + 'r']] += 1
for (k, t), c in seen.items():
    if len(c) > 1:
        out.append(('repeat', 0, k, ' / '.join(c), t))
dseen = defaultdict(Counter)
for row, v in S.items():
    for col, a, cc in (('k', 12, 14), ('a', 15, 17)):
        t = v[a]
        if t and len(t.split()) <= 4 and (DRK.get((row, col)) or NS.get(row, {}).get(col) or v[cc]):
            dseen[re.sub(r'[^a-z0-9% ]', '', t.lower()).strip()][DRK.get((row, col), (None, NS.get(row, {}).get(col) or v[cc]))[1]] += 1
for t, c in dseen.items():
    if len(c) > 1 and t not in ('no', 'na', 'none', 'n a'):
        out.append(('repeat', 0, 'drink', ' / '.join(c), t))
if '--accept' in sys.argv:
    REV |= {(row, k, code) for kind, row, k, code, t in out if row}
    json.dump(dict(note='Coded answers read and confirmed after tools/check_coding.py flagged them (sheet row, course, code).',
                   ok=sorted(REV)), open(REV_FN, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('accepted', len(out)); sys.exit(0)
for kind, row, k, code, t in out:
    print(f'{kind:8} {row:5} {k} | {code} | {t[:140]}')
print(f'{len(out)} answers to read' if out else 'no new answers to read')
sys.exit(1 if out else 0)
