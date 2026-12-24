import json,sys,collections,numpy as np
from multiprocessing import Pool
exec(open('/tmp/claude-0/s/296628641854/scratchpad/slozw.py').read().split("def pls(g)")[0].replace("def no(k):sk[k]=sk.get(k,0)+1",""))
a=json.load(open(S+'stylb52.json'));T=[];C=collections.Counter();H=[]
for i,m in M.items():
    if m[3]:continue
    P=SL.cist(Polygon(np.array(m[4]).reshape(-1,2)))
    if P.geom_type!='Polygon' or P.area<30:C['malé']+=1;continue
    if RUC(i):C['ručně']+=1;continue
    Q=P.buffer(-.8)
    if Q.is_empty:C['úzké']+=1;continue
    b=Q.bounds;X,Z=np.meshgrid(np.arange(b[0],b[2],.7),np.arange(b[1],b[3],.7));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z);X,Z=X[k],Z[k]
    if len(X)<20:C['málo']+=1;continue
    Y=np.asarray(dsm(X,Z),float);g=min(gr(*c) for c in P.exterior.coords);md=float(np.nanmedian(Y));r=float(np.nanpercentile(Y,92)-np.nanpercentile(Y,8))
    C[a[i][0]]+=1;H.append((i,a[i][0],a[i][1],round(float(md-g),1),round(r,1),round(P.area),round(P.centroid.x),round(P.centroid.y)));k=np.isfinite(Y)&(abs(Y-md)<7)
    if k.mean()>.9:T.append((i,m[4],{'t':1},X[k].tolist(),Z[k].tolist(),Y[k].tolist()))
print(C);json.dump(H,open(S+'bezd.json','w'))
R2=[r for r in map(SL.one,T) if r]
json.dump(R2,open(S+'slozn.json','w'));print(len(T),len(R2),sum(r[3]<=.42 and r[3]<.62*r[2] or r[3]<=.6 and r[3]<.35*r[2] for r in R2))
for st in('house','brick','plain','shed','panelak','panel','obec','bata'):
    d=[h[3]-h[2] for h in H if h[1]==st]
    if d:print(st,len(d),'rozdíl výšky',np.percentile(d,[5,25,50,75,95]).round(1),'plochých',sum(h[4]<1.1 for h in H if h[1]==st))
