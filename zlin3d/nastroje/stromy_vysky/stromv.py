import json,numpy as np
from scipy.spatial import cKDTree
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
d,_=r('mal_d.txt');P=np.array([[q[1],q[2]] for q in d]);T=cKDTree(P);O=json.load(open('strm.json'));v=[];w=[]
for q in O:
    i,ex,g,rs,pt,st,y10,A,h,s,kd,x,z,fl,cs=q
    lim=4.2 if A<30 else 5.2 if A<60 else 7 if A<100 else 9
    if ex<.4 or h<=lim or s in('komin','kapl','dlnon'):continue
    nb=[d[k] for k in T.query_ball_point([x,z],45) if d[k][0]!=i];hn=[n[5] for n in nb if np.hypot(n[1]-x,n[2]-z)<(A**.5+n[3]**.5)*.62+.8 and n[3]>.6*A]
    (w if hn and max(hn)>.8*h else v).append([i,x,z,A,s,h,round(max(hn),1) if hn else 0,ex,rs])
print(len(v),'samostatné;',len(w),'u stejně vysokého souseda')
v.sort(key=lambda q:q[3]);json.dump(v,open('mal_c.json','w'));json.dump(w,open('mal_w.json','w'))
