import numpy as np,cv2,json
from scipy import ndimage as nd
M=np.load('hrM.npy',mmap_mode='r');R=np.load('skR.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r');O=np.load('or05.npy',mmap_mode='r');P=np.load('parr.npy',mmap_mode='r');print(P.shape)
N=((np.array(M)==0)).astype('u1');lab=None
n,lab,st,_=cv2.connectedComponentsWithStats((N&(1-B)&(1-R)).astype('u1'),connectivity=4);print('kusů',n)
ar=st[:,4];ok=np.flatnonzero((ar>=24)&(ar<12000));ok=ok[ok>0];print(len(ok))
RD=cv2.dilate(np.array(R),np.ones((3,3),'u1'));Q=[]
for k in ok:
    x,y,w,h,a=st[k];sl=np.s_[y:y+h,x:x+w];m=lab[sl]==k;c=O[sl][m].astype(float)
    v=c.mean(1);sh=(v<62).mean()
    if sh<.6:continue
    t=(cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))>0);rd=(R[sl][t]>0).sum();
    d=m&(O[sl].mean(-1)<62);c=O[sl][d].astype(float)+6;l=np.log(c);lz=1.74*(l[:,1]-l[:,0])+20.8*(l[:,1]-l[:,2])-8.63*l.mean(1)+35
    ys,xs=np.nonzero(m);i=len(ys)//2
    Q.append((int(k),int(a),float(sh),int(rd),float(np.median(lz)),float((l[:,1]-l[:,2]).mean()),float((l[:,1]-l[:,0]).mean()),float(v[v<62].mean()),x/2-7250+w/4,y/2-6800+h/4,w/2,h/2,xs[i]/2+x/2-7250,ys[i]/2+y/2-6800))
print(len(Q),sum(q[1] for q in Q)/4);json.dump(Q,open('skv.json','w'));np.save('skL.npy',lab.astype('i4'))
for t in(0,1,8,30):print(t,sum(q[3]<=t for q in Q))
