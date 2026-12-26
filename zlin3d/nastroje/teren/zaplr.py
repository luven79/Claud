# zaplr.py [zapis] : ruční záplaty 1 m proti laserovému profilu cest; [-570,-310] roh u podchodu srovná na laser
import re,json,sys,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
t=open('r55.html').read();i=t.index('const GPS=[');V=[tuple(map(int,m)) for m in re.findall(r'\{x0:(-?\d+),z0:(-?\d+),x1:(-?\d+),z1:(-?\d+),u:(\d+),v:(\d+)',t[i:i+6000])]
I=np.array(Image.open('zaloha64/vysky0.png').convert('RGB')).astype(int);GM=1001;p={k:v for k,v in np.load('pas.npz').items()};G=np.load('t5/Gz.npy')
for x0,z0,x1,z1,u,v in V:
    b=I[GM+v:GM+v+z1-z0+1,u:u+x1-x0+1];h=(b[...,0]*256+b[...,1]-32768)/100.;X,Z=np.meshgrid(np.arange(x0,x1+1.),np.arange(z0,z1+1.))
    m=(p['X']>x0)&(p['X']<x1)&(p['Z']>z0)&(p['Z']<z1);q=nd.map_coordinates(h,[p['Z'][m]-z0,p['X'][m]-x0],order=1);e=q-p['Y'][m];J=p['I'][m];o=[]
    for r in np.unique(J):
        k=J==r
        if (abs(e[k])>.4).mean()>.1 and k.sum()>20:o.append((int(r),int(k.sum()),round(float(np.median(e[k])),2),round(float((abs(e[k])>.4).mean()),2),int(p['X'][m][k].mean()),int(p['Z'][m][k].mean())))
    print((x0,z0),o)
    # okraj záplaty proti laseru
    E=[(x,z) for x in range(x0,x1+1) for z in(z0,z1)]+[(x,z) for z in range(z0,z1+1) for x in(x0,x1)];f=[(h[z-z0,x-x0]-G[int((z+6800)/2-.01),int((x+7250)/2)],x,z) for x,z in E];w=[(round(float(a),1),x,z) for a,x,z in f if abs(a)>.6];print('   okraj >.6:',len(w),'z',len(f),w[::max(1,len(w)//8)])
    if (x0,z0)==(-570,-310) and 'zapis' in sys.argv:
        k=(p['I']==2968)&(p['Z']>-318)&(p['Z']<-296);T=cKDTree(np.c_[p['X'][k],p['Z'][k]]);Y=p['Y'][k];s=(Z<-298)&(X<-538);d,n=T.query(np.c_[X.ravel(),Z.ravel()],k=8);c=np.exp(-(d/1.2)**2)+1e-9;y=((Y[n]*c).sum(1)/c.sum(1)).reshape(h.shape);d0=d[:,0].reshape(h.shape)
        l=nd.map_coordinates(G,[(Z+6800)/2-.5,(X+7250)/2-.5],order=1);tz=np.clip((-299-Z)/8,0,1)   # k jihu plynule do záplaty
        y=np.where(d0<1.,y,l*np.clip((d0-1)/2,0,1)+y*(1-np.clip((d0-1)/2,0,1)));f=tz*np.clip((9-d0)/4,0,1)*np.clip((-540-X)/3,0,1);nn=h+(y-h)*f;print('   změna',int((f>.05).sum()),'uzlů, max',abs((y-h)*f).max().round(2));q=np.round(nn*100).astype(int)+32768;b[...,0]=q>>8;b[...,1]=q&255
if 'zapis' in sys.argv:Image.fromarray(I.astype('u1')).save('t5/vysky0.png');print('zapsáno')
