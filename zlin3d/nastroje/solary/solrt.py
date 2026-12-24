import json,numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import cross_val_predict,GroupKFold
S='/tmp/claude-0/s/296628641854/scratchpad/sola/'
A=[e for w in range(3) for e in json.load(open(S+f'r{w}.json'))];by={}
for k,e in enumerate(A):by.setdefault(e[0],[]).append(k)
def ft(k):
    e=A[k];g=e[14];sh,lo=min(e[3],e[4]),max(e[3],e[4]);sib=[A[t] for t in by[e[0]] if t!=k];same=sum(abs(min(t[3],t[4])-sh)<.2 and t[10]==e[10] for t in sib)
    r,gg,b=g[4:7];L=(r+gg+b)/3
    return [sh,lo,sh*lo,e[6],e[7],e[8],e[9],e[10],e[11],e[12],*g,b-r,gg-(r+b)/2,(b-r)/L,same,len(sib),sh%1.05,sh%1.72,g[8]-L]
X=np.array([ft(k) for k in range(len(A))]);lab=np.array([e[13] for e in A]);y=lab>.6;use=y|(lab==0)
print('kladných',y.sum(),'budov',len({A[k][0] for k in np.flatnonzero(y)}))
grp=np.array([e[0] for e in A]);C=ExtraTreesClassifier(500,min_samples_leaf=2,class_weight='balanced_subsample',n_jobs=3,random_state=1)
p=np.zeros(len(A));ix=np.flatnonzero(use);p[ix]=cross_val_predict(C,X[ix],y[ix],groups=grp[ix],cv=GroupKFold(6),method='predict_proba')[:,1]
for t in(.2,.3,.4,.5,.6):print(t,'zachyceno',round((p[y]>t).mean(),2),'nových',((p>t)&(lab==0)).sum(),'budov',len({A[k][0] for k in np.flatnonzero((p>t)&(lab==0))}))
np.save(S+'rp.npy',p)
for X_,Z_ in((459,152),(564,135),(437,171),(866,160)):print((X_,Z_),sorted([round(p[k],2) for k,e in enumerate(A) if abs(e[1]-X_)<12 and abs(e[2]-Z_)<12],reverse=True)[:6])
