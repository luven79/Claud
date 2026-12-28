"""osy73m.py – okraje zpevněné plochy po obou stranách každé cesty z ortofota (0,25 m), medián po 12 m -> osy73.npz + výpis"""
import json,math,numpy as np,sys
from multiprocessing import Pool
S='/tmp/claude-0/s/296628641854/scratchpad/'
P=json.loads(json.loads(open(S+'cst.txt').read()[5:]))
O=np.arange(-9,9.01,.25)
def init():
    global T,IX,G,dsm
    T=np.load(S+'dl4.npy',mmap_mode='r');IX={tuple(q):k for k,q in enumerate(np.load(S+'dl4_i.npy').tolist())};G=np.load(S+'t5/G0.npy',mmap_mode='r')
    ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
def smp(x,z):
    i=np.floor(x/250).astype(int);j=np.floor(z/250).astype(int);C=np.full(x.shape+(3,),np.nan,'f4')
    for a,b in {(int(a),int(b)) for a,b in zip(i.ravel(),j.ravel())}:
        k=IX.get((a,b))
        if k is None:continue
        m=(i==a)&(j==b);C[m]=T[k][np.clip(((z[m]-b*250)*4).astype(int),0,999),np.clip(((x[m]-a*250)*4).astype(int),0,999)]
    return C
def jed(p):
    k,cl,w,nm,l,zv,br=p;q=np.array(l,'f8').reshape(-1,2);D=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,D>.05]]
    if len(q)<2 or br:return None
    D=np.hypot(*np.diff(q,axis=0).T);s=np.r_[0,np.cumsum(D)];L=s[-1]
    if L<8:return None
    t=np.arange(.5,L,1.);f=lambda a:np.c_[np.interp(a,s,q[:,0]),np.interp(a,s,q[:,1])];c=f(t);u=f(np.minimum(t+1.5,L))-f(np.maximum(t-1.5,0));u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]]
    X=c[:,0,None]+n[:,0,None]*O;Y=c[:,1,None]+n[:,1,None]*O;C=smp(X,Y)
    from scipy.ndimage import gaussian_filter
    ok=np.isfinite(C[...,0]);C=np.nan_to_num(C);C=np.stack([gaussian_filter(C[...,h],(1.2,.8)) for h in range(3)],-1);su=C.sum(2)+1;eg=(2*C[...,1]-C[...,0]-C[...,2])/su;v=su/3
    A,B=X[:,::4],Y[:,::4];g=G[np.clip(((B+6800)/2).round().astype(int),0,G.shape[0]-1),np.clip(((A+7250)/2).round().astype(int),0,G.shape[1]-1)];h=np.asarray(dsm(A.ravel(),B.ravel())).reshape(A.shape)-g;h=np.repeat(h,4,1)[:,:len(O)]
    dob=ok&(v>56)&~(h>1.6);z=eg>.05;m=len(O)//2;E=np.full((len(t),2),np.nan);K=np.zeros((len(t),2),bool)
    zz=z[:,:-1]&z[:,1:]          # aspoň 0,5 m zeleně
    for r in range(len(t)):
        for e,sg in((0,-1),(1,1)):
            # od osy ven; když je osa v zeleni, hledá se nejbližší zpevněné místo do 2,5 m až ve spojení
            idx=range(m,len(O)-1) if sg>0 else range(m-1,-1,-1)
            for i in idx:
                if not dob[r,i]:break
                if zz[r,i]:E[r,e]=abs(O[i+(0 if sg>0 else 1)]);K[r,e]=1;break
            else:E[r,e]=9;K[r,e]=1
    H=(~z)&dob
    return k,t,E,H[:,::2],dob[:,::2]
if __name__=='__main__':
    W=[p for p in P if p[1]!='rail' and p[1]!='steps' and len(p[4])>=4]
    with Pool(4,init) as po:R=[r for r in po.map(jed,W,chunksize=40) if r]
    import pickle;pickle.dump(R,open(S+'osy73.pkl','wb'));print(len(R),sum(len(r[1]) for r in R))
