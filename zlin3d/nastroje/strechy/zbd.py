import json,subprocess,math,urllib.parse,sys
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540
B='https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer/'
x0,x1,z0,z1=-7260,4000,-6800,3200
from concurrent.futures import ThreadPoolExecutor
def f(l):
    q=dict(f='json',where='1=1',geometry=f'{LON0+x0/KX},{LAT0-z1/KY},{LON0+x1/KX},{LAT0-z0/KY}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true')
    r=subprocess.run(['curl','-s','-m','50',B+f'{l}/query','--data',urllib.parse.urlencode(q)],capture_output=True,text=True).stdout
    try:j=json.loads(r)
    except ValueError:return l,None
    R=[]
    for e in j.get('features',[]):
        A={k.lower():v for k,v in e['attributes'].items() if v is not None};g=e.get('geometry')or{}
        G=g.get('rings')or g.get('paths')or([[[g['x'],g['y']]]] if 'x' in g else [])
        R.append([A,[[round(c,1) for p in rr for c in((p[0]-LON0)*KX,(LAT0-p[1])*KY)] for rr in G]])
    return l,R
with ThreadPoolExecutor(3) as ex:O=dict(ex.map(f,[40,31,26,27,28,89,108,109,100,22,24,25,107,14,110,103,37]))
json.dump(O,open('zbd.json','w'),ensure_ascii=False)
for l,R in O.items():
    print(l,None if R is None else len(R))
    for A,G in (R or [])[:40]:print('   ',{k:v for k,v in A.items() if k not in('objectid','shape.area','shape.len','fid_zbg','shape_length','shape_area','id') and 'dat' not in k},G[0][:2],len(G[0]))
