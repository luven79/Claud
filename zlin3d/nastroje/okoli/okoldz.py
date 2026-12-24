# zlin_okoli_domy.json: obdélníky domů za okrajem modelu [x,z,š,d (půlmetry), úhel°, výška okapu dm, výška hřebene dm, barva střechy] za sebou
import json,math,numpy as np
from PIL import Image
from shapely.geometry import Polygon,box
from shapely import contains_xy
Z='/home/user/Claud/zlin3d/';LAT0,LON0=49.2263,17.6670;KX=111320*math.cos(math.radians(LAT0));KY=110540;A=box(-7260,-6800,4000,3200)
G={}
def tl(k,x,z):
    i=(k,x,z)
    if i not in G:
        try:im=np.asarray(Image.open(f"okoli/{k}2_{x}_{z}."+('jpg' if k=='c' else 'tif')));G[i]=im[...,:3].astype(float) if k=='c' else im.astype(float)
        except Exception:G[i]=None
    return G[i]
def sm(k,X,Y):
    o=np.full((len(X),3) if k=='c' else len(X),np.nan);ax=-9060+2500*((X+9060)//2500).astype(int);az=-8600+2500*((Y+8600)//2500).astype(int)
    for a,b in set(zip(ax.tolist(),az.tolist())):
        t=tl(k,a,b);m=(ax==a)&(az==b)
        if t is None:continue
        o[m]=t[np.clip(((Y[m]-b)/2).astype(int),0,1249),np.clip(((X[m]-a)/2).astype(int),0,1249)]
    return o
out=[];PAL=[];st=dict(vnitr=0,male=0,nizke=0);cs=[]
for f in json.load(open('okoli/domy.json')):
    g=f.get('geometry',{}).get('rings')
    if not g:continue
    p=Polygon([((x-LON0)*KX,(LAT0-y)*KY) for x,y in g[0]]);p=p if p.is_valid else p.buffer(0)
    if p.is_empty or p.area<24:st['male']+=1;continue
    if A.contains(p.centroid) or p.intersection(A).area>.2*p.area:st['vnitr']+=1;continue
    c=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];e=c[1]-c[0];f2=c[2]-c[1];l1,l2=np.hypot(*e),np.hypot(*f2)
    if l1<l2:e,f2,l1,l2=f2,e,l2,l1
    k=math.sqrt(p.area/(l1*l2));l1*=k;l2*=k;an=math.degrees(math.atan2(e[1],e[0]))%180;cx,cz=p.centroid.coords[0]
    x0,z0,x1,z1=p.bounds;X,Y=np.meshgrid(np.arange(x0,x1,1.),np.arange(z0,z1,1.));m=contains_xy(p.buffer(-.4),X.ravel(),Y.ravel());X,Y=X.ravel()[m],Y.ravel()[m]
    if len(X)<5:st['male']+=1;continue
    h=sm('dmp1g',X+.75,Y-.35)-np.nanmedian(sm('dmr5g',X,Y))
    if np.isnan(h).all():continue
    q=np.nanpercentile(h,[12,50,90])
    if q[1]<2.2:st['nizke']+=1;continue
    # hřeben: rozdíl výšek; plochá střecha má malý rozptyl
    gab=q[2]-q[0]>1.3 and l2<22;ev=max(2.2,q[0] if gab else q[1]);rg=q[2] if gab else ev;rg=min(rg,ev+l2*.6,ev+7);ev=min(ev,40)
    col=np.nanmedian(sm('c',X+1,Y+.5),0);cs.append(col)
    out.append([round(cx*2),round(cz*2),max(3,round(l2*2)),max(3,round(l1*2)),round(an),round(ev*10),round(max(rg,ev)*10)])
from sklearn.cluster import KMeans
cs=np.nan_to_num(np.array(cs),nan=120);km=KMeans(14,n_init=4,random_state=1).fit(cs);pal=['%02x%02x%02x'%tuple(int(v) for v in c) for c in km.cluster_centers_]
fl=[v for r,l in zip(out,km.labels_) for v in r+[int(l)]];json.dump({'b':pal,'d':fl},open(Z+'zlin_okoli_domy.json','w'),separators=(',',':'))
import os,collections
print(len(out),st,'sedlo',sum(r[6]>r[5] for r in out),pal,os.path.getsize(Z+'zlin_okoli_domy.json')//1024,'kB');print(np.percentile([r[5]/10 for r in out],[5,50,95,100]))
