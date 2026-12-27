import json,sys,numpy as np,autg_f as g
from PIL import Image,ImageDraw
from scipy import ndimage as nd
Z=np.load('asfm.npz');A,W=Z['k'],Z['w'];H=A<9;PR=float(sys.argv[1]) if len(sys.argv)>1 else .6
S_=H&(A<9)&(W>.15);I=(S_&(A<PR)).astype('f4');J=(S_&(A<1.3)&(A>=PR)).astype('f4')*.5+I
G=lambda v:nd.gaussian_filter(v.astype('f4'),2.2,truncate=3);d_=G(S_);v=np.where(d_>.03,G(J)/np.maximum(d_,1e-6),0)   # většina v okruhu asi 6 m, ne jednotlivé buňky
m=H&(v>.5);m=nd.binary_opening(m,np.ones((3,3)));m=nd.binary_closing(m,np.ones((3,3)))&H
L,n=nd.label(m);a=nd.sum(m,L,range(1,n+1));np.save('asfv.npy',v.astype('f4'));print('ploch',n,'m2',int(a.sum()*4),'≥160 m2:',(a>=40).sum(),int(a[a>=40].sum()*4))
np.save('asfl.npy',np.where(np.isin(L,np.flatnonzero(a>=40)+1),L,0))
q=np.flatnonzero(a>=40)+1;rng=np.random.default_rng(3);sel=[]
c=nd.center_of_mass(m,L,q);Q=[(k,cz,cx) for k,(cz,cx) in zip(q,c) if -3500<cx*2-7250<3400 and -2400<cz*2-6800<2700];sel=[Q[i] for i in rng.choice(len(Q),32,replace=False)]
s=220;im=Image.new('RGB',(8*s,4*s))
for j,(k,cz,cx) in enumerate(sel):
    x,z=cx*2-7250+1,cz*2-6800+1;R=min(45,max(18,(a[k-1]*4)**.5*.8));t=g.vyr(x,z,R,s-2);d=ImageDraw.Draw(t);kk=(s-2)/(2*R)
    for w in range(int(cz-R/2)-1,int(cz+R/2)+2):
        for u in range(int(cx-R/2)-1,int(cx+R/2)+2):
            if 0<=w<5000 and 0<=u<5625 and H[w,u]:
                X=(u*2-7250+1-x+R)*kk;Y=(w*2-6800+1-z+R)*kk;co=(255,40,40) if L[w,u] and a[L[w,u]-1]>=40 else (60,160,255);d.rectangle((X-1,Y-1,X+1,Y+1),fill=co)
    d.rectangle((0,0,90,10),fill=0);d.text((1,0),f'{x:.0f},{z:.0f}',fill=(255,255,0));im.paste(t,(j%8*s,j//8*s))
im.save('asfn.png')
