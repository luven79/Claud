import numpy as np,json
from scipy import ndimage as nd
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';W0,Z0=-7250,-6800
q=np.load(S+'t5/zem.npz');zem=q['zem'];M=q['M'];Y=np.load(S+'t5/Y1.npy');G=np.load(S+'t5/G0.npy').astype('f4');G1=nd.uniform_filter(np.kron(G,np.ones((2,2),'f4')),3);Dd=Y-G1
A=np.array(Image.open(Z+'zlin_povrch.png'));B=np.array(Image.open(Z+'zlin_zapad_povrch.png'));print(A.shape,B.shape,np.unique(A)[:9],np.unique(B)[:9])
P=np.zeros((5000,5625),'u1');P[:A.shape[0],1875:1875+A.shape[1]]=A[:5000];P[:B.shape[0],:1875]=B[:5000,-1875:] if B.ndim==2 else B[:5000,-1875:,0]
pv=np.kron(P==1,np.ones((2,2),bool));pv=nd.binary_dilation(pv,iterations=2)
nr=nd.distance_transform_edt(M!=1)<25
from collections import OrderedDict
OUT=np.zeros(zem.shape,bool)
for nm,m in(('výš',zem&(Dd>.3)&pv&nr),('níž',(M==0)&(Dd<-.35)&pv&nr)):
    m=nd.binary_opening(m,iterations=2);l,k=nd.label(m);a=np.bincount(l.ravel());a[0]=0;keep=np.flatnonzero(a>=50);print(nm,len(keep),a[keep].sum());OUT|=np.isin(l,keep)
    o=nd.find_objects(l);R=[]
    for j in keep[np.argsort(-a[keep])][:45]:s_=o[j-1];R.append((int((s_[1].start+s_[1].stop)/2+W0),int((s_[0].start+s_[0].stop)/2+Z0),int(a[j]),round(float(np.median(Dd[s_][l[s_]==j])),2)))
    print(R)
np.save(S+'t5/opr.npy',OUT)
