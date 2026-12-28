import sys,numpy as np,cv2
M=np.load('hrM.npy',mmap_mode='r');R=np.load('hrR5.npy',mmap_mode='r');P=np.load('hrP.npy',mmap_mode='r');N=np.load('hrPn.npy',mmap_mode='r');B=np.load('hrB.npy',mmap_mode='r')
T=np.load('dl4.npy',mmap_mode='r');IX={tuple(q):k for k,q in enumerate(np.load('dl4_i.npy').tolist())}
PAL=np.array([(0,0,0),(128,125,122),(113,97,77),(190,165,130),(86,120,62),(98,135,67),(110,148,74),(124,158,83),(136,168,92),(149,182,100),(66,92,48),(84,86,90)],'u1');r=int(sys.argv[1]);O=[];n=4*r
for a in sys.argv[2:]:
    x,z=map(float,a.split(','));i0,j0=int((x-r+7250)*2),int((z-r+6800)*2);o=np.zeros((2*n,2*n,3),'u1')
    for i in range(int((x-r)//250),int((x+r)//250)+1):
        for j in range(int((z-r)//250),int((z+r)//250)+1):
            k=IX.get((i,j))
            if k is None:continue
            X=int((i*250-x+r)*4);Y=int((j*250-z+r)*4);a0,b0=max(0,X),max(0,Y);a1,b1=min(2*n,X+1000),min(2*n,Y+1000)
            if a1>a0 and b1>b0:o[b0:b1,a0:a1]=T[k,b0-Y:b1-Y,a0-X:a1-X]
    s=np.s_[j0:j0+n,i0:i0+n];Y,X=np.mgrid[j0:j0+n,i0:i0+n];p=np.array(P)[Y//4,X//4];q=np.array(N)[Y//4,X//4];b=np.array(B)[Y//4,X//4];m=np.array(M[s]);w=np.array(R[s])
    c0=PAL[p].copy();c1=np.where((m>0)[...,None],[98,135,67],np.where(((q>=4)&(q<=10))[...,None],[150,120,170],PAL[q])).astype('u1')
    for c in(c0,c1):c[w>0]=(60,62,70);c[b>0]=(200,90,80)
    f=lambda c:cv2.resize(c,(640,640),interpolation=cv2.INTER_AREA);O.append(np.hstack([f(o),f(c0),f(c1)]))
cv2.imwrite('hrv.jpg',np.vstack(O)[...,::-1])
