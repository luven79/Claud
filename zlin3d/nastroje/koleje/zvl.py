import json,subprocess,math,urllib.parse,numpy as np,re
s=open('/home/user/Claud/zlin3d/build_domy.py').read();m=re.search(r'LAT0,LON0=.*',s);print(m and m.group(0)[:200])
LAT0,LON0=49.2263,17.6670;KY=111320.;KX=111320*math.cos(math.radians(LAT0))
for k in('KX','KY'):
    q=re.search(k+r'\s*=\s*([^;\n,]+)',s);print(k,q and q.group(1))
def ask(l,x0,z0,x1,z1):
    q=dict(f='json',where='1=1',geometry=f'{LON0+x0/KX},{LAT0-z1/KY},{LON0+x1/KX},{LAT0-z0/KY}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',geometryPrecision=7)
    return json.loads(subprocess.run(['curl','-s','https://ags.cuzk.gov.cz/arcgis/rest/services/ZABAGED_POLOHOPIS/MapServer/%d/query?'%l+urllib.parse.urlencode(q)],capture_output=True,text=True).stdout)
Z=[]
for l in(75,76):
    r=ask(l,-7250,-1200,4000,3200);print(l,len(r.get('features',[])),r.get('error'))
    for f in r.get('features',[]):
        for p in f['geometry']['paths']:Z.append((l,[((a-LON0)*KX,(LAT0-b)*KY) for a,b in p]))
S=np.array([(*p[k],*p[k+1],l) for l,p in Z for k in range(len(p)-1)]);np.save('zvl.npy',S)
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));W=json.load(open('/home/user/Claud/zlin3d/zlin_zapad.json'));print(W.keys())
def dist(x,z):
    d=S[:,2:4]-S[:,:2];t=np.clip(((x-S[:,0])*d[:,0]+(z-S[:,1])*d[:,1])/((d**2).sum(1)+1e-9),0,1);e=np.hypot(S[:,0]+t*d[:,0]-x,S[:,1]+t*d[:,1]-z);k=e.argmin();return e[k],int(S[k,4])
for src,RR in(('z',D['r']),('w',W.get('r',[]))):
  for i,r in enumerate(RR):
    if r[0]!='rail':continue
    l=r[3];s=0;o=[]
    for k in range(0,len(l)-3,2):
        d=math.hypot(l[k+2]-l[k],l[k+3]-l[k+1]);n=max(1,int(d/10))
        for q in range(n):
            t=q/n;x=l[k]+(l[k+2]-l[k])*t;z=l[k+1]+(l[k+3]-l[k+1])*t
            if -7250<x<4000:e=dist(x,z);o.append(('T' if e[1]==75 else 'v') if e[0]<4 else '-')
        s+=d
    print(src,i,round(s),''.join(o)[:120])
