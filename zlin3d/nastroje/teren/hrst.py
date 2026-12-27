"""Hrboly na 4 m (středem cesty) po jednotlivých krocích výpočtu: pas_pred (profil), pas (po smíření), pas2 (po sloučení), lad (výsledek)."""
import numpy as np,json,sys
from scipy.spatial import cKDTree as T
S=[(b[0],b[1],b[2]) for b in json.load(open('pasL.json'))];X=[];K=[]
for c,w,l in S:
    p=np.array(l).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<6 or c>2:continue
    s=np.arange(2,d[-1]-2,2.);X.append(np.stack([np.c_[np.interp(s+o,d,p[:,0]),np.interp(s+o,d,p[:,1])] for o in(-2,0,2)],1));K+=[c]*len(s)
X=np.vstack(X);K=np.array(K)
def run(nm,x,z,y):
    t=T(np.c_[x,z]);dd,i=t.query(X.reshape(-1,2),k=4,workers=2);w=1/(dd+.03)**2;h=((y[i]*w).sum(1)/w.sum(1)).reshape(-1,3);ok=(dd[:,0].reshape(-1,3)<.7).all(1);e=abs(h[:,1]-(h[:,0]+h[:,2])/2);print(nm,{c:(int((ok&(K==c)).sum()),*[round(100*float((e[ok&(K==c)]>v).mean()),2) for v in(.05,.08,.15)]) for c in range(3)},flush=True);return np.where(ok,e,-1)
R={}
for nm in sys.argv[1:]:
    q=np.load(nm+'.npz')
    if nm.startswith('lad'):R[nm]=run(nm,q['x'],q['z'],q['y']-q['r'])
    else:R[nm]=run(nm,q['X'],q['Z'],q['Y'].astype('f8'))
np.savez('hrst.npz',X=X[:,1],K=K,**R)
