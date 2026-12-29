"""zebnet.py K – síť z auta/carnet.py přeučená na přechody i šrafy -> srfnn.npy [x,z,úhel,p]"""
import sys
src=open('/home/user/Claud/zlin3d/nastroje/auta/carnet.py').read().split("if __name__=='__main__':")[0]
exec(src)
ZN=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));B=[]
Kz=json.load(open('zeb/konec.json'));raw=[(p[0],p[1],np.degrees(k[2])%180) for k in Kz for p in k[3]]
for l in ZN['l']:
    if l[0]>=40 and len(l)==5 and 14<np.hypot(l[3],l[4])<110:raw.append((l[1]/20+l[3]/40,l[2]/20+l[4]/40,np.degrees(np.arctan2(l[4],l[3]))%180))
for q in raw:
    if not any(abs(q[0]-b[0])<4.5 and abs(q[1]-b[1])<4.5 and np.hypot(q[0]-b[0],q[1]-b[1])<4.5 for b in B):B.append(q)
A=np.array(B);print('vzorů',len(raw),len(A));from scipy.spatial import cKDTree
NEG=np.array([q[:2] for q in json.load(open('zeb/vse.json'))[:900]]);NEG=NEG[cKDTree(np.array(raw)[:,:2]).query(NEG)[0]>7];WN=.5;IGN=None;K=int(sys.argv[1]);G={}
for x,z,a in A:
    for t in {(int((x+d)//250),int((z+e)//250)) for d in(-4,4) for e in(-4,4)}:G.setdefault(t,[]).append((x,z,a))
P=[tuple(map(jn.asarray,q)) for q in np.load('zebnet.npy',allow_pickle=True)]
O=optax.chain(optax.clip_by_global_norm(5.),optax.adamw(optax.cosine_onecycle_schedule(K,1.5e-3,.15),weight_decay=1e-4));S=O.init(P)
@jax.jit
def st(P,S,*b):l,g=jax.value_and_grad(loss)(P,*b);u,S=O.update(g,S,P);return optax.apply_updates(P,u),S,l
from multiprocessing.pool import ThreadPool
rg=[np.random.default_rng(s) for s in range(2)];po=ThreadPool(2);q=[po.apply_async(sample,(rg[s],G)) for s in range(2)];t=time.time();m=0
for k in range(K):
    b=q.pop(0).get();q.append(po.apply_async(sample,(rg[k%2],G)));P,S,L=st(P,S,*b);m=.97*m+.03*float(L) if k else float(L)
    if k%50==0:print(k,round(m,3),round(time.time()-t),flush=True)
np.save('srfnet.npy',np.array([tuple(np.asarray(v) for v in q_) for q_ in P]+[None],dtype=object)[:-1],allow_pickle=True)
R=det(P,.1);np.save('srfnn.npy',R);from scipy.spatial import cKDTree
for th in(.1,.2,.3,.4,.5,.6,.7):q=R[R[:,3]>th];print(th,len(q),'známých',round((cKDTree(q[:,:2]).query(A[:,:2])[0]<2.5).mean(),3),'nových',int((cKDTree(np.array(raw)[:,:2]).query(q[:,:2])[0]>5).sum()))
print('HOTOVO',round(time.time()-t))
