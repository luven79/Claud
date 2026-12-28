import json,numpy as np,osy73m as M
Z='/home/user/Claud/zlin3d/';M.init();M.T=np.load('dl4n.npy',mmap_mode='r')
from scipy.ndimage import gaussian_filter
O=[(dx,dz) for dz in np.arange(-1.5,1.51,.25) for dx in np.arange(-1.5,1.51,.25)]
rng=np.random.default_rng(0)
def naj(nm,f):
    V=np.array([f(dx,dz) for dx,dz in O]);k=V.argmax();print(nm,'nejlepší posun na opraveném snímku',O[k],'hodnota',V[k].round(3),'bez posunu',V[O.index((0,0))].round(3),flush=True)
jas=lambda x,z:np.nan_to_num(M.smp(x,z)).mean(-1)
R=json.load(open(Z+'zlin_znaceni.json'))
L=[l for l in R['l'] if len(l)>=5]
X=[];N=[]
for l in L:
    p=np.array(l[1:],float).reshape(-1,2);p=np.cumsum(p,0)/20
    for a,b in zip(p,p[1:]):
        d=np.hypot(*(b-a))
        if d>3:X.append((a+b)/2);N.append([-(b-a)[1]/d,(b-a)[0]/d])
X=np.array(X);N=np.array(N);naj('čáry',lambda dx,dz:np.mean(jas(X[:,0]+dx,X[:,1]+dz)-.5*jas(X[:,0]+dx+N[:,0]*.6,X[:,1]+dz+N[:,1]*.6)-.5*jas(X[:,0]+dx-N[:,0]*.6,X[:,1]+dz-N[:,1]*.6)))
r=np.array(R['r'],float).reshape(-1,5);print('r',len(r),r[0]);x,z=r[:,0]/20,r[:,1]/20;t=r[:,4]/1000;n=np.c_[-np.sin(t),np.cos(t)]
for q in(1,):naj('přechody',lambda dx,dz:np.mean(jas(x+dx,z+dz)-.5*jas(x+dx+n[:,0]*.55,z+dz+n[:,1]*.55)-.5*jas(x+dx-n[:,0]*.55,z+dz-n[:,1]*.55)))
A=json.load(open(Z+'zlin_auta.json'))
def obr(a,he,wi):
    c,s=np.cos(np.radians(a[:,2])),np.sin(np.radians(a[:,2]));P=[];n=[]
    for u in np.linspace(-he+.5,he-.5,9):
        for e in(-1,1):P.append((c*u-s*wi*e,s*u+c*wi*e));n.append((-s*e,c*e))
    for w in np.linspace(-wi+.3,wi-.3,5):
        for e in(-1,1):P.append((c*he*e-s*w,s*he*e+c*w));n.append((c*e,s*e))
    return np.array(P),np.array(n)
def auta(nm,a):
    P,n=obr(a,2.15,.9);
    def f(dx,dz):X=a[:,0]+P[:,0]+dx;Y=a[:,1]+P[:,1]+dz;return np.mean(np.minimum(abs(jas(X-n[:,0]*.25,Y-n[:,1]*.25)-jas(X+n[:,0]*.3,Y+n[:,1]*.3)),40))
    naj(nm,f)
a=np.array(A['a'],float).reshape(-1,4);a[:,:2]/=10;
for k,(p,q) in enumerate(((0,8000),(8000,16000),(16000,24000),(24400,26000))):auta(f'auta {p}–{q}',a[p:q][rng.permutation(len(a[p:q]))[:2500]])
for k in('l','t','x'):print(k,A[k][:12])
G=json.load(open(Z+'zlin_zahrady.json'));k=np.array(G['k'],float).reshape(-1,3);k=k[rng.permutation(len(k))[:9000]];x,z=k[:,0]/10,k[:,1]/10
def eg(x,z):c=np.nan_to_num(M.smp(x,z));return (2*c[...,1]-c[...,0]-c[...,2])/(c.sum(-1)+1)
naj('keře podle zeleně',lambda dx,dz:eg(x+dx,z+dz).mean());dz_=lambda X,Y:np.asarray(M.dsm(X,Y))
b=lambda X,Y:M.G[np.clip(((Y+6800)/2).round().astype(int),0,4999),np.clip(((X+7250)/2).round().astype(int),0,M.G.shape[1]-1)]
naj('keře podle laseru',lambda dx,dz:np.clip(dz_(x+dx,z+dz)-b(x,z),0,4).mean())
p=[f for f in G['p']];print('druhy p',np.unique([f[0] for f in p],return_counts=True))
for kk in np.unique([f[0] for f in p]):
    q=[];
    for f in p:
        if f[0]==kk:
            v=np.array(f[2:],float).reshape(-1,2)/10
            for s,e in zip(v,v[1:]):
                d=np.hypot(*(e-s))
                if d>4:q.append((s+e)/2)
    if len(q)<100:continue
    q=np.array(q);q=q[rng.permutation(len(q))[:6000]];naj(f'  p{kk} zeleň',lambda dx,dz:eg(q[:,0]+dx,q[:,1]+dz).mean());naj(f'  p{kk} laser',lambda dx,dz:np.clip(dz_(q[:,0]+dx,q[:,1]+dz)-b(q[:,0],q[:,1]),0,3).mean())
