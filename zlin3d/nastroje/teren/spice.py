"""Kde model uhýbá od vlastního hladkého profilu cesty (pas.npz osa cesty × výsledná výška lad.npz)."""
import json,numpy as np
from scipy.spatial import cKDTree as T
p=np.load('pas.npz');L=json.load(open('pasL.json'));l=np.load('lad.npz');k=abs(p['N'])<.36;P=np.c_[p['X'],p['Z']][k];Y=p['Y'][k];I=p['I'][k];K=p['K'][k]
t=T(np.c_[l['x'],l['z']]);d,i=t.query(P);m=(l['y']-l['r'])[i];cil=l['y'][i];ok=d<.5;e=m-Y;print('bodů',ok.sum(),{int(c):[int(((abs(e)>h)&ok&(K==c)).sum()) for h in(.1,.15,.25,.4)] for c in np.unique(K)})
# krátký výkyv: odchylka proti mediánu odchylek v okolí 6 m téže cesty
o=np.lexsort((p['A'][k],I));P,Y,I,K,e,ok,cil,m=[v[o] for v in(P,Y,I,K,e,ok,cil,m)];from scipy import ndimage as nd
S=p['A'][k][o]
b=nd.median_filter(np.where(ok,e,0),13);q=ok&(abs(e-b)>.12);C=[]
for j in np.flatnonzero(q):
    if C and I[C[-1][-1]]==I[j] and np.hypot(*(P[C[-1][-1]]-P[j]))<6:C[-1].append(j)
    else:C.append([j])
R=[(int(K[c[0]]),*P[c[int(np.argmax(abs(e-b)[c]))]].round(1).tolist(),round(float((e-b)[c][np.argmax(abs(e-b)[c])]),2),round(float((cil-Y-b)[c][np.argmax(abs(e-b)[c])]),2),len(c)) for c in C]
print(len(R),{c:sum(r[0]==c for r in R) for c in range(5)});R.sort(key=lambda r:-abs(r[3]));print(R[:60]);json.dump(R,open('spice.json','w'))
