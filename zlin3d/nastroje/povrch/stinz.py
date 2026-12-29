import numpy as np,json,cv2
D=np.load('dl4.npy',mmap_mode='r');I=np.load('dl4_i.npy').tolist();T=np.load('sv/u77/trida3.npy',mmap_mode='r');M=np.load('hrM.npy',mmap_mode='r');KO=np.load('bv_kor.npy',mmap_mode='r')
R=json.loads(json.loads(open('cst.txt').read()[5:]));A=[[],[]]
rng=np.random.default_rng(1)
for t in rng.permutation(len(I))[:160]:
    i,j=I[t];x0,z0=i*250,j*250
    if not(-6800<x0<3500 and -6000<z0<2700):continue
    C=np.array(D[t][::2,::2]).astype('f4');K=np.zeros((500,500),'u1')
    for r in R:
        if r[1] in('residential','tertiary','secondary','primary'):
            p=np.array(r[4]).reshape(-1,2)
            if p[:,0].max()<x0 or p[:,0].min()>x0+250 or p[:,1].max()<z0 or p[:,1].min()>z0+250:continue
            cv2.polylines(K,[np.round((p-[x0,z0])*2).astype(np.int32)],False,1,max(1,int((r[2]-2)*2)))
    a,b=(z0+6800)*2,(x0+7250)*2;g=np.array(M[a:a+500,b:b+500]);ko=np.repeat(np.repeat(np.array(KO[a//4:a//4+125,b//4:b//4+125]),4,0),4,1)
    if g.shape!=(500,500) or ko.shape!=(500,500):continue
    b2=cv2.GaussianBlur(C,(0,0),.8);v=b2.mean(2);ge=cv2.erode(g,np.ones((9,9)));s=(v>16)&(v<62)&(b2[...,2]>b2[...,0]-2)
    for k,m in enumerate((s&(K>0)&(ko==0),s&(K==0)&(ge>0)&(ko==0))):A[k].append(b2[m][::7])
w=np.array([2.6,1.55,1.05])
for k in(0,1):
    q=np.vstack(A[k]);print(('silnice','tráva')[k],len(q),np.percentile(q,[10,50,90],0).round().tolist());f=q*w;e=(2*f[:,1]-f[:,0]-f[:,2])/f.sum(1);rb=(q[:,2]-q[:,0])/q.sum(1);eg=(2*q[:,1]-q[:,0]-q[:,2])/q.sum(1);print(' eg_wb',np.percentile(e,[5,10,25,50,75,90,95]).round(3),'\n eg',np.percentile(eg,[5,10,25,50,75,90,95]).round(3),'\n b-r',np.percentile(rb,[5,25,50,75,95]).round(3));A[k]=q
# lineární rozlišení
X=np.vstack(A);y=np.r_[np.zeros(len(A[0])),np.ones(len(A[1]))];L=np.log(X+6);F=np.c_[L[:,1]-L[:,0],L[:,1]-L[:,2],L.mean(1),np.ones(len(L))];W=np.where(y>0,1/len(A[1]),1/len(A[0]))*len(y)/2;th=np.zeros(4)
for _ in range(25):
    p=1/(1+np.exp(-F@th));g=F.T@(W*(y-p));H=(F*(W*p*(1-p))[:,None]).T@F+1e-3*np.eye(4);th+=np.linalg.solve(H,g)
p=F@th;print('váhy',th.round(2).tolist(),'přesnost',((p[y>0]>0).mean()+(p[y==0]<0).mean())/2,(p[y>0]>0).mean(),(p[y==0]<0).mean())
