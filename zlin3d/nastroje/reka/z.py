import json,urllib.request,urllib.parse,sys
import numpy as np
LAT0,LON0=49.2263,17.6670;KX=111320*np.cos(np.radians(LAT0));KY=110540
U='https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer/%d/query?'
def q(l,b):
    x0,z0,x1,z1=b;g=f'{LON0+x0/KX},{LAT0-z1/KY},{LON0+x1/KX},{LAT0-z0/KY}'
    p=dict(geometry=g,geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields='*',returnGeometry='true',f='json',geometryPrecision=7)
    return json.load(urllib.request.urlopen(U%l+urllib.parse.urlencode(p),timeout=60)).get('features',[])
f=lambda r:[[round((a-LON0)*KX,2),round(-(b-LAT0)*KY,2)] for a,b in r]
O={}
for l in(132,):
    for x in range(-7300,4100,1500):
        for ft in q(l,(x,-2600,x+1500,3000)):
            O[(l,ft['attributes'].get('objectid') or ft['attributes'].get('OBJECTID') or str(ft['attributes']))]=(ft['attributes'],[f(r) for r in ft['geometry']['rings']])
R=[[k[0],a,r] for k,(a,r) in O.items()];json.dump(R,open('reka84/zab.json','w'),ensure_ascii=False)
from shapely.geometry import Polygon
for l,a,r in R:
    P=Polygon(r[0])
    if P.area>2500:print(l,{k:v for k,v in a.items() if v and k in('nazev','NAZEV','typ_txt','typvodnipl_txt','jmeno')} or list(a.items())[:6],round(P.area),[round(v) for v in P.bounds])
