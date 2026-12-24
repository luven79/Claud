# učení a řazení: štítky v sola/lab.json {index: 0/1}; python3 solt.py -> sola/pp.npy (pravděpodobnost)
import json,numpy as np
from sklearn.ensemble import ExtraTreesClassifier
S='/tmp/claude-0/s/296628641854/scratchpad/';F=np.load(S+'sola/feat.npy');L={int(k):v for k,v in json.load(open(S+'sola/lab.json')).items()}
k=np.array(sorted(L));y=np.array([L[i] for i in k]);m=ExtraTreesClassifier(600,class_weight='balanced',min_samples_leaf=2,n_jobs=4,random_state=1,oob_score=True,bootstrap=True).fit(F[k],y)
o=m.oob_decision_function_[:,1];print('štítků',len(k),y.sum(),'oob přesnost',((o>.5)==y).mean(),'fp',((o>.5)&(y==0)).sum(),'fn',((o<=.5)&(y==1)).sum())
p=m.predict_proba(F)[:,1];p[k]=o;np.save(S+'sola/pp.npy',p);print([int((p>t).sum()) for t in(.3,.4,.5,.6,.7)])
