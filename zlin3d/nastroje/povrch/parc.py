"""parc.py – parcely RÚIAN (druh pozemku a způsob využití) po dlaždicích 1 km → parc/i_j.json: [[druh, využití, [obrys…]],…]; zdroj ČÚZK, CC BY 4.0"""
import json,subprocess,math,os,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540
U='https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/5/query'
def one(t):
    i,j=t;f=f'parc/{i}_{j}.json'
    if os.path.exists(f):return 0
    x0,z0=i*1000,j*1000;x1,z1=x0+1000,z0+1000;R=[];off=0
    while 1:
        q=dict(f='json',where='1=1',geometry=f'{LON0+x0/KX},{LAT0-z1/KY},{LON0+x1/KX},{LAT0-z0/KY}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='objectid,druhpozemkukod,zpusobyvyuzitipozemku',returnGeometry='true',geometryPrecision=7,resultOffset=off,resultRecordCount=4000,orderByFields='objectid')
        for k in range(4):
            r=subprocess.run(['curl','-s','-m','80',U,'--data',urllib.parse.urlencode(q)],capture_output=True,text=True).stdout
            try:
                d=json.loads(r)
                if 'features' in d:break
            except ValueError:pass
            print('znovu',t,r[:100],flush=True);time.sleep(3*(k+1))
        else:return -1
        for e in d['features']:
            a=e['attributes'];g=(e.get('geometry') or {}).get('rings',[]);R.append([a['objectid'],a['druhpozemkukod'],a['zpusobyvyuzitipozemku'],[[round(c,2) for p in r for c in((p[0]-LON0)*KX,(LAT0-p[1])*KY)] for r in g]])
        if not d.get('exceededTransferLimit') or not d['features']:break
        off+=len(d['features'])
    json.dump(R,open(f,'w'));return len(R)
T=[(i,j) for i in range(-8,4) for j in range(-7,4)]
with ThreadPoolExecutor(3) as p:print(sum(p.map(one,T)),'parcel')
