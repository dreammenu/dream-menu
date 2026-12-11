#!/usr/bin/env python3
"""Is the master sheet in line with the site's coded record? (11 Dec 2026)

Usage: python3 tools/check_sheet.py <export.json>
The export is the MENU RESPONSES range H1:Y<last row> as the Sheets API returns it ({"values": [[...], ...]}), row 1
being the header. Reports, and exits 1 for:
  * a food category cell (J, M, P, S) that differs from tools/data/respondent-rows.json (columns sr, mr, dr, pr)
  * a drink category cell (V, Y) that differs from the audited drink code (fix_coding_2026_12_14.py DRINK, then
    tools/data/drinks-new-series.json, then the new-interviews batch files)
  * a category the sheet's Category list tab does not hold is not checked here: add codes there when the site gains one
Rows the coded record leaves out (duplicates 70 and 971, and answers that are not food) are skipped."""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
if len(sys.argv) < 2:
    sys.exit(__doc__)
vals = json.load(open(sys.argv[1], encoding='utf-8'))['values']
S = {i + 1: (r + [''] * 18)[:18] for i, r in enumerate(vals)}
RR = {r['row']: r for r in json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']}
src = open('tools/fix_coding_2026_12_14.py', encoding='utf-8').read()
DRK = eval(src[src.index('DRINK = {') + 8: src.index('}\n\n# ----', src.index('DRINK = {')) + 1])
NS = {r['row']: r for r in json.load(open('tools/data/drinks-new-series.json', encoding='utf-8'))['rows']}
NI = {}
for fn in sorted(glob.glob('tools/data/new-interviews-*.json')):
    for r in json.load(open(fn, encoding='utf-8'))['rows']:
        if r.get('row'):
            NI[r['row']] = r

out = []
for row, r in RR.items():
    for k, col, i in (('s', 'J', 2), ('m', 'M', 5), ('d', 'P', 8), ('p', 'S', 11)):
        want = r.get(k + 'r')
        if want and S.get(row, [''] * 18)[i].strip() != want:
            out.append(f'{col}{row}: sheet "{S.get(row, [""] * 18)[i]}", coded "{want}"')
for row, v in S.items():
    if row < 2 or row in (70, 971):
        continue
    for k, col, a, c in (('k', 'V', 12, 14), ('a', 'Y', 15, 17)):
        if not v[a].strip():
            continue
        want = DRK.get((row, k), (None, None))[1] or NS.get(row, {}).get(k) or (NI.get(row, {}).get(k) if row > 1257 else None)
        if want and v[c].strip() != want:
            out.append(f'{col}{row}: sheet "{v[c]}", coded "{want}"')
for x in out:
    print(x)
print(f'{len(out)} sheet cells differ from the coded record' if out else 'sheet categories match the coded record')
sys.exit(1 if out else 0)
