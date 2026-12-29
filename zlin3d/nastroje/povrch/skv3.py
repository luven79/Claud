import numpy as np,cv2,json,sys
from skl import list_
O=np.load('or05.npy',mmap_mode='r');L=np.load('skL.npy',mmap_mode='r');M=np.load('hrM.npy',mmap_mode='r');R=np.load('skR.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r');P=np.load('parr.npy',mmap_mode='r')
Q=json.load(open('skv.json'));K=cv2.getStructuringElement(2,(11,11));out=[]
for q in Q:
    if q[7]<=1:continue
    y0=max(0,int((q[13]+6800-60)*2));x0=max(0,int((q[12]+7250-60)*2));l=L[y0:y0+240,x0:x0+240];m=(l==q[0])
    if not m.any():continue
    o=O[y0:y0+240,x0:x0+240].astype('f4');v=o.mean(2);lg=np.log(cv2.GaussianBlur(o,(0,0),1)+6);sh=v<62
    mi=cv2.erode(m.astype('u1'),np.ones((3,3),'u1'))>0;mi=mi if mi.sum()>12 else m;a=mi&sh
    d=cv2.dilate(m.astype('u1'),K)>0;g=d&~m&(M[y0:y0+240,x0:x0+240]==1)&sh&(B[y0:y0+240,x0:x0+240]==0);r=d&(R[y0:y0+240,x0:x0+240]==1)&sh
    if a.sum()<10 or g.sum()<30:continue
    f=lambda k:np.array([np.median(lg[...,1][k]),np.median((lg[...,1]-lg[...,0])[k]),np.median((lg[...,1]-lg[...,2])[k])])
    A,G=f(a),f(g);D=A-G;S=lg[...,1][g].std();DR=f(r)-A if r.sum()>20 else None
    p=np.bincount(P[y0//2:y0//2+120,x0//2:x0//2+120][m[::2,::2][:120,:120]] if m[::2,::2].any() else np.array([0]),minlength=9)
    w=2*cv2.distanceTransform(m.astype('u1'),2,3).max()*.5
    out.append((q,D,S,DR,int(p.argmax()),w))
print(len(out))
def ok(e):
    q,D,S,DR,pt,w=e;s=abs(D[0])/.22+abs(D[1])/.06+abs(D[2])/.07
    if pt==4:return False
    lim=1.25 if q[3]<=1 else .8
    if q[3]>8 and DR is not None and (abs(DR[0])/.22+abs(DR[1])/.06+abs(DR[2])/.07)<s*1.6:return False
    return s<lim and w>1.1
T=[e for e in out if ok(e)];print('změnit',len(T),'m2',sum(e[0][1] for e in T)/4,'bez cesty',sum(e[0][3]<=1 for e in T))
T.sort(key=lambda e:-e[0][1]);json.dump([e[0] for e in T],open('skz.json','w'))
list_([e[0] for e in T[:72]],'skC.jpg',9);U=[e[0] for e in T[72:]];list_([U[i] for i in np.linspace(0,len(U)-1,72).astype(int)],'skD.jpg',9)
N=[e[0] for e in out if not ok(e) and e[0][3]<=1];N.sort(key=lambda q:-q[1]);print('nezměněno bez cesty',len(N),sum(q[1] for q in N)/4);list_(N[:72],'skE.jpg',9)
