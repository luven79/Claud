import json,numpy as np
from shapely.geometry import Polygon,LineString,MultiPolygon
from shapely.ops import unary_union
from shapely import prepare
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));Z=json.load(open('reka84/zab.json'))
pts=[]
for i in(208,66,153,154,167,168,207):
    p=np.array(D['wl'][i][2]).reshape(-1,2);pts+=p.tolist() if not pts else p[1:].tolist()
A=np.array(pts);L=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];S=np.arange(0,L[-1],10);C=np.c_[np.interp(S,L,A[:,0]),np.interp(S,L,A[:,1])];U=np.gradient(C,axis=0);U/=np.hypot(*U.T)[:,None]
from shapely.geometry import box
B=box(-7300,-2600,4100,3000)
O=[Polygon(np.reshape(r[0],(-1,2)),[np.reshape(h,(-1,2)) for h in r[1:]]).buffer(0) for r in D['w']];O=[o for o in O if o.length>1500];print('OSM',[(round(o.area),[round(v) for v in o.bounds]) for o in O]);O=unary_union(O).intersection(B)
ZP=Polygon(Z[0][2][0],Z[0][2][1:]).buffer(0).intersection(B)
G=np.load('t5/Gz.npy',mmap_mode='r')
def g(x,z):
    a=(z+6800)/2;b=(x+7250)/2;i=np.clip(a.astype(int),0,4998);j=np.clip(b.astype(int),0,5623);u=a-i;v=b-j;return G[i,j]*(1-u)*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j]*u*(1-v)+G[i+1,j+1]*u*v
def w(P,c,u):
    n=np.array([-u[1],u[0]]);l=LineString([c-n*45,c+n*45]);x=P.intersection(l);gs=getattr(x,'geoms',[x]);b=None
    from shapely.geometry import Point
    for q in gs:
        if q.length and (b is None or q.distance(Point(c))<b[0]):b=(q.distance(Point(c)),q.length,*[((np.array(e)-c)@n) for e in q.coords[:]])
    return b if b and b[0]<8 else None
R=[]
t=np.arange(-30,30.1,.5)
for s,c,u in zip(S,C,U):
    if not(-7240<c[0]<3990):continue
    n=np.array([-u[1],u[0]]);h=np.asarray(g(c[0]+n[0]*t,c[1]+n[1]*t),float);o=w(O,c,u);z=w(ZP,c,u)
    m0=np.abs(t)<12;k=np.argmin(np.where(m0,h,1e9));lo=h[k];a=k
    while a>0 and h[a-1]<lo+.35:a-=1
    b=k
    while b<len(t)-1 and h[b+1]<lo+.35:b+=1
    R.append([s,*c,o[1] if o else 0,z[1] if z else 0,t[b]-t[a],t[a],t[b],lo,*(sorted(o[2:4]) if o else(0,0)),*(sorted(z[2:4]) if z else(0,0))])
R=np.array(R);np.save('reka84/sir.npy',R);np.set_printoptions(suppress=True,linewidth=200)
for a in range(0,len(R),40):print(np.round(np.median(R[a:a+40],0),1))
