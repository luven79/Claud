"""Čáry vodorovného značení, které leží mimo vozovku (posunuté náklonem mostu na ortofotu, omyly) – výpis nebo ořez"""
import json,sys,numpy as np
from scipy.spatial import cKDTree
F='/home/user/Claud/zlin3d/zlin_znaceni.json';d=json.load(open(F))
C=json.loads(json.loads(open('cst2.txt').read()[5:]));P=[];W=[];M=[]
for c in C:
    if c[1] in('footway','path','steps','rail','tram','track') :continue
    l=np.array(c[4],float).reshape(-1,2)
    for a,b in zip(l,l[1:]):
        n=max(2,int(np.hypot(*(b-a)))+1);P.append(a+(b-a)*np.linspace(0,1,n)[:,None]);W+=[(c[2] or 5)/2]*n;M+=[1 if len(c)>6 and c[6] else 0]*n
P=np.vstack(P);W=np.array(W);M=np.array(M);T=cKDTree(P)
from PIL import Image
S1=np.array(Image.open('/home/user/Claud/zlin3d/zlin_povrch.png'));S2=np.array(Image.open('/home/user/Claud/zlin3d/zlin_zapad_povrch.png'))
def pov(x,z):
    j=np.clip(((z+6800)/2).astype(int),0,4999);e=x>=-3500;r=np.zeros(len(x),int);r[e]=S1[j[e],np.clip(((x[e]+3500)/2).astype(int),0,3749)];r[~e]=S2[j[~e],np.clip(((x[~e]+7250)/2).astype(int),0,1874)];return r
O=[]
for n,l in enumerate(d['l']):
    q=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20;p=[]
    for a,b in zip(q,q[1:]):p.append(a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))/1.)+1))[:,None])
    if not p:continue
    p=np.vstack(p);D,k=T.query(p,k=24,distance_upper_bound=16);v=np.where(np.isfinite(D),D-np.where(np.isfinite(D),W[np.minimum(k,len(W)-1)],0),9).min(1);bm=np.where(np.isfinite(D),M[np.minimum(k,len(M)-1)]*(D<W[np.minimum(k,len(W)-1)]+5),0).any(1);s=pov(p[:,0],p[:,1]);bad=(v>.8)&((s>=3)|bm)
    if bad.sum()>4:O.append((n,int(bad.sum()),len(p),round(float(p[bad].mean(0)[0])),round(float(p[bad].mean(0)[1])),bool(bm[bad].mean()>.5),round(float(np.median(v[bad])),1)))
O.sort(key=lambda r:-r[1]);print(len(O),'čar, délka',sum(o[1] for o in O));[print(o) for o in O[:60]]
json.dump(O,open('carm.json','w'))
if len(sys.argv)>1:
    d=json.load(open('zaloha64/zlin_znaceni.json'))
    def mimo(x,z):
        x,z=np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float));D,k=T.query(np.c_[x,z],k=24,distance_upper_bound=16);f=np.isfinite(D);k=np.minimum(k,len(W)-1);v=np.where(f,D-W[k],9).min(1);bm=np.where(f,M[k]*(D<W[k]+5),0).any(1);return (v>.8)&((pov(x,z)>=3)|bm)
    N=[];ub=0;zk=0
    for l in d['l']:
        q=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20;p=[q[:1]]
        for a,b in zip(q,q[1:]):p.append(a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))/.5)+1))[1:,None])
        p=np.vstack(p);m=mimo(p[:,0],p[:,1])
        if m.sum()<3:N.append(l);continue
        zk+=1;ub+=m.sum()*.5;e=np.flatnonzero(np.diff(np.r_[True,m,True].astype(int)));isv=set(map(tuple,np.round(q,3)))
        for a,b in zip(e[::2],e[1::2]):
            c=p[a:b]
            if len(c)<5:continue
            c=np.array([c[0]]+[u for u in c[1:-1] if tuple(np.round(u,3)) in isv]+[c[-1]]);c=np.round(c*20).astype(int);N.append([l[0]]+c[0].tolist()+np.diff(c,axis=0).ravel().tolist())
    r=np.array(d['r']).reshape(-1,5);mr=mimo(r[:,0]/20,r[:,1]/20);pp=[np.cumsum(np.array(l,float).reshape(-1,2),0)/20 for l in d['p']];mp=np.array([mimo(*q.mean(0))[0] for q in pp]);zz=np.array(d['z']).reshape(-1,5);mz=mimo(zz[:,0]/20,zz[:,1]/20)
    print('zkráceno čar',zk,'ubylo m',ub,'| krátké čáry mimo',mr.sum(),'z',len(r),[(int(a/20),int(b/20)) for a,b in r[mr][:12,:2]],'| šipky mimo',mp.sum(),[tuple(np.round(q.mean(0)).astype(int).tolist()) for q,b in zip(pp,mp) if b][:12],'| přechody mimo',mz.sum(),[(int(a/20),int(b/20)) for a,b in zz[mz][:12,:2]])
    d['l']=N;d['r']=r[~mr].ravel().tolist();d['p']=[l for l,b in zip(d['p'],mp) if not b];json.dump(d,open(F,'w'),separators=(',',':'))
