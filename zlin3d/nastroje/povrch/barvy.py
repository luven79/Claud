"""barvy.py K N – skutečná barva povrchů z ortofota po 2 m, zvlášť ulice (0), chodníky (1), ostatní zpevněné (2), zeleň a hlína (3).
Vynechává stíny, auta, koruny stromů a střechy; v buňce medián → bv/i_j.npz (idx, c, n, cl)"""
import sys,json,numpy as np,cv2
from scipy.spatial import cKDTree
cv2.setNumThreads(1);k,n=int(sys.argv[1]),int(sys.argv[2])
D=np.load('dl4.npy',mmap_mode='r');I=np.load('dl4_i.npy').tolist();M=np.load('hrM.npy',mmap_mode='r');KO=np.load('bv_kor.npy',mmap_mode='r')   # koruny 2 m
R=json.loads(json.loads(open('cst.txt').read()[5:]));J=json.loads(open('ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);A[:,:2]/=10
def bb(p):return p[:,0].min(),p[:,1].min(),p[:,0].max(),p[:,1].max()
RL=[]
for r in R:
    p=np.array(r[4],float).reshape(-1,2);cl=0 if r[1] in('motorway','primary','secondary','tertiary','residential','unclassified','service','living_street','track') else 1 if r[1] in('footway','cycleway','pedestrian','path') else -1
    if cl>=0:RL.append((cl,max(.6,r[2]-.8),p,bb(p)))
RB=np.array([q[3] for q in RL])
BL=[np.array(q[0][0],float).reshape(-1,2) for q in J if q];BB=np.array([bb(p) for p in BL])
def F(im,p,x0,z0,v):cv2.fillPoly(im,[np.round((p-[x0,z0])*4*16).astype(np.int32)],v,shift=4)
for t,(i,j) in enumerate(I):
    if t%n!=k:continue
    x0,z0=i*250,j*250;a,b=(z0+6800)*2,(x0+7250)*2
    if a<0 or b<0 or a+500>M.shape[0] or b+500>M.shape[1]:continue
    C=np.array(D[t]);g=np.repeat(np.repeat(np.array(M[a:a+500,b:b+500]),2,0),2,1);K=np.full((1000,1000),2,'u1')
    ker=np.ones((3,3),'u1');K[cv2.erode(g,ker)>0]=3;K[(cv2.dilate(g,ker)>0)&(cv2.erode(g,ker)==0)]=9
    hit=np.flatnonzero((RB[:,2]>x0-6)&(RB[:,0]<x0+256)&(RB[:,3]>z0-6)&(RB[:,1]<z0+256))
    for cl in(1,0):
        for q in hit:
            c,w,p,_=RL[q]
            if c!=cl:continue
            l=[np.round((p-[x0,z0])*4*16).astype(np.int32)];
            cv2.polylines(K,l,False,9,max(1,int(round((w+1.2)*4))),shift=4)
        for q in hit:
            c,w,p,_=RL[q]
            if c==cl:cv2.polylines(K,[np.round((p-[x0,z0])*4*16).astype(np.int32)],False,cl,max(1,int(round(w*4))),shift=4)
    for q in np.flatnonzero((BB[:,2]>x0-6)&(BB[:,0]<x0+256)&(BB[:,3]>z0-6)&(BB[:,1]<z0+256)):
        for dx,dz in((0,0),(1.1,.6),(2.2,1.2)):F(K,BL[q]+[dx,dz],x0,z0,9)
    for x,z,r,_ in A[(A[:,0]>x0-4)&(A[:,0]<x0+254)&(A[:,1]>z0-4)&(A[:,1]<z0+254)]:
        an=np.radians(r);u=np.array([np.cos(an),np.sin(an)]);v=np.array([-u[1],u[0]]);F(K,np.array([[x,z]]+[[0,0]]*0)+np.array([u*2.7+v*1.4,u*2.7-v*1.4,-u*2.7-v*1.4,-u*2.7+v*1.4]),x0,z0,9)
    ko=np.array(KO[a//4:a//4+125,b//4:b//4+125]);K[np.repeat(np.repeat(ko,8,0),8,1)[:1000,:1000]>0]=9
    f=C.astype('i2');V=f.sum(2)/3;br=f[...,2]-f[...,0];sh=((br>-3)&(V<118))|(V<58)|((K==3)&(V<72)&(br>-12));sh=cv2.dilate(sh.astype('u1'),ker)>0;K[sh]=9
    K=K.reshape(125,8,125,8).transpose(0,2,1,3).reshape(-1,64);C=C.reshape(125,8,125,8,3).transpose(0,2,1,3,4).reshape(-1,64,3);o=[[],[],[],[]]
    for cl in range(4):
        m=K==cl;c=m.sum(1);q=np.flatnonzero(c>=8)
        if not len(q):continue
        w=np.where(m[q][...,None],C[q].astype('f4'),np.nan);w.sort(1);e=(c[q]//2)[:,None,None];med=np.take_along_axis(w,np.broadcast_to(e,(len(q),1,3)),1)[:,0]
        o[0].append(q);o[1].append(med.astype('u1'));o[2].append(c[q]);o[3].append(np.full(len(q),cl))
    if o[0]:np.savez(f'bv/{i}_{j}.npz',i=np.concatenate(o[0]).astype('u2'),c=np.concatenate(o[1]),n=np.concatenate(o[2]).astype('u1'),k=np.concatenate(o[3]).astype('u1'))
print('KON',k)
