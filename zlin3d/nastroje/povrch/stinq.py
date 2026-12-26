import json,sys,numpy as np
from PIL import Image,ImageDraw,ImageFile
from scipy import ndimage as nd
from svrl import Mapa
ImageFile.LOAD_TRUNCATED_IMAGES=True
Z='/home/user/Claud/zlin3d/';d=np.load('stinp.npz');G,S,B=d['G'],d['S'],d['B'];P=np.concatenate([np.asarray(Image.open(Z+'zlin_zapad_povrch.png')),np.asarray(Image.open(Z+'zlin_povrch.png'))],1)
k=np.load('stinp_k.npy')&(P>=4)
M=Mapa('sv/j');i,j=np.nonzero(k);x=-7249+2.*j;z=-6799+2.*i;o=np.argsort(((z+6800)//409.6)*1000+(x+7260)//409.6);i,j,x,z=i[o],j[o],x[o],z[o]
t=M.body(x,z)==99;V=np.zeros_like(k);V[i[t],j[t]]=True;print('viditelných na terénu',V.sum(),'=',V.sum()*4,'m²')
# souvislé skupiny
L,n=nd.label(V,np.ones((3,3)));a=np.bincount(L.ravel())[1:];print('skupin',n,'≥4 buněk',(a>=4).sum(),a[a>=4].sum(),'≥8',(a>=8).sum(),a[a>=8].sum(),'≥20',(a>=20).sum(),a[a>=20].sum())
np.save('stinp_V.npy',V)
rng=np.random.default_rng(5);im0=Image.new('RGB',(6*310,4*310));c=np.flatnonzero(a>=6)+1;ct=nd.center_of_mass(V,L,rng.choice(c,24,replace=False))
for q,(u,v) in enumerate(ct):
    X=-7250+2*v+1;Q=-6800+2*u+1;A,Bb=int(X//250),int(Q//250)
    try:im=Image.open(f'hi/{A}_{Bb}.jpg').convert('RGB').resize((2000,2000))
    except Exception:continue
    uu,vv=(X-A*250)*8,(Q-Bb*250)*8;im=im.crop((int(uu-120),int(vv-120),int(uu+120),int(vv+120))).resize((300,300));D=ImageDraw.Draw(im)
    for e in range(-8,9):
        for f in range(-8,9):
            ii,jj=int(u)+e,int(v)+f
            if 0<=ii<5000 and 0<=jj<5625 and (P[ii,jj]>=4):
                px=(jj*2-7250-X)*10+150;py=(ii*2-6800-Q)*10+150;D.rectangle((px+7,py+7,px+13,py+13),fill=(255,60,0) if V[ii,jj] else (0,200,0))
    D.text((3,3),f'{X:.0f} {Q:.0f}',fill='yellow');im0.paste(im,((q%6)*310,(q//6)*310))
im0.save('stinq.png')
