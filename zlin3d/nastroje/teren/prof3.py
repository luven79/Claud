import numpy as np,json
from scipy.spatial import cKDTree
b=np.load('zbyva.npy');b=b[abs(b[:,4])>60];P=np.load('pas.npz');X,Z,Y,V=P['X'],P['Z'],P['Y'],P['V'];tr=cKDTree(np.c_[X,Z]);Q=np.load('pas2.npz');t2=cKDTree(np.c_[Q['X'],Q['Z']]);HR=np.load('t5/rov.npz')['R'];hr=[HR[HR[:,0]==j][:,1:3] for j in np.unique(HR[:,0])];hc=cKDTree(np.vstack([q+(r-q)*s for h in hr for q,r in zip(h,np.roll(h,-1,0)) for s in np.linspace(0,1,int(np.hypot(*(r-q)))+2)]))
H=json.loads(json.loads(open('pric_80.txt').read()[5:]))
import collections;C=collections.Counter();ex=collections.defaultdict(list)
for r in b:
    j=tr.query_ball_point(r[2:4],1.6);k=t2.query_ball_point(r[2:4],1.6);dh=hc.query(r[2:4])[0]
    y=Y[j];v=V[j]
    if len(j)<2:c='bez cíle v pas'
    elif np.ptp(y)>.25:c='cíle cest různé >25cm'
    elif np.ptp(Q['Y'][k])>.25 if len(k) else 0:c='cíl dvora proti cestě'
    elif dh<2.5:c='u hřiště'
    elif np.median(v)<12:c='slabá váha (laser jinde)'
    else:c='cíl rovný'
    C[(int(r[1]),c)]+=1;ex[c].append([int(e) for e in r[[0,2,3,4,6]]])
for k in sorted(C):print(k,C[k]*5,'m')
rng=np.random.default_rng(0)
for c in ex:print(c,[ex[c][i] for i in rng.choice(len(ex[c]),min(9,len(ex[c])),replace=False)])
