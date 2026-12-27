"""Povrch pod novými auty: kde stojí podle modelu na zeleni a ortofoto kolem auta zelené není, dostane mapa povrchů zpevněnou plochu."""
import json,sys,numpy as np
from PIL import Image
import arch
Z='/home/user/Claud/zlin3d/';B='zaloha69/';a=np.load('a69n.npy');P0=np.array(Image.open(B+'zlin_povrch.png'));P1=np.array(Image.open(B+'zlin_zapad_povrch.png'));print(P0.shape,P1.shape,P0.dtype)
def ix(x,z):i=np.clip(((z+6800)/2).astype(int),0,4999);w=x<-3500;return w,i,np.where(w,np.clip(((x+7250)/2).astype(int),0,1874),np.clip(((x+3500)/2).astype(int),0,3749))
def cti(x,z):w,i,j=ix(x,z);return np.where(w,P1[i,np.minimum(j,1874)],P0[i,j])
from auta69p import pix,tr
c,s=np.cos(np.radians(a[:,2])),np.sin(np.radians(a[:,2]))
W=[(u,v) for u in(-3,-2.6,0,2.6,3) for v in(-1.5,1.5)]+[(-2.9,0),(2.9,0),(-1.4,1.6),(1.4,1.6),(-1.4,-1.6),(1.4,-1.6)]
rg=np.stack([pix(a[:,0]+c*u-s*v,a[:,1]+s*u+c*v) for u,v in W],1);gr=((2*rg[...,1]-rg[...,0]-rg[...,2])/(rg.sum(2)+1)>.045).mean(1)
F=[(u,v) for u in(-2,-1,0,1,2) for v in(-.9,0,.9)];zel=np.stack([tr(a[:,0]+c*u-s*v,a[:,1]+s*u+c*v) for u,v in F],1);n5=(zel==5).mean(1);t4=(zel==4).mean(1)
print('na zeleni víc než třetinou',(n5>.3).sum(),'z toho ortofoto nezelené <.35',((n5>.3)&(gr<.35)).sum(),'.35-.6',((n5>.3)&(gr>=.35)&(gr<.6)).sum())
m=(n5>.1)&(gr<.4);k=0
O0,O1=P0.copy(),P1.copy()
for u in np.arange(-2.7,2.8,.6):
    for v in np.arange(-1.3,1.4,.65):
        x,z=a[m,0]+c[m]*u-s[m]*v,a[m,1]+s[m]*u+c[m]*v;w,i,j=ix(x,z)
        for M_,q in((P1,w),(P0,~w)):
            b=M_[i[q],j[q]];g=(b>=4)&(b<=10);M_[i[q][g],j[q][g]]=1
print('přebarveno buněk',(P0!=O0).sum()+(P1!=O1).sum(),'aut',m.sum())
np.save('a69zel.npy',np.c_[a[:,:2],n5,gr])
if 'zapis' in sys.argv:
    for f,M_ in(('zlin_povrch.png',P0),('zlin_zapad_povrch.png',P1)):
        o=Image.open(B+f);n=Image.fromarray(M_)
        if o.mode=='P':n=n.convert('L').copy();n=Image.frombytes('P',o.size,M_.tobytes());n.putpalette(o.getpalette())
        n.save(Z+f,optimize=True);print(f,o.mode,Image.open(Z+f).mode,(np.array(Image.open(Z+f))!=np.array(o)).sum())
