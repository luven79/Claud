import json,numpy as np
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
from collections import Counter,defaultdict
N=json.loads(json.loads(open('cerp/ring.txt').read()[5:]))
R=json.load(open('cuzkv/RUIAN_3.json'));P=[];A=[]
for a,g in R:
    if not g:continue
    try:p=Polygon(np.array(g[0]).reshape(-1,2)).buffer(0)
    except Exception:continue
    if p.area>5:P.append(p);A.append(a)
T=STRtree(P);O=[];C=Counter()
for q in N:
    r=np.array(q[1]).reshape(-1,2);p=Polygon(r).buffer(0)
    if p.area<8 or p.centroid.x<-3500:continue
    b=max(((P[i].intersection(p).area,i) for i in T.query(p)),default=(0,-1))
    v=A[b[1]].get('zpusobvyuzitikod') if b[0]>.5*p.area else None
    C[(q[2],v)]+=1;O.append((q,p,v,A[b[1]] if v else None))
if __name__=='__main__':
    for s in('house','panelak','panel','brick','plain','bata','obec','shed'):print(s,sorted(((v,n) for (st,v),n in C.items() if st==s),key=lambda t:-t[1]))
