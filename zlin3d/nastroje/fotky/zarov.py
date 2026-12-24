import json,numpy as np,sys
from PIL import Image
from multiprocessing import Pool
P='/tmp/claude-0/s/296628641854/scratchpad/'
L=json.load(open(P+'foto/seznam.json'))
KX=111320*np.cos(np.radians(49.2263));KY=110540
# seznam má X,Z v hrubém převodu -> zpět na stupně -> souřadnice modelu
def mod(X,Z):lon=X/72700+17.6673;lat=-Z/111200+49.2266;return (lon-17.6670)*KX,-(lat-49.2263)*KY
G=np.load(P+'dmr2.npy',mmap_mode='r')
def dsmwin(x,z,r=130):
    x0=int(round(x))-r;z0=int(round(z))-r;o=np.full((2*r,2*r),-9999.,np.float32)
    for i in range((x0+3500)//1250,(x0+2*r-1+3500)//1250+1):
        for j in range((z0+6800)//1250,(z0+2*r-1+6800)//1250+1):
            try:T=np.load(P+f'dsm/{i}_{j}.npy',mmap_mode='r')
            except Exception:continue
            X0=i*1250-3500;Z0=j*1250-6800;a=max(x0,X0);b=min(x0+2*r,X0+T.shape[1]);c=max(z0,Z0);d=min(z0+2*r,Z0+T.shape[0])
            if a<b and c<d:o[c-z0:d-z0,a-x0:b-x0]=T[c-Z0:d-Z0,a-X0:b-X0]/100
    return o,x0,z0
AZ=np.radians(np.arange(0,360,.75));N=len(AZ);RR=np.concatenate([np.arange(5,40,1.),np.arange(40,125,2.5)])
def horiz(o,x0,z0,x,z,y):
    X=np.clip((x+np.sin(AZ)[:,None]*RR-x0-.75).astype(int),0,o.shape[1]-1);Z=np.clip((z-np.cos(AZ)[:,None]*RR-z0+.35).astype(int),0,o.shape[0]-1)
    return np.degrees(np.arctan2(o[Z,X]-y,RR)).max(1)
def sky(im):
    a=np.asarray(im.resize((N,512)),float);l=a@[.3,.59,.11];b=a[...,2]-a[...,0]
    up=l[:256];ok=(up>105)&(b[:256]>-14)|(b[:256]>28)&(up>60)
    h=np.zeros(N)
    for c in range(N):
        run=0;e=255
        for r in range(40,256):
            run=0 if ok[r,c] else run+1
            if run>=4:e=r-3;break
        h[c]=90-(e+.5)*180/512
    s=np.stack([np.roll(h,k) for k in range(-1,2)]);return np.median(s,0)
def one(t):
    k,dt,X,Z,az,i=t
    if az is None or k<=10:return None
    x,z=mod(X,Z);im=Image.open(P+f'foto/p/{k:03d}.jpg').convert('RGB')
    if im.width!=2*im.height:return None
    h=sky(im);o,x0,z0=dsmwin(x,z)
    if (o<-9000).mean()>.4:return None
    best=[]
    ar=np.radians(az)
    def cost(sl,la,gy):
        dx=np.sin(ar)*sl+np.cos(ar)*la;dz=-np.cos(ar)*sl+np.sin(ar)*la
        y=np.median(o[int(z+dz-z0)-1:int(z+dz-z0)+2,int(x+dx-x0)-1:int(x+dx-x0)+2])+gy;H=horiz(o,x0,z0,x+dx,z+dz,y);r=[]
        for da in np.arange(-4.5,4.6,.75):
            # sloupec fotky c -> azimut az+da+(c/N-.5)*360
            q=np.roll(h,int(round((az+da-180)/.75)));m=np.maximum(H,2.5)-np.maximum(q,2.5);r.append((np.minimum(np.abs(m),5).mean()+abs(da)*.02+abs(la)*.02,da))
        return min(r)+(sl,la,gy,dx,dz)
    c=[cost(a,b,2.1) for a in np.arange(-20,-7,1.5) for b in range(-5,6,2)];b=min(c);c0=cost(0,0,2.1)
    c=[cost(b[2]+dx,b[3]+dz,g) for dx in(-1,-.5,0,.5,1) for dz in (-1,-.5,0,.5,1) for g in(1.6,2.1,2.6)];b=min(c+[b])
    return k,round(x+b[5],2),round(z+b[6],2),b[4],(az+b[1])%360,round(b[0],2),round(c0[0],2),b[1],b[2],b[3]
if __name__=='__main__':
    with Pool(4) as p:R=[r for r in p.imap_unordered(one,L,4) if r]
    R=[tuple(float(v) if i else int(v) for i,v in enumerate(r)) for r in R];R.sort();json.dump(R,open(P+'foto/zarov.json','w'));print(len(R),'odchylka před/po',np.median([r[6] for r in R]),np.median([r[5] for r in R]))
    for r in R[::14]:print(r[0],[round(float(v),2) for v in r[3:]])
