import numpy as np,json,cv2,sys
from matplotlib.path import Path as Pt
R=np.load('autst.npy');F='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(F));A=np.array(J['a'],float).reshape(-1,4)
ob=lambda q,L=2.15,W=.88:np.array([(q[0]+np.cos(q[2])*u-np.sin(q[2])*v,q[1]+np.sin(q[2])*u+np.cos(q[2])*v) for u,v in((L,W),(L,-W),(-L,-W),(-L,W))],'f4')
Y=[[(-6837,282),(-6841,300),(-6848,340),(-6854,380),(-6859.6,420),(-6867,460),(-6869,470),(-6851,470),(-6849,460),(-6836,380),(-6822,300),(-6819,282)],[(2320,672),(2324,673),(2346,672),(2347,706),(2334,706),(2332,698),(2328,690),(2320,682)]]
D=np.load('dl4.npy',mmap_mode='r');I={tuple(q):n for n,q in enumerate(np.load('dl4_i.npy').tolist())}
B=[np.array([a/10,b/10,np.radians(c)]) for a,b,c,_ in A if any(Pt(y).contains_point((a/10,b/10),radius=4) or Pt(y).contains_point((a/10,b/10)) for y in Y)];N=[];n0=len(B)
for q in R[np.argsort(-R[:,3])]:
    if q[3]<.21 or not any(Pt(y).contains_point(q[:2]) for y in Y):continue
    w=np.array([q[0],q[1],np.radians(q[2])]);o=max([cv2.intersectConvexConvex(ob(w),ob(b))[0]/7.6 for b in B if np.hypot(*(b[:2]-w[:2]))<5] or [0])
    if o<.12:
        B.append(w);i,j=int(w[0]//250),int(w[1]//250);k=I[(i,j)];px,pz=int((w[0]-i*250)*4),int((w[1]-j*250)*4);c=np.array(D[k][pz-3:pz+4,px-3:px+4],float).reshape(-1,3).mean(0);g=np.median(np.array(D[k][max(0,pz-24):pz+24,max(0,px-24):px+24],float).reshape(-1,3),0);r=c/np.maximum(g,[3,8,14]);l=r[1]*.5+r[2]*.5
        t=0 if r[0]>1.8*l else 1 if 0 else None;N.append((w,l,r))
print('bylo',n0,'přidáno',len(N),[ (round(l,1),(r/l).round(1).tolist()) for _,l,r in N[:12]])
np.save('stdv.npy',np.array([np.r_[w,l,r] for w,l,r in N]))
