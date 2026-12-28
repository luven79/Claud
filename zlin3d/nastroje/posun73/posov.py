import pickle,json,numpy as np
from osy73s import P,D,geo
S=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'));H={e[0] for e in S['ox']}
Z=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['r'];n0=len(Z)
def f(nm,sel):
    N=[];V=[]
    for k,(t,A,B) in D.items():
        g=np.isfinite(A)&(B-A<9)
        if g.sum()<6 or not sel(k):continue
        c,n=geo(k,t[g]);N.append(n);V.append((A+B)[g]/2)
    N=np.vstack(N);V=np.hstack(V);w=np.ones(len(V))
    for _ in range(15):v=np.linalg.lstsq(N*w[:,None],V*w,rcond=None)[0];r=V-N@v;w=1/np.sqrt(1+(r/.3)**2)
    print(nm,len(V),'posun',v.round(2),'zbytek',np.median(abs(r)).round(2))
f('neposouvané OSM',lambda k:k<n0 and k not in H);f('neposouvané chodníky',lambda k:k<n0 and k not in H and P[k][1]=='footway');f('neposouvané ulice',lambda k:k<n0 and k not in H and P[k][1]=='residential');f('posunuté v ox',lambda k:k in H);f('doplněné',lambda k:k>=n0)
