import numpy as np
from chst0 import dsm
G=np.load('t5/G0.npy');o=np.zeros((5000,5625),'u1')
for a in range(0,5000,250):
    z=-6800+2*np.arange(a,a+250)+.0;x=-7250+2*np.arange(5625)+.0;h=None
    for dx in(.5,1.5):
        for dz in(.5,1.5):
            X,Z=np.meshgrid(x+dx-.75,z+dz+.35);q=dsm(X,Z);h=q if h is None else np.fmax(h,q)
    o[a:a+250]=np.nan_to_num(h-G[a:a+250])>1.6
np.save('bv_kor.npy',o);print(o.mean())
