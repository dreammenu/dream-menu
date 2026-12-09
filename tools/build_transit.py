import json,sys
src,out=sys.argv[1],sys.argv[2]
L=json.load(open(src+'/tfl_lines.json'));S=json.load(open(src+'/tfl_stations.json'))
YEAR=2026
ORDER=['Bakerloo','Central','Circle','District','Hammersmith & City','Jubilee','Metropolitan','Northern','Piccadilly','Victoria','Waterloo & City','Elizabeth line','London Overground','DLR','Tramlink','IFS Cloud Cable Car']
def live(l):
  if l['name'] not in ORDER: return False
  o=l.get('opened'); c=l.get('closed')
  if o and o>YEAR: return False
  if c and c<=YEAR: return False
  return True
def dp(pts,tol):
  if len(pts)<3: return pts
  a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; n=(dx*dx+dy*dy)**.5 or 1e-12
  best,bi=0,0
  for i in range(1,len(pts)-1):
    p=pts[i]; d=abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/n
    if d>best: best,bi=d,i
  if best>tol: return dp(pts[:bi+1],tol)[:-1]+dp(pts[bi:],tol)
  return [a,b]
seg=[]
for f in L['features']:
  ls=sorted({ORDER.index(l['name']) for l in f['properties']['lines'] if live(l)})
  if not ls: continue
  g=f['geometry']; parts=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
  for p in parts:
    p=dp(p,0.00003)
    flat=[]
    for x,y in p: flat+= [round(y,5),round(x,5)]
    seg.append([ls,flat])
st={}
for f in S['features']:
  ls=sorted({ORDER.index(l['name']) for l in f['properties'].get('lines',[]) if live(l)})
  if not ls: continue
  x,y=f['geometry']['coordinates'][:2]; n=f['properties']['name']
  k=(n,round(y,3),round(x,3))
  if k in st: st[k][3]=sorted(set(st[k][3])|set(ls))
  else: st[k]=[n,round(y,5),round(x,5),ls]
data={'v':'2026-12-09','lines':ORDER,'seg':seg,'st':list(st.values())}
s=json.dumps(data,separators=(',',':'),ensure_ascii=False)
open(out,'w').write('/* London rail transit for the venue map: Underground, Elizabeth line, Overground, DLR, Tramlink and cable car.\n   Line geometry and stations from OpenStreetMap contributors (ODbL), via Oliver O\'Brien\'s tfl_lines/tfl_stations data (github.com/oobrien/vis).\n   Built by tools/build_transit.py; lines not open in '+str(YEAR)+' are dropped. */\nwindow.DM_TRANSIT='+s+';\n')
print(len(seg),'segments',len(st),'stations',len(s),'bytes')
