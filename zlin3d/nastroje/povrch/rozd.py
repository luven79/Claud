# rozd.py sv/X : bloky, kde se tráva/zpevněno v modelu liší od ortofota (jen osluněné, bez stromů)
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
from svrl import *
from chst0 import dsm
import os
M_=Mapa(sys.argv[1]);TE=[k+1 for k,l in enumerate(M_.L) if l[4]=='TERÉN'];Z='/home/user/Claud/zlin3d/';out=[]
G0=np.load('t5/G0.npy',mmap_mode='r')
def ukol(q):
    zap,n,i,j=q;out=[];X0=-7250 if zap else -3500;F=np.asarray(Image.open(Z+('zlin_zapad_povrch.png' if zap else 'zlin_povrch.png')).crop((n*625,j*625,n*625+625,j*625+625)));f=('mal/' if zap else '')+f'ort/{i}_{j}.jpg'
    if not os.path.exists(f):return []
    O=np.asarray(Image.open(f).convert('RGB')).astype('f4');x0,z0=X0+n*1250,-6800+j*1250;c=lambda a:a.reshape(625,4,625,4).mean((1,3))
    r,g,b=[c(O[...,k]) for k in range(3)];s=r+g+b;e=(2*g-r-b)/(s+12);e3=nd.uniform_filter(e,3);t=F
    h=(t>=1)&(t<=3);gr=(t>=4)&(t<=9);A=h&(e3>.035)&(s>190);B=gr&(e3<.004)&(s>330);y_,x_=np.nonzero(A|B);T=np.zeros((625,625),bool);T[y_,x_]=np.isin(M_.body(x0+1+2.*x_,z0+1+2.*y_),TE)
    for ty,m in((0,A&T),(1,B&T)):
        m=nd.binary_opening(m,np.ones((2,2)));L,k=nd.label(m)
        if not k:continue
        a=nd.sum(m,L,range(1,k+1));sl=nd.find_objects(L)
        for v in np.flatnonzero(a>=10):
            y_,x_=np.nonzero(L[sl[v]]==v+1);y_+=sl[v][0].start;x_+=sl[v][1].start;p=len(x_)//2;w=np.argmin((x_-x_.mean())**2+(y_-y_.mean())**2)
            out.append([ty,int(a[v])*4,float(x0+2*x_.mean()+1),float(z0+2*y_.mean()+1)]+[float(q) for k in(w,p//2,p,p+p//2) for q in(x0+1+2.*x_[k],z0+1+2.*y_[k])])
    return out
from multiprocessing import Pool
with Pool(4) as P:out=sum(P.map(ukol,[(0,n,n,j) for n in range(6) for j in range(8)]+[(1,n,n-3,j) for n in range(3) for j in range(8)],1),[])
q=np.array(out);X,Y=q[:,4::2],q[:,5::2];sh=X.shape;o=np.lexsort((X.ravel()//250,Y.ravel()//250));hh=np.empty(X.size);hh[o]=dsm(X.ravel()[o],Y.ravel()[o]);G=np.asarray(G0);hh=np.median(hh.reshape(sh)-nd.map_coordinates(G,[(Y+6800)/2-.5,(X+7250)/2-.5],order=1),1)
out=[o[:4]+[round(float(h),1)] for o,h in zip(out,hh) if h<1.2]
out.sort(key=lambda v:-v[1]);json.dump(out,open('rozd.json','w'));
for ty in(0,1):q=[o for o in out if o[0]==ty];print(('beton má být tráva','tráva má být zpevněno')[ty],len(q),'míst',sum(o[1] for o in q),'m2',[(round(o[2]),round(o[3]),o[1]) for o in q[:15]])
