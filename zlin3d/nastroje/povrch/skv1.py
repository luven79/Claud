import numpy as np,cv2
D=np.load('dl4.npy',mmap_mode='r');I=np.load('dl4_i.npy').tolist();O=np.lib.format.open_memmap('or05.npy','w+','u1',(20000,22500,3))
for n,(i,j) in enumerate(I):
    z=int((j*250+6800)*2);x=int((i*250+7250)*2);a=cv2.resize(np.array(D[n]),(500,500),interpolation=cv2.INTER_AREA)
    z0,x0=max(0,z),max(0,x);z1,x1=min(20000,z+500),min(22500,x+500)
    if z1>z0 and x1>x0:O[z0:z1,x0:x1]=a[z0-z:z1-z,x0-x:x1-x]
O.flush();print(O[8000:12000:500,10000:14000:500].mean(-1))
