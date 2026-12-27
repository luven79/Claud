import numpy as np,json
from scipy.spatial import cKDTree as K
R=np.load('autnn.npy');A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);t=K(A[:,:2]/10)
M=np.load('dlm.npy',mmap_mode='r');I=np.load('dl4_i.npy');IX={tuple(q):k for k,q in enumerate(I.tolist())}
def bud(q):
    o=np.zeros(len(q))
    for dx in(-1.5,0,1.5):
        for dz in(-1.5,0,1.5):
            x,z=q[:,0]+dx,q[:,1]+dz;k=np.array([IX.get((int(a//250),int(b//250)),-1) for a,b in zip(x,z)]);v=M[k,(z%250).astype(int),(x%250).astype(int)];o+=(v==6)&(k>=0)
    return o/9
e,_=t.query(R[:,:2]);N=R[(e>1.8)&(R[:,3]>.28)];b=bud(N);p=N[:,3]
pos=N[(p>.5)&(b<.35)];neg=N[(b>.85)];ig=N[~((p>.5)&(b<.35))&~(b>.85)]
# staré polohy, které síť vůbec nevidí: nejisté
d,j=K(R[:,:2]).query(A[:,:2]/10);old=A[(d>1.4)|(R[j,3]<.25)];print('nová auta',len(pos),'střechy',len(neg),'neurčeno',len(ig),'stará bez potvrzení',len(old))
np.save('k2pos.npy',pos);np.save('k2neg.npy',neg);np.save('k2ign.npy',np.vstack([ig[:,:2],old[:,:2]/10]));np.save('k2old.npy',old)
import arch;rng=np.random.default_rng(2);q=np.vstack([neg[rng.permutation(len(neg))[:72]],np.c_[old[rng.permutation(len(old))[:72],:2]/10,np.zeros((72,2))]]);arch.arch(q,'vz2.png')
