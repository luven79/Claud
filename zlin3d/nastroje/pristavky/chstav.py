import json,numpy as np,sys,math
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely import STRtree,contains_xy
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
L=json.load(open(S+'chybi2.json'));G=np.load(S+'dmr2.npy')-224.4413
PK=[1,2,5,7,8,9,10,19,20,32,34,35,47,48,50,52,55,56,58,59,61,64,65,71,74,75,76,82,83,85,88,94,95,104,105,106,107,111,116,121,123,125,127,128,131,132,133,135,141,147,150,151,152,153,154,155,157,159,161,163,166,167,169,170,171,174,179,180,181,185,187,189,191,192,193,195,196,197,199,200,201,202,203,204,205,210,211,212,215,217,218,219,220,221,222,223,224,225,226,233,237,238,241,243,246,249,250,251,253,254,255,256,257,258,259,260,261,262,264,265,267,268,270,273,277,278,287,293,296,297,300,303,304,305,306,307,310,313,316,317,319,322,323,324,329,330,332,333,334,336,337,339,341,344,347,348]
def pg(g):
    try:
        P=Polygon(np.array(g[0]).reshape(-1,2),[np.array(q).reshape(-1,2) for q in g[1:] if len(q)>=8]).buffer(0);return P if P.area>1 else None
    except Exception:return None
B=[pg(b[4]) for b in json.load(open(Z+'zlin.json'))['b']]
for f in('domy','zapad','doplnky'):
    for o in json.load(open(Z+f'zlin_{f}.json'))['n']:
        r=o[0] if isinstance(o[0][0],(int,float)) else o[0][0]
        B.append(pg([[v/10 for v in r]]))
B=[p for p in B if p is not None];TB=STRtree(B)
import os
RU=[];sn=set()
for f in('cuzkv/RUIAN_3.json','mal/cuzkv/RUIAN_3.json','cuzkv/ZABAGED_POLOHOPIS_99.json','mal/cuzkv/ZABAGED_POLOHOPIS_99.json','cuzkv/ZABAGED_POLOHOPIS_105.json'):
    if not os.path.exists(S+f):print('neni',f);continue
    for a,g in json.load(open(S+f)):
        P=pg(g) if g else None
        if P is not None and P.area>9:RU.append((P,f,a))
TR=STRtree([r[0] for r in RU])
N=1250;c={}
def tile(i,j):
    if (i,j) not in c:
        p=S+(f'dsm/{i}_{j}.npy' if i>=0 else f'mal/dsm/{i}_{j}.npy');c[i,j]=np.load(p)/100. if os.path.exists(p) else None
    return c[i,j]
def dsm(x,z):
    x=np.asarray(x);z=np.asarray(z);o=np.full(x.shape,np.nan);ix=np.floor((x+3500)/N).astype(int);iz=np.floor((z+6800)/N).astype(int)
    for a in set(zip(ix.ravel().tolist(),iz.ravel().tolist())):
        t=tile(*a)
        if t is None:continue
        m=(ix==a[0])&(iz==a[1]);o[m]=t[np.clip((z[m]+6800-a[1]*N).astype(int),0,N-1),np.clip((x[m]+3500-a[0]*N).astype(int),0,N-1)]
    return o
