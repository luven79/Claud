"""Cesty z mapy, které v laseru překonávají svislý skok (>1,2 m na 2 m): schodiště, konec cesty nebo podjezd."""
import json,numpy as np
from scipy.ndimage import map_coordinates
P=json.loads(json.loads(open('cst.txt').read()[5:]));G=np.load('t5/G.npy');G0=np.load('t5/G0.npy')
ter=lambda x,z,G=G0:map_coordinates(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1)
M=json.load(open('/home/user/Claud/zlin3d/zlin_mosty.json'));B=[]
for q in M['b']:B.append((np.array(q[4]).reshape(-1,2),q[2]/2+3))
for q in M['l']:B.append((np.array(q[0]).reshape(-1,2),q[1]/2+2))
def most(x,z):
    for p,w in B:
        for a,b in zip(p,p[1:]):
            d=b-a;t=np.clip(((x-a[0])*d[0]+(z-a[1])*d[1])/(d@d+1e-9),0,1)
            if np.hypot(x-a[0]-d[0]*t,z-a[1]-d[1]*t)<w:return True
    return False
O=[]
for n,r in enumerate(P):
    if r[1] in('steps','rail') or r[6]:continue
    l=np.array(r[4],float).reshape(-1,2);d=np.hypot(*np.diff(l,axis=0).T);s=np.r_[0,np.cumsum(d)]
    if s[-1]<4:continue
    t=np.arange(0,s[-1],.5);x,z=np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1]);h=ter(x,z);j=abs(h[4:]-h[:-4]);k=int(j.argmax())
    while j[k]>1.15:
        if not most(x[k+2],z[k+2]):O.append((round(float(j[k]),1),r[1],r[2],round(float(x[k+2]),1),round(float(z[k+2]),1),n))
        j[max(0,k-16):k+17]=0;k=int(j.argmax())
O.sort(key=lambda o:-o[0]);print(len(O));from collections import Counter;print(Counter(o[1] for o in O))
for o in O[:70]:print(*o)
json.dump(O,open('skok.json','w'))
