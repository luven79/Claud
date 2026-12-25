import numpy as np
from scipy import ndimage as nd
Z=np.load('chov2.npz');Q,sk,W,inf=[Z[k] for k in('Q','sk','W','inf')];key=(Q[:,0]*4+(Q[:,2]>0)).astype(int);q0=np.load('chov.npz')['Q'];K={tuple(v[:3]):i for i,v in enumerate(q0)}
b=np.flatnonzero(np.r_[True,(np.diff(key)!=0)|(np.diff(Q[:,1])>4.1),True]);R=[]
for s,e in zip(b,b[1:]):
    if e-s<15:continue
    m=nd.uniform_filter1d((sk[s:e]>1.4).astype(float),15,mode='nearest')>.6;l,n=nd.label(m)
    for r in range(1,n+1):
        q=np.flatnonzero(l==r)
        if len(q)*2<36:continue
        ii=s+q;g=ii[sk[ii]>1.4]
        if np.std(inf[g])>.75:continue
        R.append((ii[0],ii[-1],len(q)*2,np.median(sk[ii]),np.median(inf[g]),np.median(W[g])))
R.sort(key=lambda r:-r[2]);print(len(R),sum(r[2] for r in R));np.save('chovk.npy',np.array(R))
I=[K[tuple(Q[int((r[0]+r[1])//2)][:3])] for r in R]
for n in range(0,len(I),70):open(f'chovi{n//70}.txt','w').write(' '.join(map(str,I[n:n+70])))
print([ (n,int(r[2])) for n,r in enumerate(R)][::20])