gr=lambda x,z:G[np.clip(((np.asarray(z)+6800)/2).astype(int),0,G.shape[0]-1),np.clip(((np.asarray(x)+3500)/2).astype(int),0,G.shape[1]-1)]
def col(P):
    x0,z0,x1,z1=P.bounds;X,Y=np.meshgrid(np.arange(x0,x1,.5),np.arange(z0,z1,.5));m=contains_xy(P.buffer(-.6),X.ravel(),Y.ravel());v=[]
    for x,z in list(zip(X.ravel()[m],Y.ravel()[m]))[:3000]:
        i,j=int((x+3500)//N),int((z+6800)//N);k=('o',i,j)
        if k not in c:p=S+f'ort/{i}_{j}.jpg';c[k]=np.asarray(Image.open(p).convert('RGB')) if os.path.exists(p) else None
        if c[k] is None:continue
        o=c[k];v.append(o[min(o.shape[0]-1,int((z+6800-j*N)*2)),min(o.shape[1]-1,int((x+3500-i*N)*2))])
    if len(v)<6:return ''
    v=np.array(v,float);s=v.sum(1);k=v[(s>=np.quantile(s,.4))&(s<=np.quantile(s,.9))];return ''.join('%02x'%int(q) for q in np.median(k,0))
out=[];uz=[]
for k in PK:
    a,x,z,h,_,_=L[k];R=max(18,math.sqrt(a)*2+8);x0,z0=math.floor(x-R),math.floor(z-R);n=int(2*R)+1
    X,Y=np.meshgrid(np.arange(n)+x0+.5,np.arange(n)+z0+.5);hh=dsm(X,Y)-gr(X,Y);hh=np.nan_to_num(hh)
    near=[B[i] for i in TB.query(box(x0,z0,x0+n,z0+n))]+uz;U=unary_union([q.buffer(.4) for q in near]) if near else Polygon()
    # RÚIAN/ZABAGED
    best=None
    for i in TR.query(Point(x,z).buffer(2)):
        P,f,at=RU[i]
        Q=P.difference(U).buffer(-.8).buffer(.8,join_style=2)
        for q in getattr(Q,'geoms',[Q]):
            if q.is_empty or q.area<9 or q.distance(Point(x,z))>1.5:continue
            m=contains_xy(q.buffer(-.7),X,Y)
            if m.sum()<5 or (hh[m]>2).mean()<.75:continue
            if best is None or q.area>best[0].area:best=(q,f[-10:-5],at.get('pocetpodlazi') or 0)
    if best is None:
        m=(hh>max(2.1,h*.6))&(hh<h*1.5+1)&~(contains_xy(U,X,Y) if not U.is_empty else np.zeros_like(X,bool));m=nd.binary_opening(m);l,cn=nd.label(m)
        i,j=int(z-z0),int(x-x0);q=l[max(0,i-2):i+3,max(0,j-2):j+3];q=q[q>0]
        if not len(q):print('nic',k,x,z);continue
        t=np.bincount(q).argmax();M=l==t;pts=unary_union([box(x0+v,z0+u,x0+v+1,z0+u+1) for u,v in zip(*np.nonzero(M))]).buffer(.01);pts=max(getattr(pts,'geoms',[pts]),key=lambda q:q.area)
        r=pts.minimum_rotated_rectangle;f=pts.area/r.area
        if f>.72:
            # zmenšit obdélník na plochu součásti
            q=r.buffer(-(r.area-pts.area)/r.length*.8,join_style=2)
        else:q=pts.simplify(1.3).buffer(-.3).buffer(.3,join_style=2)
        q=q.difference(U) if q.intersection(U).area>.5 else q;q=max(getattr(q,'geoms',[q]),key=lambda v:v.area)
        if q.is_empty or q.area<9:print('male',k,x,z);continue
        best=(q,'laser %.2f'%f,0)
    q,src,fl=best;q=q.simplify(.15);m=contains_xy(q.buffer(-.8),X,Y);m=m if m.sum()>4 else contains_xy(q,X,Y);H=np.median((hh+gr(X,Y))[m]);hm=float(np.median(hh[m]));sd=float(np.percentile(hh[m],90)-np.percentile(hh[m],10))
    if hm<2.1:print('nizke',k,hm);continue
    A=q.area;kd=0 if A<70 and hm<5 else 3 if hm>10 and A<900 else 2 if A>300 else 1 if hm>4.5 else 0
    uz.append(q);out.append([[np.round(np.array(r.coords)[:-1]*10).astype(int).ravel().tolist() for r in [q.exterior,*[w for w in q.interiors if Polygon(w).area>6]]],kd,round(float(H)*10),col(q),round(A),src,round(hm,1),round(sd,1),k])
print(len(out))
for o in out:print(o[8],[round(L[o[8]][1]),round(L[o[8]][2])],o[1],'A',o[4],o[5],'h',o[6],'sd',o[7],o[3],end=' | ')
json.dump(out,open(S+'chstav.json','w'))
