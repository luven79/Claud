"""nn79.py – kandidáti chybějících aut ze sítě autnn3 (nejsou v modelu), roztřídění a listy výřezů"""
import json,numpy as np,glob,sys,cv2
from scipy.spatial import cKDTree as K
from shapely.geometry import Polygon,Point,LineString
from shapely import STRtree
TH=float(sys.argv[1]) if len(sys.argv)>1 else .5
D=np.load('autnn3.npy');T=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'));A=np.array(T['a'],float).reshape(-1,4)[:,:2]/10
d,_=K(A).query(D[:,:2]);S=D[(d>2.4)&(D[:,3]>TH)];print('síť',len(D),'bez auta v modelu',len(S))
R=[]
for f in glob.glob('zaloha*/zlin_auta.json'):
    a=np.array(json.load(open(f))['a'],float).reshape(-1,4)[:,:2]/10;e,_=K(A).query(a);R.append(a[e>2.2])
d,_=K(np.vstack(R)).query(S[:,:2]);old=d<2
J=json.loads(open('ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
P=[Polygon(np.array(q[0][0]).reshape(-1,2)).buffer(0) for q in J if q and len(q[0][0])>=6];t=STRtree(P);nb=np.array([len(t.query(Point(*s[:2]),predicate='within'))>0 for s in S])
C=json.loads(json.loads(open('cst.txt').read()[5:]));L=[];w=[]
for r in C:
    if r[1] in('primary','secondary','tertiary','residential','unclassified','motorway','living_street'):
        p=np.array(r[4],float).reshape(-1,2)
        for a,b in zip(p[:-1],p[1:]):L.append(LineString([a,b]));w.append((r[2],r[1] in('primary','secondary','motorway')))
tl=STRtree(L);bo=np.full(len(S),9.);big=np.zeros(len(S),bool)
for n,s in enumerate(S):
    q=Point(*s[:2])
    for i in tl.query(q.buffer(8)):
        e=q.distance(L[i])-w[i][0]/2
        if e<bo[n]:bo[n]=e;big[n]=w[i][1]
road=np.where(big,bo<-.3,bo<-1.7)
print('dříve vyřazené',old.sum(),'střecha',nb.sum(),'vozovka',road.sum())
np.save('n79s.npy',np.c_[S,bo][nb&~road]);k=~(old|nb|road);S=np.c_[S,bo][k];print('zbývá',len(S),[(q,int((S[:,3]>q).sum())) for q in(.5,.6,.7,.8,.9)]);np.save('n79.npy',S)
