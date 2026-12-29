import sys,numpy as np,cv2
a=sys.argv[:];sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0])
sys.argv=['x'];import importlib.util
H={};exec(open('hra78.py').read().split("if __name__")[0],H)
M=np.load('hrM.npy',mmap_mode='r');o=[]
for q in a[2:]:
    x,z,r=map(float,q.split(','));im=vyrez(x,z,r,480);n=int(4*r);G=np.zeros((n,n),'f4')
    for i in range(int((x-r)//250),int((x+r)//250)+1):
        for j in range(int((z-r)//250),int((z+r)//250)+1):
            C,X,Z_,p,h,m=H['rozhod'](i,j);u=((X-x+r)*2).astype(int);w=((Z_-z+r)*2).astype(int);k=(u>=0)&(u<n)&(w>=0)&(w<n)&(X>i*250)&(X<i*250+250)&(Z_>j*250)&(Z_<j*250+250);G[w[k],u[k]]=m[k]
    f=lambda g:cv2.resize((g>0).astype('u1'),(480,480),interpolation=0);r0,c0=int((z-r+6800)*2),int((x-r+7250)*2)
    pc=PAR=np.load('parr.npy',mmap_mode='r')[int(z-r+6800):int(z+r+6800),int(x-r+7250):int(x+r+7250)]
    A,B=f(G),f(np.array(M[r0:r0+n,c0:c0+n]));g=im.copy();g[A>0]=g[A>0]//2+np.array([0,100,0],'u1');e=im.copy();e[B>0]=e[B>0]//2+np.array([0,100,0],'u1')
    pal=np.array([[0,0,0],[0,160,0],[90,90,200],[0,200,200],[120,120,120],[200,120,60],[255,0,0],[255,255,0]],'u1');d=cv2.resize(pal[np.minimum(pc,7)],(480,480),interpolation=0)//2+im//2
    o.append(np.vstack([im,g,e,d]))
cv2.imwrite(a[1],np.hstack(o))
