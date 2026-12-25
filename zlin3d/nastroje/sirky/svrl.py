import numpy as np,json,sys,functools
from PIL import Image
N=2048;PX=.2
class Mapa:
    def __init__(s,d):s.d=d;s.L=json.load(open(d+'/L.json'));s.t=functools.lru_cache(60)(s._t)
    def _t(s,i,j):
        if not(0<=i<28 and 0<=j<25):return np.zeros((N,N),'u2')
        a=np.asarray(Image.open(f'{s.d}/{i}_{j}.png').convert('RGB'));return np.where(a[...,2]==255,a[...,0].astype('u2')+(a[...,1].astype('u2')<<8),0)
    def body(s,x,z):
        u=np.floor((np.asarray(x)+7260)/PX).astype(int);v=np.floor((np.asarray(z)+6800)/PX).astype(int);o=np.zeros(len(u),'u2');k=(v//N)*1000+u//N
        for q in np.unique(k):m=k==q;o[m]=s.t(q%1000,q//1000)[v[m]%N,u[m]%N]
        return o
    def vyrez(s,x,z,h):
        g=np.arange(-h,h,PX);X,Z=np.meshgrid(x+g,z+g);return s.body(X.ravel(),Z.ravel()).reshape(X.shape)
