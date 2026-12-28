"""stojící auta v celém městě: v jízdním pruhu hlavní ulice / osamělá šikmá u ulice / na chodníku"""
import json,numpy as np,pickle
from shapely.geometry import LineString
from shapely import STRtree,points,distance,line_locate_point,line_interpolate_point,get_coordinates,box,affinity
P=json.loads(json.loads(open('cst.txt').read()[5:]));J=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'));A=np.array(J['a'],float).reshape(-1,4);xy=A[:,:2]/10;n=len(A)
def ln(f):return [(p,LineString(np.array(p[4]).reshape(-1,2))) for p in P if f(p) and len(p[4])>=4 and np.ptp(np.array(p[4]).reshape(-1,2),0).max()>.5]
R=ln(lambda p:p[1] in('primary','secondary','tertiary','residential','unclassified','motorway'));F=ln(lambda p:p[1] in('footway','pedestrian','cycleway','path'))
PT=points(xy)
def near(L,r):
    T=STRtree([l for _,l in L]);a,b=T.query(PT,predicate='dwithin',distance=r);g=np.array([l for _,l in L]);w=np.array([(p[2] or 3)/2 for p,_ in L]);d=distance(PT[a],g[b]);e=d-w[b];B=np.full(n,99.);I=np.full(n,-1)
    o=np.argsort(-e);B[a[o]]=e[o];I[a[o]]=b[o];return B,I,g
rb,ri,rg=near(R,16);fb,fi,fg=near(F,8)
def ang(I,g):
    o=np.full(n,np.nan);m=I>=0;s=line_locate_point(g[I[m]],PT[m]);a=get_coordinates(line_interpolate_point(g[I[m]],np.maximum(s-1.5,0)));b=get_coordinates(line_interpolate_point(g[I[m]],s+1.5));o[m]=np.degrees(np.arctan2(b[:,1]-a[:,1],b[:,0]-a[:,0]));return o
rel=abs((A[:,2]-ang(ri,rg)+90)%180-90)
cl=np.array([R[i][0][1] if i>=0 else '' for i in ri])
main=np.isin(cl,['primary','secondary','tertiary','motorway'])
from scipy.spatial import cKDTree
K=cKDTree(xy);par=np.zeros(n,int)
for i,q in enumerate(K.query_ball_point(xy,6.5)):
    par[i]=sum(1 for j in q if j!=i and abs((A[j,2]-A[i,2]+90)%180-90)<14)
a1=main&(rb<-1.0)
a2=(rb<5)&(rel>14)&(par==0)
a3=(fb<-.3)&~(a1|a2)
print(n,'v pruhu',a1.sum(),'osamělá šikmá',a2.sum(),{c:int((a2&(cl==c)).sum()) for c in set(cl)},'na chodníku',a3.sum())
print('hlavní tah osamělá šikmá',(a2&main).sum(), 'rel 14-76',(a2&(rel<76)).sum())

av=J=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json')).get('av',[])
hw=np.array([(R[i][0][2] or 3)/2 if i>=0 else 0 for i in ri]);dax=rb+hw
b1=main&(rel<16)&(rb<4.5)
b2=~main&(rel<16)&(rb<-1.75)
b3=main&(rel>=16)&(rb<-.3)
print('hlavní podél',b1.sum(),'vedlejší uprostřed',b2.sum(),'napříč v hlavní',b3.sum())
import ps4;ps4.A=A
ps4.listy(np.flatnonzero(b1).tolist(),'uA');ps4.listy(np.flatnonzero(b2).tolist(),'uB');ps4.listy(np.flatnonzero(b3).tolist(),'uC')
