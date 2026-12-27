"""Je proužek trávy na ortofotu opravdu zelený? Průměr po ~10 m podél ulice; šedé → zpevněný povrch v mapě."""
import numpy as np,json,sys,os
from PIL import Image,ImageDraw
from multiprocessing import Pool
import autg_f as g
S=np.load('pasky.npy');S=S[(S[:,7]>=4)&(S[:,7]<=10)&(S[:,0]>-3450)]
def f(q):
    x,z,n,_,_,nx,nz=q[:7]
    try:t=np.asarray(g.vyr(x,z,2,40),'f4')
    except Exception:return[np.nan]*2
    o=np.linspace(-max(n/2-.1,.1),max(n/2-.1,.1),5);tt=np.linspace(-1,1,9);O,T=np.meshgrid(o,tt);X=nx*O-nz*T;Z=nz*O+nx*T
    p=t[np.clip(((Z+2)*10).astype(int),0,39),np.clip(((X+2)*10).astype(int),0,39)].reshape(-1,3);s=p.sum(1);return[np.median((2*p[:,1]-p[:,0]-p[:,2])/(s+1)),np.median(s)/3]
if __name__=='__main__':
    with Pool(4) as P:V=np.array(P.map(f,S,chunksize=100))
    from scipy.spatial import cKDTree
    T=cKDTree(S[:,:2]);v=np.array([np.nanmedian(V[[j for j in J if S[j,3]==S[i,3] and abs(S[j,5:7]@S[i,5:7])>.8],0]) for i,J in enumerate(T.query_ball_point(S[:,:2],6))])
    print(np.isnan(V[:,0]).sum(),np.nanpercentile(v,[5,25,50,75,95]).round(3));np.save('pasky2.npy',np.c_[S,V,v])
