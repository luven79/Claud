import numpy as np,posorto as p,osy73m as M
from multiprocessing import Pool
def jed(q):
    r=np.array(q[0][0]).reshape(-1,2);a=np.roll(r,-1,0)-r;d=np.hypot(*a.T)
    if len(r)>14 or d.sum()<24 or d.sum()>90:return None
    ar=(r[:,0]*np.roll(r[:,1],-1)-r[:,1]*np.roll(r[:,0],-1)).sum()/2;Q=[];N=[]
    for s,v,l in zip(r,a,d):
        if l<3:continue
        t=np.arange(.6,l-.5,.5)[:,None]/l;Q.append(s+v*t);N.append(np.repeat([[v[1]/l,-v[0]/l]],len(t),0)*(1 if ar>0 else -1))
    if not Q:return None
    Q=np.vstack(Q);N=np.vstack(N);o=np.arange(-2,2.01,.25);W=np.zeros((17,17))
    for i,dy in enumerate(o):
        for j,dx in enumerate(o):
            X=Q+[dx,dy];W[i,j]=np.mean(np.clip(np.asarray(M.dsm(*(X-N*.6).T))-np.asarray(M.dsm(*(X+N*.6).T)),0,3))
    i,j=np.unravel_index(W.argmax(),W.shape);return (o[j],o[i],W.max()) if 0<i<16 and 0<j<16 and W.max()>1.2 else None
if __name__=='__main__':
    rng=np.random.default_rng(1);K=[q for q in p.J if q];K=[K[i] for i in rng.permutation(len(K))[:5000]]
    with Pool(4,M.init) as P:A=np.array([a for a in P.map(jed,K,chunksize=40) if a])
    print('laser',len(A),'medián',np.median(A,0),'průměr',A.mean(0).round(2))
    import cv2;M.init();from PIL import Image
    S=[q for q in K if len(q[0][0])<14 and 20<np.ptp(np.array(q[0][0]).reshape(-1,2),0).prod()<130][:24];T=[]
    for q in S:
        r=np.array(q[0][0]).reshape(-1,2);c=r.mean(0);g=np.arange(-9,9,.06);X,Y=np.meshgrid(c[0]+g,c[1]+g);im=np.nan_to_num(M.smp(X,Y));im=(np.clip(im/255,0,1)**.7*255).astype('u1').copy();cv2.polylines(im,[np.round((r-c+9)/.06).astype(np.int32)],True,(255,0,0),1);T.append(im)
    Image.fromarray(np.vstack([np.hstack(T[k:k+6]) for k in range(0,24,6)])).save('poslas.jpg',quality=88)
