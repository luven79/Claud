import sys,numpy as np,cv2
a=sys.argv[:];sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0]);VY=vyrez
from hra78 import *
sys.argv=a;o=[]
for q in a[2:]:
    cx,cz,r=map(float,q.split(','));im=VY(cx,cz,r,860);n=int(4*r);mm=np.zeros((n,n),'f4');pp=np.zeros((n,n),'u1')
    for i in range(int((cx-r)//250),int((cx+r)//250)+1):
        for j in range(int((cz-r)//250),int((cz+r)//250)+1):
            C,x,z,p,h,m=rozhod(i,j,24);Q=(x>cx-r)&(x<cx+r)&(z>cz-r)&(z<cz+r)&(x>i*250)&(x<i*250+250)&(z>j*250)&(z<j*250+250);w=((z-cz+r)*2).astype(int)[Q],((x-cx+r)*2).astype(int)[Q];mm[w]=m[Q];pp[w]=parc(x,z)[Q]
    g=cv2.resize((mm>0).astype('u1'),(860,860),interpolation=0);f=im.copy();f[g==0]=(f[g==0]*.5+np.array([200,0,200])*.5).astype('u1');f[cv2.morphologyEx(g,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))>0]=(0,255,255)
    P=np.array([(0,0,0),(60,160,60),(60,60,160),(60,220,160),(90,90,90),(150,120,150),(200,100,0)],'u1')[cv2.resize(pp,(860,860),interpolation=0)];f=np.vstack([f,cv2.addWeighted(im,.6,P,.4,0)]);o.append(f)
cv2.imwrite(a[1],np.hstack(o))
