"""strmp.py [zapis] – auta na hraně terénu (strmaut: sklon jen v modelu) odsune od trávy k vozovce o 0,6–1,6 m, když tam nestojí jiné auto"""
import numpy as np,json,sys,cv2
src=open('strmaut.py').read().split("if 'zapis' in sys.argv")[0];exec(src)
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);P=A[:,:2]/10;M=np.load('hrM.npy',mmap_mode='r');Rr=np.load('hrR5.npy',mmap_mode='r')
H=[v for v in globals().values() if isinstance(v,list) and len(v)==32 and len(v[0])>=3];HR=H[0]
ob=lambda q,L=2.2,W=.95:np.array([(q[0]+np.cos(q[2])*u-np.sin(q[2])*v,q[1]+np.sin(q[2])*u+np.cos(q[2])*v) for u,v in((L,W),(L,-W),(-L,-W),(-L,W))],'f4');n=0
for q in HR:
    d=np.hypot(P[:,0]-q[0],P[:,1]-q[1]);k=int(d.argmin())
    if d[k]>.3:print('nenalezeno',q);continue
    x,z=P[k];i,j=int((x+7250)*2),int((z+6800)*2);g=(np.array(M[j-8:j+9,i-8:i+9])>0)&(np.array(Rr[j-8:j+9,i-8:i+9])==0);yy,xx=np.mgrid[-8:9,-8:9]
    v=-np.array([(xx*g).sum(),(yy*g).sum()],float);l=np.hypot(*v)
    if l<5:continue
    v/=l;c=np.array([np.cos(np.radians(A[k,2])),np.sin(np.radians(A[k,2]))]);b=np.array([-c[1],c[0]]);v=b*np.sign(v@b) if abs(v@b)>.6 else v
    for s in(1.6,1.2,.8,.5):
        w=np.array([*(P[k]+v*s),np.radians(A[k,2])]);nb=[m for m in np.flatnonzero(np.hypot(P[:,0]-w[0],P[:,1]-w[1])<5) if m!=k]
        if all(cv2.intersectConvexConvex(ob(w),ob((*P[m],np.radians(A[m,2]))))[0]<.3 for m in nb):P[k]=w[:2];n+=1;break
print('posunuto',n)
if 'zapis' in sys.argv:
    J=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'));B=A.copy();B[:,:2]=np.round(P*10)
    # červená ve dvoře 1: jen auta s jasně červeným odstínem
    N=np.load('stdv.npy');r=0
    for q in N:
        k=int(np.hypot(P[:,0]-q[0],P[:,1]-q[1]).argmin())
        if B[k,3]==4 and q[4]/q[3]<2.0:B[k,3]=[2,7,1,0][r%4];r+=1
    J['a']=B.astype(int).ravel().tolist();open('/home/user/Claud/zlin3d/zlin_auta.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('červených přebarveno',r)
