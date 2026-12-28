import json,numpy as np,sys
t=open(sys.argv[1]).read()[5:];d=json.loads(json.loads(t)) if t.strip().startswith('"') else json.loads(t)
print(d['mn'][:30]);P=np.array(d['P'],float);ok=P[:,3]>-1e3;print(len(P),(~ok).sum());P=P[ok];g=P[:,4]-P[:,3]
for k in(0,1,2,3):
  for v in(0,1):
    q=(P[:,0]==k)&(P[:,5]==v)
    if q.sum():print(k,'av' if v else '--',q.sum(),'povrch nad H',np.percentile(P[q,3],[5,25,50,75,95]).round(3),'počátek auta nad povrchem',np.percentile(g[q],[2,10,25,50,75,90,98]).round(3))
