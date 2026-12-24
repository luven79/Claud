# přeučení s ručními štítky budov: sola/rlab.json {budova: 0/1}
import json,sys,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';src=open(S+'solrt.py').read().split("y=lab>.6")[0];exec(src)
S='/tmp/claude-0/s/296628641854/scratchpad/'
LB={int(k):v for k,v in json.load(open(S+'sola/rlab.json')).items()};p0=np.load(S+'sola/rp.npy')
bi=np.array([e[0] for e in A]);hl=np.array([LB.get(int(i),-1) for i in bi]);mx={i:max(p0[k] for k in by[i]) for i in by}
y=(lab>.6)|((hl==1)&(lab==0)&(p0>np.minimum(.2,.6*np.array([mx[i] for i in bi]))));neg=(hl==0)|((hl==-1)&(lab==0));use=(y|neg)&(hl!=2)
w=np.where(hl==0,4.,np.where(hl==1,2.,1.))
C=ExtraTreesClassifier(500,min_samples_leaf=2,class_weight='balanced',n_jobs=3,random_state=2);p=np.zeros(len(A))
for f in range(5):
    te=bi%5==f;tr=~te&use;C.fit(X[tr],y[tr],sample_weight=w[tr]);p[te]=C.predict_proba(X[te])[:,1]
np.save(S+'sola/rp.npy',p);O={i:max(p[k] for k in by[i] if A[k][13]==0) for i in by if any(A[k][13]==0 for k in by[i])}
for t in(.2,.3,.4,.5):print(t,'kladné',round(np.mean([v>t for i,v in O.items() if LB.get(i)==1]),2),'záporné',round(np.mean([v>t for i,v in O.items() if LB.get(i)==0]),2),'neviděné',sum(v>t for i,v in O.items() if i not in LB))
