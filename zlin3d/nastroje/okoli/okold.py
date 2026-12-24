# domy v pásu 1800 m za okrajem modelu: půdorysy RÚIAN + DMP/DMR po 2 m
import json,math,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;A=(-7260,-6800,4000,3200);W=1800
U='https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer/3/query'
def bb(b):return ','.join('%.8f'%v for v in(LON0+b[0]/KX,LAT0-b[3]/KY,LON0+b[2]/KX,LAT0-b[1]/KY))
def q(b,off):
    f=os.path.join('okoli',f'r_{b[0]}_{b[1]}_{off}.json')
    if not os.path.exists(f):
        subprocess.run(['curl','-sL','-m','90','-G','-o',f,U]+sum([['--data-urlencode',x] for x in(f'geometry={bb(b)}','geometryType=esriGeometryEnvelope','inSR=4326','outSR=4326','spatialRel=esriSpatialRelIntersects','outFields=kod,typstavebnihoobjektukod,zpusobvyuzitikod,pocetpodlazi,zastavenaplocha','returnGeometry=true','orderByFields=kod',f'resultOffset={off}','resultRecordCount=1000','f=json')],[]))
    try:d=json.load(open(f))
    except Exception:os.remove(f);return []
    F=d.get('features',[]);
    if 'error' in d:print(b,d['error']);os.remove(f)
    return F+(q(b,off+1000) if len(F)==1000 else [])
T=[]
s=1250
for x in range(-9060,5800,s):
    for z in range(-8600,5000,s):
        if x>=A[0] and x+s<=A[2] and z>=A[1] and z+s<=A[3]:continue
        T.append((x,z,min(x+s,5800),min(z+s,5000)))
def ras(a):
    k,x,z=a;f=f'okoli/{k}2_{x}_{z}.tif'
    if os.path.exists(f) and os.path.getsize(f)>10000:return 'mam'
    b=(x,z,x+2500,z+2500);u=f'https://ags.cuzk.gov.cz/arcgis2/rest/services/{k}/ImageServer/exportImage?bbox={bb(b)}&bboxSR=4326&imageSR=4326&size=1250,1250&format=tiff&pixelType=F32&interpolation=RSP_BilinearInterpolation&adjustAspectRatio=false&f=image'
    r=subprocess.run(['curl','-sL','-m','110','-o',f,'-w','%{http_code} %{size_download}',u],capture_output=True,text=True);return r.stdout
if __name__=='__main__':
    n=0;S={}
    with ThreadPoolExecutor(3) as e:
        for F in e.map(lambda b:q(b,0),T):
            for o in F:S[o['attributes']['kod']]=o
    print('domů',len(S));json.dump(list(S.values()),open('okoli/domy.json','w'))
    J=[(k,x,z) for k in('dmr5g','dmp1g') for x in range(-9060,5800,2500) for z in range(-8600,5000,2500) if not(x>=A[0] and x+2500<=A[2] and z>=A[1] and z+2500<=A[3])]
    with ThreadPoolExecutor(3) as e:R=list(e.map(ras,J))
    print(len(J),{r:R.count(r) for r in set(R)})
