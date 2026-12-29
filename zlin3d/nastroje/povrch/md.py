import sys,numpy as np,cv2
a=sys.argv[:];sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0])
A=np.load('hrM_r77.npy',mmap_mode='r');B=np.load('hrM.npy',mmap_mode='r');o=[]
for q in a[2:]:
    x,z,r=map(float,q.split(','));im=vyrez(x,z,r,480);r0,c0=int((z-r+6800)*2),int((x-r+7250)*2);n=int(4*r);f=lambda M:cv2.resize((np.array(M[r0:r0+n,c0:c0+n])>0).astype('u1'),(480,480),interpolation=0)
    p,s=f(A),f(B);g=im.copy();g[(p>0)&(s==0)]=g[(p>0)&(s==0)]//2+np.array([120,0,120],'u1');g[(p==0)&(s>0)]=g[(p==0)&(s>0)]//2+np.array([0,120,0],'u1');e=cv2.morphologyEx(s,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'));g[e>0]=(0,255,255);o.append(np.vstack([im,g]))
cv2.imwrite(a[1],np.vstack([np.hstack(o[k:k+4]) for k in range(0,len(o),4)]))
