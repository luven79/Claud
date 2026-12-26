import json,sys,numpy as np,cv2,glob,math
x0,z0,x1,z1,k=map(float,sys.argv[2:7]);W,H=int((x1-x0)*k),int((z1-z0)*k)
X,Z=np.meshgrid(x0+(np.arange(W)+.5)/k,z0+(np.arange(H)+.5)/k);o=np.zeros((H,W,3),'u1');A=np.floor(X/250).astype(int);B=np.floor(Z/250).astype(int);I=[]
for a,b in {(u,v) for u,v in zip(A.ravel(),B.ravel())}:
    im=cv2.imread(f'hi/{a}_{b}.jpg')
    if im is None:continue
    im=cv2.resize(im,(2000,2000));m=(A==a)&(B==b);o[m]=im[np.clip(((Z-b*250)*8).astype(int),0,1999)[m],np.clip(((X-a*250)*8).astype(int),0,1999)[m]]
    try:I+=json.load(open(f'znac/{a}_{b}.json'))
    except Exception:pass
r=o.copy();f=o.copy();P=lambda q:np.round((np.array(q,float).reshape(-1,2)-[x0,z0])*k*16).astype('i4')
for e in I:
    if e['t']=='s':cv2.polylines(r,[P(e['p'][:4])],False,(255,160,60),2,shift=4)
    else:
        u,v=math.cos(e['a'])*e['l']/2,math.sin(e['a'])*e['l']/2;c=e['c'];cv2.polylines(r,[P([c[0]-u,c[1]-v,c[0]+u,c[1]+v])],False,(60,60,255) if e['t']=='r' else (60,255,60),2,shift=4)
D=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'))
for l in D['l']:
    p=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20
    if x0<p[0,0]<x1 and z0<p[0,1]<z1 or x0<p[-1,0]<x1 and z0<p[-1,1]<z1:cv2.polylines(f,[P(p)],False,(255,160,60),2,shift=4)
q=np.array(D['r'],float).reshape(-1,5)
for X_,Z_,L,w,a in q[(q[:,0]/20>x0)&(q[:,0]/20<x1)&(q[:,1]/20>z0)&(q[:,1]/20<z1)]:u,v=math.cos(a/1000)*L/40,math.sin(a/1000)*L/40;cv2.polylines(f,[P([X_/20-u,Z_/20-v,X_/20+u,Z_/20+v])],False,(60,60,255),2,shift=4)
cv2.imwrite(sys.argv[1],np.vstack([o,r,f]))
