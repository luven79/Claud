"""Podchody v celém městě: propustky, tunely a mosty ZABAGED, kterými vede pěšina, cesta nebo ulice."""
import json,urllib.request,urllib.parse,math,numpy as np
from concurrent.futures import ThreadPoolExecutor
LAT0,LON0=49.2263,17.6670;B='https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer';kx=111320*math.cos(math.radians(LAT0));kz=111132
def get(u,d=None):
    for k in range(4):
        try:return json.load(urllib.request.urlopen(u,data=urllib.parse.urlencode(d).encode() if d else None,timeout=60))
        except Exception as e:x=e
    raise x
L={l['id']:l['name'] for l in get(B+'?f=json')['layers'] if not l.get('subLayerIds')};print([ (i,n) for i,n in L.items() if any(s in n.lower() for s in('propust','tunel','podjezd','podchod','most','lávka'))])
T=[(x,z) for x in range(-7260,4000,1900) for z in range(-6800,3200,1700)]
def q(a):
    l,(x,z)=a;out=[];off=0
    while True:
        d=get(f'{B}/{l}/query',dict(geometry=','.join(map(str,(LON0+x/kx,LAT0-(z+1700)/kz,LON0+(x+1900)/kx,LAT0-z/kz))),geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',f='json',resultOffset=off));f=d.get('features',[]);out+=f
        if not d.get('exceededTransferLimit'):return l,out
        off+=len(f)
P=[i for i,n in L.items() if any(s in n.lower() for s in('propustek','tunel','podjezd','podchod'))];C=[i for i,n in L.items() if n in('Pěšina','Cesta','Ulice') or 'Silnice' in n]
R={}
with ThreadPoolExecutor(8) as E:
    for l,f in E.map(q,[(l,t) for l in P+C for t in T]):
        for e in f:
            G=e.get('geometry') or {}
            for p in G.get('paths') or []:R.setdefault(l,{})[json.dumps(p[0]+p[-1])]=(np.array([((a[0]-LON0)*kx,(LAT0-a[1])*kz) for a in p]),e['attributes'])
print({L[k]:len(v) for k,v in R.items()});S={}
for l in C:
    for p,at in R.get(l,{}).values():
        for a,b in zip(p[:-1],p[1:]):S[tuple(np.round((a+b)/2,1))]=(l,p,at)
from scipy.spatial import cKDTree
K=list(S);t=cKDTree(K);res=[]
for l in P:
    for p,at in R.get(l,{}).values():
        m=(p[:-1]+p[1:])/2;d,i=t.query(m)
        if np.median(d)<.4:c=S[K[i[0]]];res.append((L[l],L[c[0]],np.round(p[0],1).tolist(),np.round(p[-1],1).tolist(),round(float(np.hypot(*(p[-1]-p[0]))),1),c[2].get('typuskom_p') or c[2].get('typcesty_p')))
print(len(res))
for r in res:print(r)
json.dump(res,open('podch.json','w'))
