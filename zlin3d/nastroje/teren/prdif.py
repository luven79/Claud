import json,numpy as np,collections,sys
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
o,nm=r('pric_69_r75.txt')[:2];n=r('pric_69.txt')[0];A=np.array(o).reshape(-1,7);B=np.array(n).reshape(-1,7);print(A.shape,B.shape)
from scipy.spatial import cKDTree
c=collections.Counter();d={}
KA={}
for t in A:KA[(t[0],t[2],t[3])]=t[4]
for t in B:
    q=KA.get((t[0],t[2],t[3]))
    if q is None or t[1]!=1:continue
    if abs(t[4])>25 and abs(t[4])-abs(q)>4:c[t[0]]+=1;d.setdefault(t[0],[]).append((t[2],t[3],q,t[4]))
print(sum(c.values()));
for k,v in c.most_common(30):e=d[k];print(k,nm[k],v,e[0],e[len(e)//2],e[-1])
