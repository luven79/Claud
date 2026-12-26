import numpy as np,json,collections
from scipy.spatial import cKDTree as T
a=np.load('vlnd.npy');a=a[a[:,4]==0]
C={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))}
q=np.load('lad.npz');c=q['c'].astype(bool)&q['u'].astype(bool);x,z,y,r=[q[k][c] for k in('x','z','y','r')];t=T(np.c_[x,z])
res=[]
for w in a:
    p=C.get(int(w[5]))
    if p is None:res.append((9,9,9));continue
    l=np.array(p[4],float).reshape(-1,2);d=np.diff(l,axis=0);L=np.hypot(*d.T)+1e-9;X=w[1:3]/10;s=np.clip(((X-l[:-1])*d).sum(1)/L**2,0,1);e=np.hypot(*(l[:-1]+d*s[:,None]-X).T);k=e.argmin();S=np.r_[0,np.cumsum(L)];s0=S[k]+s[k]*L[k]
    Q=np.c_[np.interp([s0-2,s0,s0+2],S,l[:,0]),np.interp([s0-2,s0,s0+2],S,l[:,1])];D,i=t.query(Q,k=3)
    if D[:,0].max()>.9:res.append((8,8,8));continue
    W=1/(D+.05)**2;yy=(y[i]*W).sum(1)/W.sum(1);rr=((y[i]-r[i])*W).sum(1)/W.sum(1);res.append((yy[1]-(yy[0]+yy[2])/2,rr[1]-(rr[0]+rr[2])/2,e[k]))
R=np.array(res);h=abs(a[:,3])/1000
for k in range(3):
    m=a[:,0]==k;g=m&(R[:,0]<7);print(k,m.sum(),'mezera v zadání',(R[m,0]==8).sum(),'hrbol už v zadání >6 cm',(abs(R[g,0])>.06).sum(),'jen v řešení',((abs(R[g,0])<=.06)&(abs(R[g,1])>.06)).sum(),'ani jedno',((abs(R[g,0])<=.06)&(abs(R[g,1])<=.06)).sum())
np.save('cilb.npy',np.c_[a,R])
for nm,m in(('v zadání',(abs(R[:,0])>.06)&(R[:,0]<7)),('ani',(abs(R[:,0])<=.06)&(abs(R[:,1])<=.06))):
    j=np.flatnonzero(m);print(nm,[(int(a[i,0]),int(a[i,5]),int(a[i,1]/10),int(a[i,2]/10),int(a[i,3]),round(R[i,0],2),round(R[i,1],2),int(a[i,6])) for i in j[::max(1,len(j)//14)]])
