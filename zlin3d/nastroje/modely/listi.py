"""listi.py – atlas listí a smrkových větví (zlin_listi.webp, rozložení jako LEAF v index.html) a kůra (zlin_kura.webp: RG normála, B jas)
zdroj: ez-tree (MIT), kůra Poly Haven bark_brown_02 (CC0)"""
import numpy as np,random
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';A=S+'npmm/eztree/package/src/lib/assets/';random.seed(4)
def nac(f,zel=0):
    im=Image.open(A+'leaves/'+f).convert('RGBA');a=np.asarray(im).astype(float)
    # barva pod průhlednými místy = okolní listí, aby okraje nebyly bílé
    op=a[...,3]>200;
    if zel:l=a[...,:3]@np.array([.35,.55,.1]);wood=(a[...,0]-a[...,1]<75)&(l<95);g=np.dstack([l*.62,l*1.02,l*.40]);a[...,:3]=np.where(wood[...,None],a[...,:3],g)
    l=a[...,:3].mean(-1);m=a[op][:,:3].mean(0);e=(a[...,3]<235)&(a[...,3]>0);a[e,:3]=m*.9;a[~op&(a[...,3]<8),:3]=m
    im=Image.fromarray(np.clip(a,0,255).astype('u1'));return im.crop(Image.fromarray((op*255).astype('u1')).getbbox())
asp,ash,oak,pin=nac('aspen_color.png',1),nac('ash_color.png'),nac('oak_color.png'),nac('pine_color.png')
SS=2;O=Image.new('RGBA',(1024*SS,1024*SS),(0,0,0,0))
def poloz(im,x,y,uhel,delka,jas=1.,zrc=False,sir=1.):
    """im má stonek dole; stonek na (x,y), směr uhel (0 = doprava, kladně dolů)"""
    w,h=im.size;L=int(delka*SS);W=max(2,int(w*L/h*sir));q=im.resize((W,L),Image.LANCZOS)
    if zrc:q=q.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.asarray(q).astype(float);a[...,:3]=np.clip(a[...,:3]*jas,0,255);q=Image.fromarray(a.astype('u1'))
    C=Image.new('RGBA',(2*L+W,2*L+W),(0,0,0,0));C.paste(q,(L+W//2-W//2,W//2),q);r=-np.degrees(uhel)-90;C=C.rotate(r,Image.BICUBIC,center=(L+W//2,W//2+L));O.alpha_composite(C,(int(x*SS)-L-W//2,int(y*SS)-W//2-L)) if int(x*SS)-L-W//2>=0 and int(y*SS)-W//2-L>=0 else kryj(C,int(x*SS)-L-W//2,int(y*SS)-W//2-L)
def kryj(C,x,y):
    sx,sy=max(0,-x),max(0,-y);O.alpha_composite(C.crop((sx,sy,C.width,C.height)),(max(0,x),max(0,y)))
rn=lambda a,b:a+(b-a)*random.random()
# vlevo nahoře: husté listí
for k in range(520):poloz([asp,asp,ash][k%3],rn(-20,520),rn(-20,520),rn(0,6.28),rn(80,125),.34+.78*(k/520)**1.6,k%2,1.1)
B=O.crop((0,0,512*SS,512*SS));b=np.asarray(B).copy();m=b[b[...,3]>250][:,:3].mean(0);b[...,:3]=np.where(b[...,3:]<250,(b[...,:3].astype(float)*(b[...,3:]/255)+m*.4*(1-b[...,3:]/255)).astype('u1'),b[...,:3]);b[...,3]=255;O=Image.new('RGBA',O.size,(0,0,0,0))
# vpravo nahoře: větvička – tři vrstvy
N=74
for k in range(N):
    a=k*2.39996;r=(142 if k<N*.55 else 105)*np.sqrt(((k*7)%N+.5)/N);poloz([asp,ash,asp,asp][k%4],768+np.cos(a)*r,256+np.sin(a)*r,a+rn(-.7,.7),rn(82,122),(.46+.72*(k/N)**1.2)*rn(.9,1.1),k%2,1.2)
c=np.asarray(O).copy();yy,xx=np.mgrid[0:1024*SS,0:1024*SS];d=np.hypot(xx/SS-768,yy/SS-256);c[(yy<512*SS)&(d>247),3]=0;O=Image.fromarray(c);O.paste(Image.fromarray(b),(0,0))
# dole: smrková větev – osa vodorovně vlevo u kmene
P=O;O=Image.new('RGBA',P.size,(0,0,0,0))
for lay,j in ((0,.60),(1,.95)):
    for k in range(15):
        x=15+k*58+lay*24;L=min(232,(1024-x)*.44+50)*rn(.82,1.08)
        for w in(-1,1):poloz(pin,x,768,w*rn(.85,1.15),L,j*rn(.9,1.1),k%2,.62)
for k in range(8):poloz(pin,5+k*112,768,rn(-.08,.08),225,rn(.85,1.1),k%2,.42)
q=np.asarray(O).copy();q[:514*SS]=0;O=Image.fromarray(q)
from PIL import ImageDraw
Q=Image.new('RGBA',O.size,(0,0,0,0));ImageDraw.Draw(Q).line((0,768*SS,860*SS,768*SS),fill=(74,60,44,255),width=9);Q.alpha_composite(O);P.alpha_composite(Q)
# barevně na úroveň dosavadního atlasu: průměr jehličí i listí (barvu stromu dává materiál)
a=np.asarray(P.resize((1024,1024),Image.LANCZOS)).astype(float)
for sl,cil in ((np.s_[:512,:512],(104,112,82)),(np.s_[:512,512:],(124,134,98)),(np.s_[512:,:],(112,128,104))):
    t=a[sl];op=t[...,3]>128;m=t[op][:,:3].mean(0);print(m.round(),op.mean().round(2));l=t[...,:3].mean(-1,keepdims=True)
    g=np.array(cil)/m;t[...,:3]=np.clip(((t[...,:3]*g)*.55+.45*l*np.array(cil)/t[op][:,:3].mean())*1.0,0,255)
    e=t[...,3]<90;t[e,:3]=np.array(cil)*.8
a[...,3]=np.where(a[...,3]>0,np.clip(a[...,3]*1.15,0,255),0);R=Image.fromarray(a.astype('u1'));R.save(S+'modely/listi.png');R.save(S+'modely/zlin_listi.webp',quality=80,method=6,exact=False)
n=np.asarray(Image.open(A+'bark/oak_normal_1k.jpg').convert('RGB').resize((512,512),Image.LANCZOS));k=np.asarray(Image.open(A+'bark/oak_color_1k.jpg').convert('L').resize((512,512),Image.LANCZOS)).astype(float)
from scipy.ndimage import gaussian_filter
k=np.clip(128+(k-gaussian_filter(k,70,mode='wrap'))*1.5,0,255);Image.fromarray(np.dstack([n[...,0],n[...,1],k.astype('u1')])).save(S+'modely/zlin_kura.webp',quality=85,method=6)
import os;print([os.path.getsize(S+'modely/'+f) for f in('zlin_listi.webp','zlin_kura.webp')])
W=Image.new('RGB',(1024,1024),(150,175,200));W.paste(R,(0,0),R);W.save(S+'modely/listi.jpg')
