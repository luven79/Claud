import sys,numpy as np
from hra78 import *
k,n=int(sys.argv[1]),int(sys.argv[2])
cv2.setNumThreads(1)
for q,(i,j) in enumerate(sorted(IX)):
    if q%n!=k:continue
    C,x,z,p,h,m=rozhod(i,j,24);g=m[24:-24,24:-24]>0;c=C[24:-24,24:-24]
    np.savez_compressed(f'hr78/{i}_{j}.npz',g=np.packbits(g),c=cv2.resize(c,(125,125),interpolation=cv2.INTER_AREA).astype('u1'))
print('KON',k)
