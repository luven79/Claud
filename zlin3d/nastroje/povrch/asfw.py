"""Zapíše asfaltové plochy (asfl.npy) jako třídu 11 do map povrchů. Základ = zaloha68."""
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import autg_f as g
Z='/home/user/Claud/zlin3d/';L=np.load('asfl.npy')>0;C=json.loads(json.loads(open('cst.txt').read()[5:]))
im=Image.new('L',(5625,5000));d=ImageDraw.Draw(im)
for p in C:
    if p[1]=='rail':q=np.array(p[4],'f8').reshape(-1,2);d.line([((x+7250)/2,(z+6800)/2) for x,z in q],fill=1,width=5)
L&=np.asarray(im)==0;l,n=nd.label(L);a=nd.sum(L,l,range(1,n+1));L=np.isin(l,np.flatnonzero(a>=40)+1)
B=np.array(Image.open('zaloha68/zlin_zapad_povrch.png'));A=np.array(Image.open('zaloha68/zlin_povrch.png'))
def elipsa(cx,cz,r,v,kde=None):
    for i in range(-20,20):
        for j in range(-20,20):
            c=int((cx+3500)/2)+i;w=int((cz+6800)/2)+j;x=c*2-3500+1;z=w*2-6800+1
            if kde(x,z) if kde else (x-cx)**2+(z-cz)**2<r*r:A[w,c]=v
# školní dvůr s pískovištěm a okolí kruhového pískoviště (ortofoto)
elipsa(-748,-716,0,3,lambda x,z:-755<x<-740 and -724<z<-709)
elipsa(299,-1268,0,11,lambda x,z:(x-298.6)**2+(z+1266.7)**2<42 or (299<=x<317 and -1273<z<-1262))
elipsa(299,-1268,0,3,lambda x,z:(x-298.6)**2+(z+1266.7)**2<17)
m=L[:,1875:]&np.isin(A,(1,3));A[m]=11;k=L[:,:1875]&np.isin(B,(1,3));B[k]=11;
T=np.concatenate([B,A],1);sm=np.load('stinm.npy');T[sm]=11;q=np.load('stinz.npz')   # asfalt ve stínu domů (stinz.py)
T[np.load('stinb.npy')]=11;f=nd.binary_closing(T==11,np.ones((3,3)))&(T>=4)&(T<=10)&(q['s']<190)&(q['p']<.6);T[f]=11;print('ze stínu',int((sm.sum()+f.sum())*4));B,A=T[:,:1875].copy(),T[:,1875:].copy()
ih=Image.new('L',(5625,5000));dh=ImageDraw.Draw(ih)
for cl,r,*_ in json.load(open(Z+'zlin.json'))['g']:
    if cl=='cemetery':dh.polygon([((x+7250)/2,(z+6800)/2) for x,z in zip(r[0][::2],r[0][1::2])],fill=1)
T=np.concatenate([B,A],1);T0=np.concatenate([np.array(Image.open('zaloha68/zlin_zapad_povrch.png')),np.array(Image.open('zaloha68/zlin_povrch.png'))],1);h=np.asarray(ih)>0;T[h]=T0[h];B,A=T[:,:1875].copy(),T[:,1875:].copy()   # hřbitovy beze změny
print('asfalt',int((m.sum()+k.sum())*4),'m2')
for n,X in(('zlin_povrch.png',A),('zlin_zapad_povrch.png',B)):
    o=Image.open('zaloha68/'+n);i=Image.fromarray(X,'P');p=o.getpalette();p=p+[0]*(768-len(p));p[33:36]=[84,86,90];i.putpalette(p);i.save(Z+n,optimize=True)
    import os;print(n,os.path.getsize('zaloha68/'+n),os.path.getsize(Z+n))
