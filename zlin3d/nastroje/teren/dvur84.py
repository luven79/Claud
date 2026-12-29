"""dvur84.py – hřiště u domu (365,−1133): rovná plocha 80,4 a 4 m opěrná zeď k příjezdu (laser); spouštět po nadrz83.py (základ zebt/zdi_83n.*)"""
import json,numpy as np
from PIL import Image
Z='/home/user/Claud/zlin3d/';J=json.load(open('zebt/zdi_83n.json'));I=np.array(Image.open('zebt/zdi_83n.png').convert('RGB'));G=np.load('t5/Gz.npy',mmap_mode='r')
def g(x,z):
    a=(z+6800)/2;b=(x+7250)/2;i=int(a);j=int(b);u=a-i;v=b-j;q=G[i:i+2,j:j+2];return float(q[0,0]*(1-u)*(1-v)+q[0,1]*(1-u)*v+q[1,0]*u*(1-v)+q[1,1]*u*v)
C=J['c'];n0=len(C)//2;V1=-(-len(C)//128)*11
for c in((385,566),(385,567)):
    if c not in set(zip(C[::2],C[1::2])):C+=list(c)
HC={tuple(map(int,k.split(','))):v for k,v in json.load(open('zebt/dvur_hc.json')).items()}   # výšky modelu před doplněním buněk pro chodníky
for x,z in HC:C+=[(x+3500)//10,(z+6800)//10]
assert -(-len(C)//128)*11==V1
P={}
hx=lambda k,x:float(np.median([np0(x+a,(-1115.6 if k==852 else -1142)+b) for a in(-1,0,1) for b in(-.6,0,.6)]))
h855=lambda z:float(np.median([np0(385.9+a,z+b) for a in(-.6,0,.6) for b in(-.5,0,.5)]))
def np0(x,z):   # výška v základu (zdi_83n) nebo z laseru
    c=(int((x+3500)//10),int((z+6800)//10));q=IX.get(c)
    if q is None:return g(x,z)
    ox,oy=q%64*11,q//64*11;u=x+3500-c[0]*10;v=z+6800-c[1]*10;i,j=min(int(v),9),min(int(u),9);w=(I0[oy+i:oy+i+2,ox+j:ox+j+2,0].astype(int)*256+I0[oy+i:oy+i+2,ox+j:ox+j+2,1]-32768)/100;a=u-j;b=v-i
    return float(w[0,0]*(1-a)*(1-b)+w[0,1]*a*(1-b)+w[1,0]*(1-a)*b+w[1,1]*a*b)
I0=I.copy();IX={(C[2*q],C[2*q+1]):q for q in range(n0)}
def cil(x,z,h):
    if 353<=x<=375 and -1140<=z<=-1127:return 80.42 if z>-1140 else 80.2
    if abs(z+1115.6)<=2.2:return hx(852,x)
    if abs(z+1142)<=1.6 and x<384:return hx(850,x)
    if 384<=x<=388 and -1142<=z<=-1118:return h855(z)
    if 375<x<=383 and -1129<=z<=-1127:return 79.95
    if 353<=x<=384 and -1126<=z<=-1121:
        y=np.interp(x,[353,356,360,384],[78.4,77.4,76.75,76.3]);return y+(h-y)*max(0,(-1124-z)*-1)/4 if z>-1124 else y
    return h
for q in range(len(C)//2):
    X,Zz=C[2*q]*10-3500,C[2*q+1]*10-6800
    if (X,Zz) in HC:
        A=np.array(HC[X,Zz]).reshape(11,11);k,zc=(852,-1115.6) if Zz==-1120 else (850,-1141.95);ax=[np.interp(zc,np.arange(Zz,Zz+11),A[:,j]) for j in range(11)];ox,oy=q%64*11,q//64*11
        for i in range(11):
            for j in range(11):
                x,z=X+j,Zz+i;w=np.clip((2.8-abs(z-zc))/1.1,0,1)*(min(1,(360-x)/3) if k==852 else min(1,(370-x)/3))*min(1,(x-(340 if k==852 else 350))/2);v=int(round((A[i,j]*(1-w)+ax[j]*w)*100))+32768;I[oy+i,ox+j]=(v>>8,v&255,0)
        continue
    if not(340<X+5<400 and -1145<Zz+5<-1115):continue
    ox,oy=q%64*11,q//64*11
    for i in range(11):
        for j in range(11):
            x,z=X+j,Zz+i
            if q<n0:h=(int(I[oy+i,ox+j,0])*256+int(I[oy+i,ox+j,1])-32768)/100
            else:h=g(x,z)
            v=int(round(cil(x,z,h)*100))+32768;I[oy+i,ox+j]=(v>>8,v&255,0)
J['w']=[w for w in J['w'] if not(w[0][0]==382.5 and w[0][1]==-1125.6)]+[[[353,-1127.85,385.2,-1127.85],0,4,1]]
json.dump(J,open(Z+'zlin_zdi.json','w'),separators=(',',':'));Image.fromarray(I).save(Z+'zlin_zdi.png',optimize=True);print(len(C)//2,I.shape)
