# auta, která v modelu stojí na chodníku / obrubníku / trávě: seznam pro kontrolu na ortofotu
import json,sys,numpy as np
from svrl import *
M=Mapa(sys.argv[1]);Z='/home/user/Claud/zlin3d/'
def mat(col,po):return [k+1 for k,l in enumerate(M.L) if l[3]==po and l[6] and l[6][2] and all(abs(a-b)<400 for a,b in zip(l[6][2],col))]
SW=mat([41310,39780,37230],-4)+mat([162,156,146],-2)+mat([48195,46410,43350],-4);CU=mat([179,176,168],0);TE=[k+1 for k,l in enumerate(M.L) if l[4]=='TERÉN']
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);t=np.radians(A[:,2]);c,s=np.cos(t),np.sin(t);x,z=A[:,0]/10,A[:,1]/10;ok=(x>-7240)&(x<3990)&(z>-6790)&(z<3190)
G=[(u,v) for u in(-1.8,-.9,0,.9,1.8) for v in(-.7,0,.7)];m=len(G);id_=np.flatnonzero(ok)
X=np.concatenate([x[id_]+c[id_]*u-s[id_]*v for u,v in G]);Q=np.concatenate([z[id_]+s[id_]*u+c[id_]*v for u,v in G]);W=np.tile(id_,m);o=np.lexsort(((X+7260)//400,(Q+6800)//400))
O=np.concatenate([M.body(X[o[k:k+4000]],Q[o[k:k+4000]]) for k in range(0,len(o),4000)]);W=W[o]
n2=np.bincount(W[np.isin(O,SW)],minlength=len(A))/m;n3=np.bincount(W[np.isin(O,CU)],minlength=len(A))/m;n4=np.bincount(W[np.isin(O,TE)],minlength=len(A))/m
for th in(.1,.2,.35,.5,.7):print(th,(n2>th).sum())
print('obrubník',(n3>.05).sum(),'obojí',((n2>.2)|(n3>.1)).sum());np.save('autch.npy',np.c_[x,z,A[:,2:],n2,n3,n4])
import collections;k=(n2>.3);print(collections.Counter(A[k,3].astype(int)),collections.Counter(A[:,3].astype(int)))
