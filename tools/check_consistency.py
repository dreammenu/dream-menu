#!/usr/bin/env python3
"""Cross-page consistency check (6 Dec 2026): every headline figure the site repeats (debates, bin list, soup and
cocktail moves, dessert venue rate, dream menu cost, turkey poll) should have one value on every page. Prints each
claim with the values found; more than one value for the same claim is an inconsistency to fix at its source.
Dated report chapters (report/) are frozen editions and are skipped. Usage: python3 tools/check_consistency.py
"""
import os,re,html,collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pages=[]
for d,ds,fs in os.walk(ROOT):
    ds[:]=[x for x in ds if x not in('.git','tools','node_modules','report')]
    for f in fs:
        if f.endswith('.html') and not f.startswith('insights'): pages.append(os.path.join(d,f))
def text(p):
    s=open(p,encoding='utf8',errors='replace').read(); s=re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',s,flags=re.S)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s)))
PAT={
 'irnbru': r'Irn-?\s?Bru[^.]{0,25}?(\d{2})%[^.]{0,10}?(\d{2})%',
 'irnbru_n': r'Irn-?\s?Bru beats Coca-Cola (\d{3}) to (\d{3})',
 'coffee': r'[Cc]offee[^.]{0,20}?(\d{2}(?:\.\d)?)%[^.]{0,12}?(\d{2}(?:\.\d)?)%',
 'matcha': r'Matcha\W{1,3}(\d{2,3})\b',
 'dubai': r'Dubai chocolate\W{1,3}(\d{2,3})\b',
 'soup_move': r'soup[^.]{0,60}?(\d\.\d)%[^.]{0,60}?(\d\.\d)%',
 'cocktail_move': r'[Cc]ocktails[^.]{0,40}?(\d\d\.\d)%[^.]{0,60}?(\d\d\.\d)%',
 'dessert_tie': r'(\d\d(?:\.\d)?)% of (?:dream )?desserts',
 'starter_tie': r'(\d\d(?:\.\d)?)% of (?:dream )?starters',
 'turkey': r'(\d\d)% (?:of [\d,]+ )?(?:of our |Dream Menu )?followers',
 'dream_cost': r'£(\d\d\.\d\d)',
 'pineapple': r'[Pp]ineapple[^.]{0,30}?(\d\d(?:\.\d)?)%',
 'water': r'[Ss]till (\d\d(?:\.\d)?)%',
 'tap': r'[Tt]ap (\d\d(?:\.\d)?)%',
}
R=collections.defaultdict(lambda: collections.defaultdict(list))
for p in pages:
    t=text(p); rel=os.path.relpath(p,ROOT)
    for k,pat in PAT.items():
        for m in re.finditer(pat,t):
            R[k]['/'.join(m.groups())].append(rel+' :: '+t[max(0,m.start()-50):m.end()+20])
for k,d in R.items():
    print('==',k,{v:len(x) for v,x in d.items()})
    if len(d)>1:
        for v,x in d.items(): print('   ',v,'|',x[0][:200])
