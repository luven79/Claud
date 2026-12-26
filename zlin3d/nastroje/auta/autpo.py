# přesná poloha: nejlepší kandidáti podle hran, vybere klasifikátor
import autkl as K,autsn as a,numpy as np,json,math,re
from multiprocessing import Pool
from sklearn.svm import LinearSVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)
def ka(i):
    x,z,an=A[i,0]/10,A[i,1]/10,A[i,2];R=6.;k=12
    im=np.asarray(a.g.vyr(x,z,R,int(2*R*k)),'f4');im=np.log(im+12);im=np.stack([a.nd.gaussian_filter(im[...,c],1.4) for c in range(3)],-1);r=[]
    U=np.linspace(-1.8,1.8,9);V=np.linspace(-.6,.6,4);G,H=np.meshgrid(np.arange(-2.6,2.61,.2),np.arange(-2.6,2.61,.2));u0=G.ravel()[:,None];v0=H.ravel()[:,None]
    for da in(0,-8,8,-16,16):
        t=math.radians(an+da);c,s=math.cos(t),math.sin(t)
        def S(u,v):
            X=(R+c*(u0+u)-s*(v0+v))*k;Y=(R+s*(u0+u)+c*(v0+v))*k;return im[np.clip(Y.astype(int),0,im.shape[0]-1),np.clip(X.astype(int),0,im.shape[1]-1)]
        o=U*0;e=V*0;m=np.array([np.median(abs(P-Q).mean(-1),1) for P,Q in((S(U,o+1.15),S(U,o+.65)),(S(U,o-1.15),S(U,o-.65)),(S(e+2.4,V),S(e+1.9,V)),(S(e-2.4,V),S(e-1.9,V)))])
        sc=np.minimum(m,.45).mean(0)+.5*np.minimum(m[0],m[1])-.012*(u0[:,0]**2+v0[:,0]**2)-abs(da)*.003
        for w in np.argsort(-sc)[:25]:uu,vv=u0[w,0],v0[w,0];r.append((sc[w],x+c*uu-s*vv,z+s*uu+c*vv,(an+da)%180))
    r.sort(key=lambda q:-q[0]);o=[]
    for q in r:
        if all(abs(q[1]-p[1])+abs(q[2]-p[2])>.7 for p in o):o.append(q)
        if len(o)==5:break
    return [(i,)+q for q in o]
if __name__=='__main__':
    o=np.lexsort((A[:,1]//2500,A[:,0]//2500)).tolist()
    with Pool(4) as p:r=p.map(ka,o,chunksize=60)
    np.save('autka.npy',np.array([q for t in r for q in t]))
