import numpy as np,json,math,sys
from PIL import Image,ImageDraw
import autg_f as g
from svrl import *
M=Mapa('sv/m')
def mat(col,po):return [k+1 for k,l in enumerate(M.L) if l[3]==po and l[6] and l[6][2] and all(abs(a-b)<400 for a,b in zip(l[6][2],col))]
SW=np.array(mat([41310,39780,37230],-4)+mat([162,156,146],-2)+mat([48195,46410,43350],-4));CU=np.array(mat([179,176,168],0))
q=np.load('autch.npy');L=np.flatnonzero(q[:,4]>.2);L=L[np.lexsort((q[L,1]//150,q[L,0]//150))];np.save('ap.npy',L)
C,Rw,P,R=11,10,170,8
for p in range(0,len(L),C*Rw):
    S=Image.new('RGB',(C*P,Rw*P))
    for n,i in enumerate(L[p:p+C*Rw]):
        x,z,a=q[i,:3];px=P-2;im=np.asarray(g.vyr(x,z,R,px).point(lambda v:min(255,int((v/255)**.65*255))),'f4').copy();u=(np.arange(px)+.5)/px*2*R-R;X,Z=np.meshgrid(x+u,z+u);b=M.body(X.ravel(),Z.ravel()).reshape(px,px)
        w=np.isin(b,SW);h=(np.add.outer(np.arange(px),np.arange(px))%6<2)&w;im[h]=im[h]*.4+np.array([0,255,60])*.6;w=np.isin(b,CU);im[w]=[255,60,60]
        im=Image.fromarray(im.astype('u1'));d=ImageDraw.Draw(im);k=px/2/R;t=math.radians(a);c,s=math.cos(t),math.sin(t);pt=[(k*(R+c*e-s*f),k*(R+s*e+c*f)) for e,f in((2.3,.95),(2.3,-.95),(-2.3,-.95),(-2.3,.95))];d.line(pt+[pt[0]],fill=(255,0,255))
        d.rectangle((0,0,20,10),fill=(0,0,0));d.text((1,-1),str(p+n),fill=(255,255,0));S.paste(im,(n%C*P,n//C*P))
    S.save(f'ap{p//(C*Rw)}.png')
