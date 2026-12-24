import json,numpy as np,shapely,glob,os
from shapely.geometry import Polygon
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));A=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))
G=np.load('dmr2.npy',mmap_mode='r');T={}
def tile(i,j):
    if (i,j) not in T:
        f=f'dsm/{i}_{j}.npy';T[i,j]=np.load(f,mmap_mode='r') if os.path.exists(f) else None
    return T[i,j]
def hh(P):
    x0,z0,x1,z1=P.bounds;xs,zs=np.meshgrid(np.arange(np.floor(x0)+.5,x1),np.arange(np.floor(z0)+.5,z1));m=shapely.contains_xy(P,xs,zs);o=[]
    for x,z in zip(xs[m],zs[m]):
        i,j=int((x+3500)//1250),int((z+6800)//1250);t=tile(i,j)
        if t is None:continue
        try:o.append(t[int(z+6800-j*1250),int(x+3500-i*1250)]/100-(G[int((z+6800)/2),int((x+3500)/2)]-224.44))
        except IndexError:pass
    return np.array(o)
def it():
    for q,o in enumerate(A['n']):yield 'n',q,np.array(o[0],float).reshape(-1,2)/10,o[2]
    for q,o in enumerate(D['b']):
        if o[4] and o[4][0]:yield 'b',q,np.array(o[4][0],float).reshape(-1,2),o[7] if len(o)>7 else 0
R=[]
for nm,q,pp,ty in it():
        if len(pp)<3:continue
        P=Polygon(pp).buffer(0)
        if P.area<12:continue
        h=hh(P.buffer(-.5))
        if len(h)<4:continue
        c=P.representative_point();R.append([nm,q,round(c.x),round(c.y),round(P.area),round(float(np.median(h)),1),round(float(np.mean(h>1.8)),2),ty])
L=[r for r in R if r[6]<.25]
L.sort(key=lambda r:-r[4]);print(len(R),len(L));json.dump(L,open('duch.json','w'))
for r in L[:70]:print(r)
