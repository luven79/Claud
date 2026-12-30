# auta napůl na obrubníku nebo na chodníku: posun do 0,75 m na rovnou plochu, která není chodník (28–33 cm nad terénem) ani tráva (maska z ortofota)
import json,math,numpy as np,sys
from scipy.spatial import cKDTree
F='/home/user/Claud/zlin3d/zlin_auta.json';A=json.load(open(F));a=A['a']
D=np.load('cerp/nak_pred.npz');X,P=D['X'],D['P'];M=np.load('hrM.npy',mmap_mode='r');print('maska',M.shape,M.dtype)
def tr_(x,z):
    j=int((z+6800)*2);i=int((x+7250)*2);return 0<=j<M.shape[0] and 0<=i<M.shape[1] and M[j,i]>0
pos=np.c_[a[0::4],a[1::4]]/10.;tr=cKDTree(pos.copy());tp=tr;m=ch=zb=zc=0
chod=lambda q:np.median(q)>=28 and np.median(q)<=33.4
for (x,z,y),p in zip(X,P):
    w=p[[2,6]];st=w.max()-w.min()>6;na=not st and chod(w)
    if not(st or na):continue
    d,j=tr.query((x,z))
    if d>.12:zb+=1;continue
    c,s=math.cos(y),math.sin(y);best=None
    for k in (1,-1,2,-2):
        q=p[[2+k,6+k]];g=k*.375;nx,nz=x+c*g,z-s*g
        if q.max()-q.min()>=4 or chod(q):continue
        if np.median(q)<6 and any(tr_(nx+s*e+c*f,nz+c*e-s*f) for e in(1.3,0,-1.3) for f in(-.75,.75)):continue
        ok=True
        for o in tp.query_ball_point((nx,nz),4.9):
            if o==j:continue
            dx,dz=pos[o]-(nx,nz);al,la=abs(dx*s+dz*c),abs(dx*c-dz*s)
            if la<2.05 and al<4.7:ok=False;break
        if not ok:continue
        sc=abs(k)+(0 if np.median(q)>20 else .5)
        if best is None or sc<best[0]:best=(sc,nx,nz)
    if best is None:
        zb+=st;zc+=na;continue
    m+=st;ch+=na;pos[j]=best[1:];a[4*j]=int(round(best[1]*10));a[4*j+1]=int(round(best[2]*10))
print('ze schodu posunuto',m,'z chodníku',ch,'zbývá schod',zb,'zbývá na chodníku',zc)
if 'zapis' in sys.argv:json.dump(A,open(F,'w'),separators=(',',':'))
