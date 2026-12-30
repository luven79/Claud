# stromy (laser) uvnitř parkovišť, kde model nemá zelený ostrůvek
import json,numpy as np,os
from shapely.geometry import Polygon,Point
from shapely import contains_xy
from shapely.ops import unary_union
S='/tmp/claude-0/s/296628641854/scratchpad/';src=open('chst0.py').read();a=src.index('N=1250;c={}');b=src.index('gr=lambda');ns={'np':np,'os':os,'S':S};exec(src[a:b],ns);dsm=ns['dsm'];G=np.load('t5/Gz.npy',mmap_mode='r');SB=np.load('skB.npy',mmap_mode='r');H=np.load('hrM.npy',mmap_mode='r')
Z='/home/user/Claud/zlin3d/';pk=json.load(open(Z+'zlin.json'))['pk'];pe={(e[0],e[1]):e[2] for e in json.load(open(Z+'zlin_sirky.json'))['pe']}
R=[]
for P in pk:
    p=Polygon(list(zip(P[::2],P[1::2]))).buffer(0);q=p.buffer(-2)
    if q.is_empty or p.area<200:continue
    e=[Polygon(list(zip(r[::2],r[1::2]))).buffer(1) for r in pe.get((P[0],P[1]),[])]
    if e:q=q.difference(unary_union(e))
    if q.is_empty:continue
    x0,z0,x1,z1=q.bounds;X,Y=np.meshgrid(np.arange(x0,x1,1.),np.arange(z0,z1,1.));m=contains_xy(q,X,Y);x,z=X[m],Y[m]
    if len(x)<50:continue
    iz,ix=((z+6800)*2).astype(int),((x+7250)*2).astype(int);ok=(iz<20000)&(ix<22500)&(iz>=0)&(ix>=0);x,z,iz,ix=x[ok],z[ok],iz[ok],ix[ok]
    h=dsm(x-.75,z+.35)-G[((z+6800)/2).astype(int),((x+7250)/2).astype(int)];t=(h>4)&(SB[iz,ix]==0);g=t&(H[iz,ix]==1)
    if g.sum()>60:R.append((int(g.sum()),int(t.sum()),round(p.area),round(float(x[g].mean())),round(float(z[g].mean())),P[0],P[1]))
R.sort(reverse=True);print(len(pk),len(R));[print(r) for r in R[:45]];json.dump(R,open('baz/ostr.json','w'))
