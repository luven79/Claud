"""Ruční záplaty 1 m (GPS v index.html): pás u okraje podle laseru a sloučené plochy cest (dřív se dopočítával ze sítě 10 m a skákal až o 3 m), cesty uvnitř hladké. Vždy ze zálohy zaloha66/vysky0.png."""
import re,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
t=open('r55.html').read();i=t.index('const GPS=[');V=[tuple(map(int,m)) for m in re.findall(r'\{x0:(-?\d+),z0:(-?\d+),x1:(-?\d+),z1:(-?\d+),u:(\d+),v:(\d+)',t[i:i+6000])]
I=np.array(Image.open('zaloha66/vysky0.png').convert('RGB')).astype(int);GM=1001;G=np.load('t5/G0.npy',mmap_mode='r');F=np.load('t5/F.npy',mmap_mode='r');J={(a[0],a[1]):a[4] for a in json.loads(json.loads(open('zap.txt').read().strip()[5:]))};B={(a[0],a[1]):a[4] for a in json.loads(json.loads(open('t.outB').read().strip()[5:]))}
for x0,z0,x1,z1,u,v in V:
    if x1-x0>150:continue
    b=I[GM+v:GM+v+z1-z0+1,u:u+x1-x0+1];h=(b[...,0]*256+b[...,1]-32768)/100.;X,Z=np.meshgrid(np.arange(x0,x1+1.),np.arange(z0,z1+1.));A=slice((x0+7250)//2-5,(x1+7250)//2+6);K=slice((z0+6800)//2-5,(z1+6800)//2+6);g=nd.map_coordinates(np.asarray(G[K,A],float),[(Z+6800)/2-.5-K.start,(X+7250)/2-.5-A.start],order=1)
    f=np.stack([np.asarray(F[z0+6800+a:z1+6801+a,x0+7260+c:x1+7261+c],float) for a in(-1,0) for c in(-1,0)]);n=(~np.isnan(f)).sum(0);fm=np.where(n>=3,np.nansum(f,0)/np.maximum(n,1),np.nan)
    ed=np.minimum.reduce([X-x0,x1-X,Z-z0,z1-Z]);zed=nd.binary_dilation((abs(h-g)>.45)&(ed>7),iterations=3)
    c=nd.gaussian_filter((~np.isnan(fm)&(abs(fm-g)<.5)).astype(float),1.2);dF=nd.gaussian_filter(np.where(np.isnan(fm)|(abs(fm-g)>=.5),0,fm-g),1.2)/np.maximum(c,1e-3);S=g+np.where(~np.isnan(fm)&(abs(fm-g)<.5),fm-g,dF*np.clip(c*1.6,0,1))
    # okraj: hodnota, jakou má sousední terén venku
    e=np.zeros(h.shape);w=np.zeros(h.shape);o=np.array(B[x0,z0],float)
    E=np.full(h.shape,np.nan)
    for x,z,_,y in o:E[int(z-z0),int(x-x0)]=y/100-S[int(z-z0),int(x-x0)]
    idx=nd.distance_transform_edt(np.isnan(E),return_distances=False,return_indices=True);S2=S+E[idx[0],idx[1]]*np.clip(1-ed/5,0,1)
    k=np.clip((8-ed)/3,0,1);k=np.where(zed,np.clip((3-ed)/2,0,1),k);inn=np.where(~np.isnan(fm)&(abs(fm-h)<.4)&~zed,1.,0);inn=nd.gaussian_filter(inn,.8);q=h+(S-h)*np.where(abs(S-h)<.45,inn,0);nw=q*(1-k)+S2*k
    print((x0,z0),'změna >.1 m',(abs(nw-h)>.1).mean().round(3),'max',abs(nw-h).max().round(2),'uvnitř max',abs(nw-h)[ed>8].max().round(2));r=np.round(nw*100).astype(int)+32768;b[...,0]=r>>8;b[...,1]=r&255
Image.fromarray(I.astype('u1')).save('t5/vysky0.png')
