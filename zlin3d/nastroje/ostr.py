# falešné ostrůvky trávy a hlíny v asfaltu (auta, autobusy, palety na ortofotu): uvnitř zpevněné plochy a bez skutečné zeleně -> asfalt
import numpy as np;from PIL import Image
from scipy import ndimage as N
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
im=Image.open(Z+'zlin_povrch.png');P=np.array(im).copy();O=np.load(S+'o2m.npy').astype(int)[:5000,:3750];H=np.load(S+'h2m.npy')[:5000,:3750]
g=2*O[...,1]-O[...,0]-O[...,2];rb=O[...,0]-O[...,2]
nz=(P!=1);tot=0;out=P.copy();res=[]
for nm,cls in(('zelen',P>=4),('puda',(P==2)|(P==3)),('vse',nz)):
    lb,n=N.label(cls);sz=np.bincount(lb.ravel(),minlength=n+1);sl=N.find_objects(lb);idx=np.arange(1,n+1)
    BR=N.mean(O.sum(2)/3,lb,idx);G=N.mean(g,lb,idx);R=N.mean(rb,lb,idx);gf=N.mean((g>14).astype(float),lb,idx);hm=N.mean(((H>.8)&(H<4.5)).astype(float),lb,idx)
    big=[k for k in idx if 4<=sz[k]<=300]
    for k in big:
        a=sl[k-1];a=(slice(max(0,a[0].start-2),a[0].stop+2),slice(max(0,a[1].start-2),a[1].stop+2));m=lb[a]==k;r=N.binary_dilation(m,iterations=2)&~m;c=P[a][r]
        if not len(c) or (c==1).mean()<.8:continue
        ok=(G[k-1]<9 and gf[k-1]<.3) if nm!='puda' else (R[k-1]<20 or hm[k-1]>.45)
        if nm=='vse':ok=G[k-1]<9 and gf[k-1]<.25 and (R[k-1]<20 or hm[k-1]>.45)
        if BR[k-1]<58 and nm!='puda' and sz[k]*4<1100:ok=False
        if ok:out[a][m]=1;tot+=sz[k];res.append((nm,int(sz[k])*4,a[1].start*2-3500,a[0].start*2-6800,round(float(G[k-1])),round(float(R[k-1])),round(float(hm[k-1]),2)))
print(len(res),'ostrůvků',(out!=P).sum()*4,'m2');res.sort(key=lambda e:-e[1]);print(res[:40])
q=Image.fromarray(out);q.putpalette(im.getpalette());q.save(S+'povrch_o.png',optimize=True)
import json,random
random.seed(4);lb,n=N.label(out!=P);sz=np.bincount(lb.ravel());c=N.center_of_mass(out!=P,lb,range(1,n+1));a=[(int(sz[k+1]*4),round(c[k][1]*2-3500),round(c[k][0]*2-6800)) for k in range(n)]
a.sort(reverse=True);b=a[:50]+random.sample(a[50:],60);json.dump([[max(s*1.5,220),x,z,s] for s,x,z in b],open(S+'okl.json','w'))
