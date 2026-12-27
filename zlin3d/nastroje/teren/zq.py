import json,urllib.request,urllib.parse,math,sys
from concurrent.futures import ThreadPoolExecutor
LAT0,LON0=49.2263,17.6670
B='https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer'
def get(u):return json.load(urllib.request.urlopen(u,timeout=40))
x,z,r=map(float,sys.argv[1:4])
kx=111320*math.cos(math.radians(LAT0));kz=111132
L=[l for l in get(B+'?f=json')['layers'] if not l.get('subLayerIds')]
g=','.join(map(str,(LON0+(x-r)/kx,LAT0-(z+r)/kz,LON0+(x+r)/kx,LAT0-(z-r)/kz)))
def q(l):
    try:
        d=get(f"{B}/{l['id']}/query?"+urllib.parse.urlencode(dict(geometry=g,geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',f='json')))
        return l,d.get('features',[])
    except Exception as e:return l,str(e)
with ThreadPoolExecutor(8) as P:
    for l,f in P.map(q,L):
        if not f:continue
        if isinstance(f,str):print(l['id'],l['name'],'CHYBA',f[:60]);continue
        print(l['id'],l['name'],len(f))
        for e in f[:6]:
            G=e.get('geometry') or {};p=(G.get('paths') or G.get('rings') or [[[G.get('x',0),G.get('y',0)]]])[0]
            print('   ',[(round((a[0]-LON0)*kx,1),round((LAT0-a[1])*kz,1)) for a in p[:7]],{k:v for k,v in e['attributes'].items() if v and not any(s in k.lower() for s in('shape','objectid','fid','date','datum'))} if len(e['attributes'])<25 else '')
