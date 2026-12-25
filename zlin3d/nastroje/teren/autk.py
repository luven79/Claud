import numpy as np,json,sys
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
A=np.load(S+'auts_sl.npy');x,z,sl=A[:,0],A[:,1],A[:,3];j=((z+6800)//2).astype(int);i=((x+7250)//2).astype(int)
zo=np.load(S+'t5/zona.npy');T=~np.isnan(np.load(S+'pasT.npy'));P=np.zeros((5000,5625),'u1');P[:,1875:]=np.array(Image.open(Z+'zlin_povrch.png'));P[:,:1875]=np.array(Image.open(Z+'zlin_zapad_povrch.png'))
G=np.load(S+'t5/Gz.npy');gy,gx=np.gradient(G,2.);g=np.hypot(gx,gy)[j,i]
for t in(.1,.15):
    m=sl>t;print('sklon >',t,m.sum(),'| v zóně',(m&zo[j,i]).sum(),'na cestě',(m&~zo[j,i]&T[j,i]).sum(),'jinde',(m&~zo[j,i]&~T[j,i]).sum(),'| cíl sám >'+str(t),(m&(g>t)).sum(),'povrch',np.unique(P[j,i][m],return_counts=True))
m=(sl>.15);k=np.flatnonzero(m);r=np.random.RandomState(1).permutation(k)[:24]
print([(int(x[q]),int(z[q]),round(sl[q],2),round(float(g[q]),2),'z' if zo[j[q],i[q]] else 'c' if T[j[q],i[q]] else '-') for q in r])
