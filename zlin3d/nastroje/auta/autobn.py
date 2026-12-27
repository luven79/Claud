"""Znovu posoudit auta vyřazená v r67: přichycení na opraveném snímku + třídič -> autobn.npy [x,z,úhel,p,starý idx]"""
import json,numpy as np,math
from multiprocessing import Pool
from scipy.spatial import cKDTree
import autkl,autsn
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
A,B=[np.array(json.load(open(f))['a'],float).reshape(-1,4)[:,:3]/[10,10,1] for f in('auta_6859ec2.json','/home/user/Claud/zlin3d/zlin_auta.json')]
v=np.load('autvs.npy');v=v[np.argsort(v[:,0])]
def sn(i):autsn.q=A;autsn.L=np.arange(len(A));n,b=autsn.sn(i);return [b[1],b[2],b[3],b[0]]
if __name__=='__main__':
    T=cKDTree(B[:,:2]);d,_=T.query(A[:,:2]);W=np.flatnonzero(d>1.6);print('vyřazených bez auta poblíž',len(W))
    with Pool(4) as p:S=np.array(p.map(sn,W,chunksize=40))
    L=np.load('autlab.npy');L[:,1]-=.007/1.007*(L[:,1]%250);rng=np.random.default_rng(1);k=rng.choice(len(B),900,False)
    X=autkl.vse([tuple(r) for r in np.vstack([L[:,:3],B[k],S[:,:3]])]);n=len(L);y=np.r_[L[:,3],np.ones(900)];Q=X[:n+900]
    m=make_pipeline(StandardScaler(),SVC(C=3,gamma='scale',probability=True));cv=cross_val_predict(m,Q,y,cv=5,method='predict_proba')[:,1]
    for t in(.5,.7,.85,.93):print(t,'přesnost',round((y[cv>t]).mean(),3),'záchyt',round((cv[y==1]>t).mean(),3))
    p=m.fit(Q,y).predict_proba(X[n+900:])[:,1];print('štítky',(L[:,3]==0).sum(),(L[:,3]==1).sum(),np.histogram(p,[0,.2,.5,.7,.85,.93,1]))
    np.save('autobn.npy',np.c_[S[:,:3],p,W])
