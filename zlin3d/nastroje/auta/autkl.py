# klasifikátor auto / není auto z výřezu ortofota otočeného podle auta
import numpy as np,json,math,re
from multiprocessing import Pool
from scipy import ndimage as nd
import autg_f as g
A0=np.array(json.load(open('zaloha67/zlin_auta.json'))['a'],float).reshape(-1,4)
v3=np.load('autvs3.npy')
def pr(r):
    x,z,a=r;R=5.2;k=8;im=np.asarray(g.vyr(x,z,R,int(2*R*k)),'f4');t=math.radians(a);c,s=math.cos(t),math.sin(t)
    U,V=np.meshgrid(np.linspace(-3.2,3.2,33),np.linspace(-1.9,1.9,20));X=(R+c*U-s*V)*k;Y=(R+s*U+c*V)*k
    p=np.stack([nd.map_coordinates(im[...,q],[Y,X],order=1,mode='nearest') for q in range(3)],-1);p=np.log(p+10)
    m=p.mean((0,1));sd=p.std()+.05;q=(p-m)/sd;L=q.mean(-1);gx,gy=np.gradient(L)
    mg=np.hypot(gx,gy);th=np.arctan2(gx,gy)%np.pi;h=[]
    for i in range(5):
        for j in range(8):
            e=mg[i*4:i*4+4,j*4:j*4+4];o=(th[i*4:i*4+4,j*4:j*4+4]/np.pi*6).astype(int)%6;h+=[e[o==w].sum() for w in range(6)]
    f=L[::2,::3].ravel();C=(p-p.mean(-1,keepdims=True))[::4,::5].reshape(-1);y=np.abs(L-L[::-1]).mean()
    return np.r_[h,f*.6,C*6,m-4,sd*2,y,np.abs(L-L[:,::-1]).mean()].astype('f4')
def vse(q):
    with Pool(4) as p:return np.array(p.map(pr,q,chunksize=100))
