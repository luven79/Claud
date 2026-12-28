# auta, která přichycením na polohu z ortofota skončila na hraně terénu, zpět na polohu z r74 – JEDNOU
import json,numpy as np
from scipy.spatial import cKDTree as K
f='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(f));N=np.array(J['a']).reshape(-1,4);assert len(N)==24140
O=np.array(json.load(open('zaloha75/zlin_auta.json'))['a']).reshape(-1,4);n=0
q=np.array(json.load(open('strm_in.json')))[:,:2]*10
for p in q:
    j=np.argmin(np.hypot(*(N[:,:2]-p).T));d=np.hypot(*(O[:,:2]-N[j,:2]).T);k=np.argmin(d)
    if not 1<d[k]<27:continue
    e=np.hypot(*(N[:,:2]-O[k,:2]).T);e[j]=1e9
    if e.min()<17:print('blízko jiného',N[j],O[k],e.min());continue
    N[j]=[*O[k,:3],N[j,3]];n+=1
print('vráceno',n);J['a']=N.ravel().tolist();json.dump(J,open(f,'w'),separators=(',',':'))
