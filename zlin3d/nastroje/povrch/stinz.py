"""Zelené skvrny ve stínu domu, které přiléhají k asfaltu a nejsou strom: tráva, nebo asfalt? (stínový model stmu, jen u asfaltu) -> stinz.npz + náhled"""
import json,sys,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from multiprocessing import Pool
Z='/home/user/Claud/zlin3d/';MU,SD,WT=(np.array(v,'f4') for v in json.load(open('stmu.json')))
F=np.concatenate([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))],1)
def uk(a):
    zap,n,i,j=a;f=('mal/' if zap else '')+f'ort/{i}_{j}.jpg';o=(0 if zap else 1875)+n*625
    if not os.path.exists(f):return a,None
    t=F[j*625:j*625+625,o:o+625];gr=(t>=4)&(t<=10)
    O=np.asarray(Image.open(f).convert('RGB')).astype('f4');O5=nd.uniform_filter(O,(5,5,1));q=np.maximum(O5.sum(2),1);v=np.sqrt(np.maximum(nd.uniform_filter(O.sum(2)**2,5)-nd.uniform_filter(O.sum(2),5)**2,0))
    Q=(np.stack([(O5[...,1]-O5[...,2])/q,(O5[...,1]-O5[...,0])/q,(O5[...,0]-O5[...,2])/q,q/170,v/q],-1)-MU)/SD;pr=1/(1+np.exp(-(Q@WT[:5]+(Q*Q)@WT[5:10]+WT[10])))
    c=lambda a:a.reshape(625,4,625,4).mean((1,3));return a,(c(pr).astype('f4'),c(q).astype('f4'))
if __name__=='__main__':
    from chst0 import dsm
    PR=np.ones((5000,5625),'f4');S=np.full((5000,5625),600,'f4')
    with Pool(4) as P:
        for (zap,n,i,j),r in P.imap_unordered(uk,[(0,n,n,j) for n in range(6) for j in range(8)]+[(1,n,n-3,j) for n in range(3) for j in range(8)]):
            if r is None:continue
            o=(0 if zap else 1875)+n*625;PR[j*625:j*625+625,o:o+625]=r[0];S[j*625:j*625+625,o:o+625]=r[1]
    np.savez_compressed('stinz.npz',p=PR,s=S)
    A=F==11;gr=(F>=4)&(F<=10);m=gr&(S<190)&(PR<.35)&nd.binary_dilation(A,iterations=5);m=nd.binary_opening(m,np.ones((2,2)));y,x=np.nonzero(m)
    G=np.load('t5/G0.npy',mmap_mode='r');X=x*2-7250+1.;Y=y*2-6800+1.;o=np.lexsort((X//250,Y//250));h=np.empty(len(X));h[o]=dsm(X[o],Y[o]);h-=nd.map_coordinates(np.asarray(G),[(Y+6800)/2-.5,(X+7250)/2-.5],order=1);k=h<.8;m[y[~k],x[~k]]=False
    L,n=nd.label(m);a=nd.sum(m,L,range(1,n+1));ok=np.flatnonzero(a>=4)+1;m=np.isin(L,ok);np.save('stinm.npy',m);print('skvrn',len(ok),'m2',int(m.sum()*4))
