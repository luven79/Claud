import json,numpy as np
R=json.loads(json.loads(open('cerp/nak.txt').read()[5:]));print(len(R),'aut')
P=np.array([r[4] for r in R]).reshape(len(R),9,2)   # povrch nad terénem v cm, příčná poloha -1.5..1.5 m, přední/zadní
t=np.array([r[3] for r in R]);X=np.array([[r[0],r[1],r[2]] for r in R])
L=P[:,2].mean(1);Q=P[:,6].mean(1);d=Q-L        # rozdíl povrchu vpravo - vlevo u kol (±0.75)
print('schod pod koly >5 cm',(abs(d)>5).sum(),'>8',(abs(d)>8).sum(),'>12',(abs(d)>12).sum())
s=(d+t)/1.5;print('celkový příčný sklon >8 %',(abs(s)>8).sum(),'>12 %',(abs(s)>12).sum(),'>15 %',(abs(s)>15).sum())
import collections
hi=np.maximum(L,Q)[abs(d)>8];lo=np.minimum(L,Q)[abs(d)>8];print(collections.Counter(zip((lo/5).round().astype(int)*5,(hi/5).round().astype(int)*5)).most_common(12))
i=np.argmin(np.hypot(X[:,0]-720.3,X[:,1]+116.9));print(X[i],P[i].tolist(),t[i])
np.savez('cerp/nak.npz',X=X,P=P,t=t,d=d,s=s)
