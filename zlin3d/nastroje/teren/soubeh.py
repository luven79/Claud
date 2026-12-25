import json,numpy as np
from scipy.spatial import cKDTree
R=json.loads(json.loads(open('rds2.txt').read()[5:]))[0];S=[]
for k,(c,w,l) in enumerate(R):
    p=np.array(l,float).reshape(-1,2)
    for q,r in zip(p,p[1:]):
        L=np.hypot(*(r-q))
        if L<.3:continue
        n=max(1,int(L));u=(r-q)/L;S.append(np.c_[q+(r-q)*((np.arange(n)+.5)/n)[:,None],np.tile([u[0],u[1],(w or 5)/2,c,k,L/n],(n,1))])
S=np.vstack(S);t=cKDTree(S[:,:2]);f=np.flatnonzero(S[:,5]==0);par=np.zeros(len(S));
nb=t.query_ball_point(S[f,:2],7);typ=np.zeros(len(S),int)
for i,b in zip(f,nb):
    b=np.array(b);b=b[S[b,6]!=S[i,6]]
    if not len(b):continue
    d=np.hypot(*(S[b,:2]-S[i,:2]).T);an=abs(S[b,2]*S[i,2]+S[b,3]*S[i,3]);m=(an>.94)&(d<S[b,4]+S[i,4]*.4)&(d>.05)
    if m.any():typ[i]=1+int(S[b[m][d[m].argmin()],5]!=0)
out=[];
for k in np.unique(S[typ>0,6]).astype(int):
    q=np.flatnonzero(S[:,6]==k);L=S[q,7][typ[q]>0].sum();T=S[q,7].sum();out.append((L,T,k,R[k][1],*S[q[typ[q]>0][0],:2].round().tolist(),typ[q[typ[q]>0][0]]))
o=np.array(out);print('chodník v jiném chodníku m',S[typ==1,7].sum().round(),'v cestě m',S[typ==2,7].sum().round());o=o[np.argsort(-o[:,0])]
print('celé cesty zdvojené >70 % a >6 m:',((o[:,0]/o[:,1]>.7)&(o[:,0]>6)).sum());print(o[(o[:,0]/o[:,1]>.7)&(o[:,0]>6)][:25].round(1).tolist());np.save('soub_o.npy',o)
