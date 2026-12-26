"""Schod v upraveném terénu (předmostí, násypy z DSM) těsně u pěšiny, která leží na laseru: laser platí do 3,5 m od pěšiny, schod se odsune za ni. Gz.npy -> Gz.npy"""
import numpy as np
from scipy import ndimage as nd
S='t5/';A=np.load(S+'G0.npy').astype('f8');B=np.load(S+'Gz.npy').astype('f8');D=B-A;h,w=A.shape
p={k:v for k,v in np.load('pas_ref.npz').items()};j=np.clip(((p['Z']+6800)/2).astype(int),0,h-1);i=np.clip(((p['X']+7250)/2).astype(int),0,w-1);Y,K=p['Y'],p['K']
sp=lambda G:nd.map_coordinates(G,[(p['Z']+6800)/2-.5,(p['X']+7250)/2-.5],order=1,mode='nearest')
a,b=abs(sp(A)-Y),abs(sp(B)-Y);sk=(nd.maximum_filter(B,3)-nd.minimum_filter(B,3))-(nd.maximum_filter(A,3)-nd.minimum_filter(A,3));mx=nd.maximum_filter(sk,5)[j,i]
na=(K<=2)&(a<.45)&(b<a+.6)&(mx>1.1);C=np.ones(A.shape,bool);C[j[na],i[na]]=0
# silnice a cesty, které leží na upraveném terénu, zůstanou
nb=(b<.4)&(a>.9);U=np.zeros(A.shape,bool);U[j[nb],i[nb]]=1;U=nd.binary_dilation(U,iterations=1)
d=nd.distance_transform_edt(C)*2;q=np.clip((6-d)/2.5,0,1)*(abs(D)>.25)*~U;N=B-D*q;z=abs(N-B)>.5
L,k=nd.label(nd.binary_dilation(z,iterations=3));s=nd.sum(z,L,np.arange(1,k+1));cm=nd.center_of_mass(z,L,np.arange(1,k+1));o=np.argsort(-s)
print('vráceno k laseru m2',z.sum()*4,'míst',k,[(int(s[t]*4),round(cm[t][1]*2-7249),round(cm[t][0]*2-6799)) for t in o[:30]]);np.save(S+'Gz.npy',N.astype('f4'))
