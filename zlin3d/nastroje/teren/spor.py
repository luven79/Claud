import numpy as np,json,collections
from scipy.spatial import cKDTree
q={k:v for k,v in np.load('lad.npz').items()};p={k:v for k,v in np.load('pas.npz').items()};L=json.load(open('pasL.json'))
T=cKDTree(np.c_[p['X'],p['Z'],p['Y']]);m=q['u']&(abs(q['r'])>.1)&(q['pv']<.3);i=np.flatnonzero(m)
r=q['r'];u=np.flatnonzero(q['u']&(q['v2']>5));TU=cKDTree(np.c_[q['x'][u],q['z'][u]])
S=np.random.default_rng(0).choice(i,6000,replace=False);C=collections.Counter();D=[];H=[];E=[]
kl={0:'chodník',1:'příjezd',2:'ulice',3:'kolej',4:'hlavní'}
def ident(j):d,k=T.query([q['x'][j],q['z'][j],q['y'][j]]);return int(p['I'][k]),float(p['N'][k])
for j in S:
    a=u[TU.query_ball_point((q['x'][j],q['z'][j]),max(1.5,q['s'][j]*1.2))];a=a[(r[a]*np.sign(r[j])<-.03)]
    if not len(a):C['nic']+=1;continue
    e=a[np.argmax(abs(q['y'][a]-q['y'][j]))];A,na=ident(j);B,nb=ident(e)
    if A==B:C['stejná '+kl[L[A][0]]]+=1;continue
    # jsou osy spojené (křižovatka) nebo jen vedle sebe
    PA,PB=[np.array(L[k][2]).reshape(-1,2) for k in(A,B)];ds=min(cKDTree(PB).query(PA)[0].min(),9e9)
    P=PA if len(PA)<9e9 else PA
    en=np.array([PA[0],PA[-1],PB[0],PB[-1]]);du=np.hypot(*(en-[q['x'][j],q['z'][j]]).T).min()
    t='spojené, konec do 8 m' if ds<.6 and du<8 else 'spojené dál' if ds<.6 else 'vedle sebe'
    C[t+': '+'+'.join(sorted((kl[L[A][0]],kl[L[B][0]])))]+=1;D.append(np.hypot(q['x'][e]-q['x'][j],q['z'][e]-q['z'][j]));H.append(abs(q['y'][e]-q['y'][j]));E.append((round(float(q['x'][j])),round(float(q['z'][j])),t,A,B,round(float(H[-1]),2),round(float(D[-1]),1)))
for k,v in C.most_common(24):print(v,k)
D,H=np.array(D),np.array(H);print('vzdálenost bodů p10/50/90',np.percentile(D,(10,50,90)).round(2),'rozdíl výšek',np.percentile(H,(10,50,90)).round(2),'překryv v půdorysu (<0,8 m): %.2f'%(D<.8).mean())
json.dump(E,open('spor.json','w'));import random;random.seed(4);[print(e) for e in random.sample(E,14)]
