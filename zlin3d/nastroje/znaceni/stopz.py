"""stopz.py – zapíše příčné čáry ze stop73.json po ruční kontrole listu (vyřazené a přerušované podle pořadí). Jen jednou."""
import json,numpy as np
F='/home/user/Claud/zlin3d/zlin_znaceni.json';N=json.load(open(F));Q=[q for q in json.load(open('stop73.json')) if q[2]]
NE={12,14,16,28,31,37,43,44,53,54,58,62,63,66,73,74,78,90};PR={24,40,45,55,72,75,83}
def c(w,a,b):q=np.round(np.array([a,b])*20).astype(int);N['l'].append([w,int(q[0,0]),int(q[0,1]),int(q[1,0]-q[0,0]),int(q[1,1]-q[0,1])])
n=0
for k,q in enumerate(Q):
    if k in NE:continue
    a,b=np.array(q[0]),np.array(q[1]);L=np.hypot(*(b-a));u=(b-a)/L;n+=1
    if k in PR:
        for t in np.arange(0,L-.3,.95):c(35,a+u*t,a+u*min(t+.5,L))
    else:c(50,a,b)
json.dump(N,open(F,'w'),separators=(',',':'));print(n,len(N['l']))
