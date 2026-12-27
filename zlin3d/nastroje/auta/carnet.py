"""Malá plně konvoluční síť na střed a natočení aut (4 px/m, výstup po 0,5 m). python carnet.py uc vaha_neg kroku [ign.npy] -> carnet.npz ; python carnet.py det -> autnn.npy [x,z,úhel,p]"""
import numpy as np,json,sys,time,jax,jax.numpy as jn,optax
import cv2
I=np.load('dl4_i.npy');T=np.load('dl4.npy',mmap_mode='r');MA=np.load('dlm.npy',mmap_mode='r');IX={tuple(t):k for k,t in enumerate(I.tolist())}
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)[:,:3]/[10,10,1]
SP=[(6,16,1),(16,32,2),(32,32,1),(32,64,2),(64,64,1),(64,64,1),(64,64,1),(96,48,1)]
def init(k):
    P=[]
    for a,b,s in SP:k,q=jax.random.split(k);P.append((jax.random.normal(q,(3,3,a,b))*np.sqrt(2/(9*a)),jn.zeros(b)))
    P.append((jn.zeros((1,1,48,3)),jn.array([-4.,0,0])));return P
def net(P,x):
    c=lambda x,k,s:jax.nn.leaky_relu(jax.lax.conv_general_dilated(x,P[k][0],(s,s),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+P[k][1],.1)
    x=c(x,0,1);x=c(x,1,2);h=(x+c(x,2,1))*.7;x=c(h,3,2)
    for k in(4,5,6):x=(x+c(x,k,1))*.7
    x=c(jn.concatenate([x.repeat(2,1).repeat(2,2),h],-1),7,1)
    w,b=P[-1];return jax.lax.conv_general_dilated(x,w,(1,1),'SAME',dimension_numbers=('NHWC','HWIO','NHWC'))+b
def pre(im):
    l=np.log(im.astype('f4')+12.);g=cv2.blur(l,(33,33),borderType=cv2.BORDER_REFLECT);return np.concatenate([(l-g)*2,(l-4.4)],-1)
def loss(P,x,h,w,an,ap):
    o=net(P,x);p=o[...,0];q=jax.nn.sigmoid(p);lp=jax.nn.log_sigmoid(p);ln=jax.nn.log_sigmoid(-p);n=ap.sum()+1
    L=-(ap*(1-q)**2*lp).sum()/n-(w*(1-ap)*(1-h)**4*q**2*ln).sum()/n;e=((o[...,1:]-an)**2).sum(-1);return L+.3*(e*(h>.3)*h).sum()/n
N=128
def sample(rng,G,B=24):
    X=np.empty((B,N,N,6),'f4');H=np.zeros((B,64,64),'f4');W=np.ones((B,64,64),'f4');AN=np.zeros((B,64,64,2),'f4');AP=np.zeros((B,64,64),'f4');v,u=np.mgrid[0:64,0:64]
    for b in range(B):
        if rng.random()<.72:x,z=A[rng.integers(len(A)),:2]+rng.uniform(-11,11,2);k=IX.get((int(x//250),int(z//250)))
        elif NEG is not None and rng.random()<.5:x,z=NEG[rng.integers(len(NEG)),:2]+rng.uniform(-9,9,2);k=IX.get((int(x//250),int(z//250)))
        else:k=rng.integers(len(I));x,z=I[k]*250+rng.uniform(16,234,2)
        if k is None:k=0;x,z=I[0]*250+125.
        i,j=I[k];c=int(np.clip((x-i*250)*4-64,0,1000-N))//4*4;r=int(np.clip((z-j*250)*4-64,0,1000-N))//4*4
        im=np.asarray(T[k,r:r+N,c:c+N]).astype('f4')*rng.uniform(.6,1.45)*rng.uniform(.93,1.07,3).astype('f4');m=np.asarray(MA[k,r//4:r//4+32,c//4:c//4+32]);w=np.where(m>=5,1.,WN).astype('f4').repeat(2,0).repeat(2,1)
        for x0,z0,a in G.get((i,j),()):
            pu,pv=((x0-i*250)*4-c)/2-.5,((z0-j*250)*4-r)/2-.5
            if not(-6<pu<70 and -6<pv<70):continue
            d2=(u-pu)**2+(v-pv)**2;h=np.exp(-d2/2.);t=h>H[b];H[b]=np.maximum(H[b],h);AN[b][t]=(np.cos(2*np.radians(a)),np.sin(2*np.radians(a)));qu,qv=int(round(pu)),int(round(pv));w[d2<16]=1.
            if 0<=qu<64 and 0<=qv<64:AP[b,qv,qu]=1
        if IGN is not None:
            for x0,z0 in IGN.get((i,j),()):
                pu,pv=((x0-i*250)*4-c)/2-.5,((z0-j*250)*4-r)/2-.5
                if -6<pu<70 and -6<pv<70:w[((u-pu)**2+(v-pv)**2<30)&(H[b]<.05)]=0
        y=pre(np.clip(im,0,255))
        if rng.random()<.5:y=y[:,::-1];H[b]=H[b][:,::-1].copy();w=w[:,::-1];AP[b]=AP[b][:,::-1].copy();AN[b]=AN[b][:,::-1]*np.array([1,-1])
        for _ in range(rng.integers(2)):y=y.transpose(1,0,2);H[b]=H[b].T.copy();w=w.T;AP[b]=AP[b].T.copy();AN[b]=AN[b].transpose(1,0,2)*np.array([-1,1])
        X[b]=y;W[b]=w
    return X,H,W,AN,AP
def det(P,th=.2):
    from concurrent.futures import ThreadPoolExecutor
    f=jax.jit(lambda x:net(P,x));R=[]
    for k,(i,j) in enumerate(I.tolist()):
        im=np.zeros((1064,1064,3),'u1')   # okraj ze sousedních dlaždic
        for a in(-1,0,1):
            for b in(-1,0,1):
                q=IX.get((i+a,j+b))
                if q is None:continue
                s=lambda d:(slice(0,32),slice(968,1000)) if d<0 else (slice(32,1032),slice(0,1000)) if d==0 else (slice(1032,1064),slice(0,32));(dy,sy),(dx,sx)=s(b),s(a);im[dy,dx]=T[q,sy,sx]
        o=np.asarray(f(pre(im)[None]))[0];p=1/(1+np.exp(-o[...,0]));mx=cv2.dilate(p,np.ones((3,3),'u1'));y,x=np.nonzero((p>=mx)&(p>th))
        l=(x>=16)&(x<516)&(y>=16)&(y<516);y,x=y[l],x[l]
        for r,c in zip(y,x):
            w=p[r-1:r+2,c-1:c+2]**2;dy,dx=np.mgrid[-1:2,-1:2];R.append((i*250+(c-16+.5+(w*dx).sum()/w.sum())/2,j*250+(r-16+.5+(w*dy).sum()/w.sum())/2,np.degrees(np.arctan2(o[r,c,2],o[r,c,1]))/2%180,p[r,c]))
    return np.array(R)
if __name__=='__main__':
    WN=.25;IGN=None;l=np.load('autlab.npy');NEG=l[l[:,3]==0][:,:2]
    if sys.argv[1]=='uc':
        WN=float(sys.argv[2]);K=int(sys.argv[3]);G={}
        if len(sys.argv)>4:
            _o=np.load('k2old.npy');A=np.array([q for q in A if not (np.hypot(*(_o[:,:2]/10-q[:2]).T)<.05).any()]+np.load('k2pos.npy')[:,:3].tolist());NEG=np.vstack([NEG,np.load('k2neg2.npy')[:,:2]]);print('vzorů',len(A),len(NEG),flush=True)
            IGN={}
            for x,z in np.load(sys.argv[4])[:,:2]:IGN.setdefault((int(x//250),int(z//250)),[]).append((x,z))
        for x,z,a in A:
            for t in {(int((x+d)//250),int((z+e)//250)) for d in(-4,4) for e in(-4,4)}:G.setdefault(t,[]).append((x,z,a))
        try:P=[tuple(map(jn.asarray,q)) for q in np.load('carnet.npy',allow_pickle=True)] if len(sys.argv)>4 else init(jax.random.PRNGKey(0))
        except FileNotFoundError:P=init(jax.random.PRNGKey(0))
        O=optax.chain(optax.clip_by_global_norm(5.),optax.adamw(optax.cosine_onecycle_schedule(K,3e-3 if IGN is None else 1.5e-3,.15),weight_decay=1e-4));S=O.init(P)
        @jax.jit
        def st(P,S,*b):l,g=jax.value_and_grad(loss)(P,*b);u,S=O.update(g,S,P);return optax.apply_updates(P,u),S,l
        from multiprocessing.pool import ThreadPool
        rg=[np.random.default_rng(s) for s in range(3)];po=ThreadPool(3);q=[po.apply_async(sample,(rg[s],G)) for s in range(3)];t=time.time();m=0
        for k in range(K):
            b=q.pop(0).get();q.append(po.apply_async(sample,(rg[k%3],G)));P,S,L=st(P,S,*b);m=.98*m+.02*float(L) if k else float(L)
            if k%100==0:print(k,round(m,3),round(time.time()-t),flush=True);np.save('carnet.npy',np.array([tuple(np.asarray(v) for v in q_) for q_ in P]+[None],dtype=object)[:-1],allow_pickle=True)
        np.save('carnet.npy',np.array([tuple(np.asarray(v) for v in q_) for q_ in P]+[None],dtype=object)[:-1],allow_pickle=True);print('hotovo')
    P=[tuple(map(jn.asarray,q)) for q in np.load('carnet.npy',allow_pickle=True)];t=time.time();R=det(P);np.save('autnn.npy',R)
    from scipy.spatial import cKDTree
    d,_=cKDTree(R[:,:2]).query(A[:,:2])
    for th in(.2,.3,.4,.5,.6,.7):q=R[R[:,3]>th];d,_=cKDTree(q[:,:2]).query(A[:,:2]);e,_=cKDTree(A[:,:2]).query(q[:,:2]);print(th,'nalezeno',len(q),'známých aut zachyceno',round((d<1.4).mean(),3),'nových',int((e>1.8).sum()))
    print('detekce',round(time.time()-t),'s')
