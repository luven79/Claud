"""Kde cestu křiví hrubší soused nebo nestačí síť po 2 m: seznam buněk k zjemnění (lad.npz -> sikme66.npy pro 2 m, sik10.npy pro 1 m)."""
import numpy as np
q=np.load('lad.npz');x,z,r,s,vz,v0,c=[q[k] for k in('x','z','r','s','vz','v0','c')];c=c.astype(bool)
GN=1127;ce=lambda a,b:((b+6800)//10).astype(int)*GN+((a+7260)//10).astype(int);RIV=np.load('t5/riv.npy')
P=np.load('t5/hn.npz')['P'];pt=P[:-1,:-1] if P.shape[1]==GN+1 else P;print(P.shape)
e=np.abs(r);F={}
def add(n,w,d):np.add.at(d,n,w)
a2=np.zeros(1100*GN);a1=np.zeros(1100*GN)
m=c&(e>.045)&(s>2);add(ce(x[m],z[m]),np.minimum(e[m],.4),a2)
m=c&(e>.045)&(vz>.3)
for dx,dz in((1.2,0),(-1.2,0),(0,1.2),(0,-1.2)):
    n=ce(x[m]+dx*2,z[m]+dz*2);o=n!=ce(x[m],z[m]);pp=P[n//GN,n%GN];h=o&((pp==0)|(pp==2));add(n[h],np.minimum(e[m][h],.4),a2)
m=c&(e>.06)&(s==2);add(ce(x[m],z[m]),np.minimum(e[m],.4),a1)
n2=np.flatnonzero(a2>.3);n2=n2[~RIV[np.minimum(n2//GN,999),np.minimum(n2%GN,1125)]];n1=np.argsort(-a1)[:1800];n1=n1[a1[n1]>.8];n1=n1[~RIV[np.minimum(n1//GN,999),np.minimum(n1%GN,1125)]]
print('2 m',len(n2),'1 m kandidátů',(a1>.8).sum(),len(n1))
np.save('sikme66.npy',np.c_[n2%GN*10-7255.,n2//GN*10-6795.]);o=np.load('sik10.npy');np.save('sik10.npy',np.unique(np.vstack([o,np.c_[n1%GN,n1//GN]]),axis=0));print(len(np.load('sik10.npy')))
# buňky těsně u ručních záplat se nezjemňují (okraj záplaty je srovnaný s jejich dnešní podobou)
B=[(-570,-310,-460,-180),(-440,-50,-370,70),(-530,260,-400,340),(-670,110,-610,180),(-590,-880,-550,-810),(570,-1310,640,-1270),(560,-1420,620,-1380),(-700,-1110,-650,-1040)]
s=np.load('sikme66.npy');k=np.ones(len(s),bool)
for a,b,c_,d in B:k&=~((s[:,0]>a-12)&(s[:,0]<c_+12)&(s[:,1]>b-12)&(s[:,1]<d+12))
np.save('sikme66.npy',s[k])
