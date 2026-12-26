import autkl as K,numpy as np,math,json
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
C=np.load('autka.npy');rg=np.random.default_rng(3)
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
n=int(C[:,0].max())+1
if __name__=='__main__':
    f=K.vse([tuple(r) for r in C[:,2:5]])
    b=np.unique(C[:,0],return_index=True)[1];g=b[C[b,1]>.66];g=rg.permutation(g)[:1500]
    P=C[g,2:5];N=[]
    for x,z,a in P:
        t=math.radians(a);c,s=math.cos(t),math.sin(t);u,v=[(rg.uniform(1.3,2.6)*rg.choice([-1,1]),rg.uniform(-.4,.4)),(rg.uniform(-.8,.8),rg.uniform(.7,1.6)*rg.choice([-1,1]))][rg.integers(2)];N.append((x+c*u-s*v,z+s*u+c*v,a))
    lab=np.load('autlab.npy');N=np.r_[np.array(N),lab[lab[:,3]==0][:,:3][rg.permutation((lab[:,3]==0).sum())[:900]]]
    X=np.r_[f[g],K.vse([tuple(r) for r in N])];Y=np.r_[np.ones(len(g)),np.zeros(len(N))]
    m=make_pipeline(StandardScaler(),SVC(C=2,gamma=.0008,class_weight='balanced'));h=rg.permutation(len(Y));m.fit(X[h[:-600]],Y[h[:-600]]);print('přesnost',(m.predict(X[h[-600:]])==Y[h[-600:]]).mean());m.fit(X,Y)
    from multiprocessing import Pool
    with Pool(4) as p:d=np.concatenate(p.map(m.decision_function,np.array_split(f,40)))
    np.save('autd.npy',d)
    sc=d+1.2*C[:,1]
    # hladově bez překryvů
    ok=[];pos=np.full((n,3),np.nan);S=np.full(n,-9.);G={}
    def koliz(x,z,a):
        t=math.radians(a);c,s=math.cos(t),math.sin(t)
        for i in(-1,0,1):
            for j in(-1,0,1):
                for X,Z,B in G.get((int(x//5)+i,int(z//5)+j),()):
                    dx,dz=X-x,Z-z;pa=abs((a-B+90)%180-90)<30
                    if (abs(dx*c+dz*s)<3.7 and abs(-dx*s+dz*c)<1.55) if pa else math.hypot(dx,dz)<2.6:return True
        return False
    for q in np.argsort(-sc):
        i=int(C[q,0])
        if S[i]>-9 or d[q]<-1.2:continue
        x,z,a=C[q,2:5]
        if koliz(x,z,a):continue
        S[i]=sc[q];pos[i]=x,z,a;G.setdefault((int(x//5),int(z//5)),[]).append((x,z,a))
    u=np.isnan(pos[:,0]);print('usazeno',(~u).sum(),'neusazeno',u.sum())
    dl=np.hypot(pos[~u,0]-A[~u,0]/10,pos[~u,1]-A[~u,1]/10);print('posun',np.percentile(dl,[25,50,75,95]).round(2));np.save('autpos.npy',np.c_[pos,S])
