"""Zářezy ramp do podzemí u Kongresového centra: terén kolem nich podle okolí (zářez sám se kreslí zvlášť)."""
import numpy as np
S='t5/';G=np.load(S+'Gz_predr.npy');X=np.arange(5625)*2-7250+1.;Z=np.arange(5000)*2-6800+1.
def blok(x0,x1,z0,z1,f):
    i=np.flatnonzero((X>x0)&(X<x1));j=np.flatnonzero((Z>z0)&(Z<z1));x,z=np.meshgrid(X[i],Z[j]);v=f(x,z);k=np.isfinite(v);w=G[np.ix_(j,i)];w[k]=v[k];G[np.ix_(j,i)]=w
def r1(x,z):   # pás rampy −219..−201,6 ± 2 m
    zs=375.2+(x+218)*4.8/16.4;q=(x>-219.5)&(x<-199.6)&(z>zs-2)&(z<zs+5.6);return np.where(q,np.interp(x,[-219.5,-213,-207,-203,-199],[6.7,7.35,8.05,8.55,8.65]),np.nan)
blok(-222,-198,370,390,r1)
blok(-153.6,-149,320,336,lambda x,z:np.full(x.shape,4.45));blok(-142,-138.4,320,340.5,lambda x,z:np.interp(z,[320,330,340],[4.4,5.1,5.8]))
blok(-153.5,-139,340.5,346,lambda x,z:np.full(x.shape,8.68))
i=np.flatnonzero((X>585)&(X<623));j=lambda z:int((z+6800)/2);G[j(-1291),i]=G[j(-1289),i]=G[j(-1286.9),i]   # pata zdi garáží na Podlesí: laser po 2 m zeď rozmazal
# jámy z extrapolace proložené plochy (Malenovice u mostu −5204,1470: 15 m): víc než 2,5 m pod laserem a pod vším v okolí 14 m -> laser
from scipy import ndimage as nd
A=np.load(S+'G0.npy').astype(G.dtype);D=G-A;j=(D<-2.5)&(G<nd.minimum_filter(A,15)-.5);l,n=nd.label(D<-.6);k=np.isin(l,np.unique(l[j])[np.unique(l[j])>0]);cm=nd.center_of_mass(k,l,np.unique(l[k]));print('jámy vrácené na laser',[(round(b*2-7249),round(a*2-6799)) for a,b in cm],k.sum()*4,'m2');G[k]=A[k]
np.save(S+'Gz.npy',G);print('hotovo')
