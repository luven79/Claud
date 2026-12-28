"""posorto.py – skutečný posun ortofota proti půdorysům RÚIAN: posun obrysu střechy v závislosti na výšce, průsečík pro h=0"""
import json,numpy as np,math
from multiprocessing import Pool
S='/tmp/claude-0/s/296628641854/scratchpad/';J=json.loads(open(S+'ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
import osy73m as M
from scipy.ndimage import gaussian_filter
def jed(q):
    r=np.array(q[0][0]).reshape(-1,2);d=np.hypot(*np.diff(np.r_[r,r[:1]],axis=0).T);
    if len(r)>14 or d.sum()<16 or d.sum()>90:return None
    a=np.roll(r,-1,0)-r;ar=(r[:,0]*np.roll(r[:,1],-1)-r[:,1]*np.roll(r[:,0],-1)).sum()/2
    Q=[];N=[]
    for p,v,l in zip(r,a,d):
        if l<2:continue
        t=np.arange(.6,l-.5,.4)[:,None]/l;Q.append(p+v*t);N.append(np.repeat([[v[1]/l,-v[0]/l]],len(t),0)*(1 if ar>0 else -1))
    if not Q:return None
    Q=np.vstack(Q);N=np.vstack(N);c=r.mean(0);R=int(np.abs(r-c).max()+7)*4;g=(np.arange(-R,R)+.5)/4;X,Y=np.meshgrid(c[0]+g,c[1]+g);C=M.smp(X,Y)
    if np.isnan(C).any():return None
    gx=gy=0;best=None;D=[gaussian_filter(C[...,k],1) for k in range(3)];G=[np.gradient(k) for k in D]
    h=np.nanpercentile(np.asarray(M.dsm(*(c+(Q-c)*.7).T)),50)-M.G[int(np.clip((c[1]+6800)/2,0,4999)),int(np.clip((c[0]+7250)/2,0,M.G.shape[1]-1))]
    o=np.arange(-3,3.01,.25);W=np.zeros((len(o),len(o)))
    for i,dy in enumerate(o):
        for j,dx in enumerate(o):
            u=((Q[:,0]+dx-c[0])*4+R-.5).round().astype(int);v=((Q[:,1]+dy-c[1])*4+R-.5).round().astype(int)
            e=np.sqrt(sum((k[1][v,u]*N[:,0]+k[0][v,u]*N[:,1])**2 for k in G));W[i,j]=np.minimum(e,14).mean()
    i,j=np.unravel_index(W.argmax(),W.shape)
    if i in(0,24) or j in(0,24):return None
    return o[j],o[i],h,W.max()/np.median(W),c[0],c[1],W.max()
if __name__=='__main__':
    rng=np.random.default_rng(1);K=[q for q in J if q];K=[K[i] for i in rng.permutation(len(K))[:9000]]
    with Pool(4,M.init) as p:A=np.array([a for a in p.map(jed,K,chunksize=50) if a])
    A=A[(A[:,2]>1.8)&(A[:,2]<16)&(A[:,3]>1.5)];np.save(S+'posorto.npy',A);print(len(A))
    for nm,m in(('celé',A[:,4]<9e9),('západ',A[:,4]<-3500),('střed',abs(A[:,4])<1500),('východ',A[:,4]>1500),('sever',A[:,5]<-3500),('jih',A[:,5]>1000)):
        B=A[m];w=np.ones(len(B));X=np.c_[np.ones(len(B)),B[:,2]]
        for _ in range(20):
            v=np.linalg.lstsq(X*w[:,None],B[:,:2]*w[:,None],rcond=None)[0];r=np.hypot(*(B[:,:2]-X@v).T);w=1/np.sqrt(1+(r/.4)**2)
        print(nm,len(B),'posun na zemi x,z',v[0].round(2),'na metr výšky',v[1].round(3),'zbytek',np.median(r).round(2))
