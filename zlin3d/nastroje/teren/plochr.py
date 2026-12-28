import numpy as np,json
A=np.load('ploch.npy');inf={q[0]:q for q in json.load(open('ploch_inf.json'))}
P=A[:,1:].reshape(-1,3,3)/100.
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ny=np.abs(n[:,1])/np.maximum(np.linalg.norm(n,axis=1),1e-9)
ok=(ny>.6)&(P[:,:,1].max(1)<6.5);A=A[ok];P=P[ok]
S=.25;X0,Z0,W,H=-490,262,424,232
Y=np.full((H,W),-99.);M=np.zeros((H,W),int)-1
for k,T in zip(A[:,0],P):
    a,b,c=T[:,[0,2]];x0=max(0,int((min(a[0],b[0],c[0])-X0)/S));x1=min(W-1,int((max(a[0],b[0],c[0])-X0)/S)+1);z0=max(0,int((min(a[1],b[1],c[1])-Z0)/S));z1=min(H-1,int((max(a[1],b[1],c[1])-Z0)/S)+1)
    if x1<x0 or z1<z0:continue
    gx,gz=np.meshgrid(X0+np.arange(x0,x1+1)*S+.01,Z0+np.arange(z0,z1+1)*S+.01)
    d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(d)<1e-9:continue
    u=((b[1]-c[1])*(gx-c[0])+(c[0]-b[0])*(gz-c[1]))/d;v=((c[1]-a[1])*(gx-c[0])+(a[0]-c[0])*(gz-c[1]))/d;w=1-u-v
    i=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)
    if not i.any():continue
    y=u*T[0,1]+v*T[1,1]+w*T[2,1];s=(slice(z0,z1+1),slice(x0,x1+1));q=i&(y>Y[s])
    Y[s]=np.where(q,y,Y[s]);M[s]=np.where(q,k,M[s])
np.save('plY.npy',Y);np.save('plM.npy',M)
from PIL import Image
gx=np.abs(np.diff(Y,axis=1))[:-1];gz=np.abs(np.diff(Y,axis=0))[:,:-1];g=np.maximum(gx,gz)
import colorsys
u=np.unique(M);im=np.zeros((H,W,3),np.uint8)
for j,k in enumerate(u):im[M==k]=[int(255*q) for q in colorsys.hsv_to_rgb((j*.37)%1,.5,.75)];print(j,k,inf.get(k),(M==k).sum())
im=im[:-1,:-1];im[(g>.04)&(g<.09)]=[255,255,0];im[(g>=.09)&(g<.6)]=[255,0,0];im[g>=.6]=[0,0,0]
r=(np.clip((Y[:-1,:-1]+1)/3.2,0,1)*255).astype(np.uint8)
Image.fromarray(np.vstack([im,np.dstack([r]*3)])).resize(((W-1)*4,(H-1)*8),0).save('plr.png')
