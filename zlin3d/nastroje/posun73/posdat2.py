import json,numpy as np,osy73m as M
Z='/home/user/Claud/zlin3d/';M.init();M.T=np.load('dl4n.npy',mmap_mode='r')
from scipy.ndimage import gaussian_filter
O=[(dx,dz) for dz in np.arange(-1.5,1.51,.25) for dx in np.arange(-1.5,1.51,.25)]
rng=np.random.default_rng(0)
def naj(nm,f):
    V=np.array([f(dx,dz) for dx,dz in O]);k=V.argmax();print(nm,'nejlepší posun na opraveném snímku',O[k],'hodnota',V[k].round(3),'bez posunu',V[O.index((0,0))].round(3),flush=True)
jas=lambda x,z:np.nan_to_num(M.smp(x,z)).mean(-1)
import sys
W=sys.argv[1]

S=json.load(open(Z+'zlin_sirky.json'))
def eg(x,z):c=np.nan_to_num(M.smp(x,z));return (2*c[...,1]-c[...,0]-c[...,2])/(c.sum(-1)+1)
def okr(nm,PL):
    X=[];N=[]
    for v in PL:
        v=np.array(v,float).reshape(-1,2);a=np.roll(v,-1,0)-v;ar=(v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1)).sum()
        for p,e in zip(v,a):
            d=np.hypot(*e)
            if d>.8:
                for t in np.arange(.4,d,1.5):X.append(p+e*t/d);N.append(np.array([e[1],-e[0]])/d*np.sign(ar))
    X=np.array(X);N=np.array(N);w=rng.permutation(len(X))[:5000];X=X[w];N=N[w]
    naj(nm+' zeleň',lambda dx,dz:np.mean(np.clip(eg(X[:,0]+dx+N[:,0]*.6,X[:,1]+dz+N[:,1]*.6),-.02,.12)-np.clip(eg(X[:,0]+dx-N[:,0]*.6,X[:,1]+dz-N[:,1]*.6),-.02,.12)))
if W=='s':
    okr('av',[r[1] for r in S['av']]);okr('pp',[r[1] for r in S['pp']]);okr('v',S['v']);okr('pl',[r[1] for r in S['pl']])
    G=json.load(open(Z+'zlin_zahrady.json'));b=np.array(G['b'],float);md=lambda x,z:(lambda c:(c[...,2]-c[...,0])/(c.sum(-1)+1))(np.nan_to_num(M.smp(x,z)))
    naj('bazény',lambda dx,dz:sum(md(b[:,0]+dx+u*b[:,2]/2,b[:,1]+dz+u*b[:,3]/2) for u in(0,)).mean())
if W=='a':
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
    for k,(p,q) in enumerate(((16000,24000),(24400,26000))):auta(f'auta {p}–{q}',a[p:q][rng.permutation(len(a[p:q]))[:1200]])
if W=='k':
    G=json.load(open(Z+'zlin_zahrady.json'));k=np.array(G['k'],float).reshape(-1,3);k=k[rng.permutation(len(k))[:3000]];x,z=k[:,0]/10,k[:,1]/10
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
        q=np.array(q);q=q[rng.permutation(len(q))[:1500]];naj(f'  p{kk} zeleň',lambda dx,dz:eg(q[:,0]+dx,q[:,1]+dz).mean());naj(f'  p{kk} laser',lambda dx,dz:np.clip(dz_(q[:,0]+dx,q[:,1]+dz)-b(q[:,0],q[:,1]),0,3).mean())
