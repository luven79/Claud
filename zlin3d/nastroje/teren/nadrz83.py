"""nadrz83.py – ulice kolem Kudlovské nádrže dostanou buňky po 2 m (zlin_zdi, seznam d); základ je vždy zebt/zdi_r82.*"""
import json,numpy as np,re
from PIL import Image
Z='/home/user/Claud/zlin3d/';J=json.load(open('zebt/zdi_r82.json'));I=np.array(Image.open('zebt/zdi_r82.png').convert('RGB'))
V1=-(-len(J['c'])//128)*11;n0=len(J['d'])//2;print(I.shape,V1,n0,'řádků čekáno',V1+-(-n0//117)*6)
t=open('r55.html').read();i=t.index('// Kudlovská přehrada: hladina');k=t.index('cu:[[',i);cu=json.JSONDecoder().raw_decode(t[k+3:])[0]
F=np.load('t5/F.npy',mmap_mode='r');G=np.load('t5/Gz.npy',mmap_mode='r')
def h(x,z):
    f=float(F[int(round(z+6800)),int(round(x+7260))])
    if f==f:return f
    a=(z+6800)/2;b=(x+7250)/2;i=int(a);j=int(b);u=a-i;v=b-j;q=G[i:i+2,j:j+2];return float(q[0,0]*(1-u)*(1-v)+q[0,1]*(1-u)*v+q[1,0]*u*(1-v)+q[1,1]*u*v)
def dist(x,z):
    m=1e9
    for l in cu:
        p=l[1:]
        for s in range(0,len(p)-3,2):
            ax,az,bx,bz=p[s:s+4];dx,dz=bx-ax,bz-az;q=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1)));m=min(m,((x-ax-dx*q)**2+(z-az-dz*q)**2)**.5)
    return m
W=json.load(open(Z+'zlin.json'))['w'];r=next(w[0] for w in W if min(w[0][::2])<284<max(w[0][::2]) and min(w[0][1::2])<342<max(w[0][1::2]) and max(w[0][::2])-min(w[0][::2])<200);P=np.array(r).reshape(-1,2);print('nádrž',P.min(0),P.max(0))
def dn(x,z):
    from shapely.geometry import Polygon,Point
    return Polygon(P).distance(Point(x,z))
L={}
w=json.loads(json.loads(open('wk.txt').read().strip()[5:]))
def uz(x,z):
    b=None
    for l in cu:
        p=l[1:];hw=w[l[0]][2]/2+(2.7 if dn(x,z)>1.8 else 1.3)
        for s in range(0,len(p)-3,2):
            ax,az,bx,bz=p[s:s+4];dx,dz=bx-ax,bz-az;q=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1)));X,Zz=ax+dx*q,az+dz*q;m=((x-X)**2+(z-Zz)**2)**.5-hw
            if m<0 and (b is None or m<b[0]):b=(m,X,Zz)
    f=float(F[int(round(z+6800)),int(round(x+7260))])
    if f==f or b is None:return h(x,z)
    _,X,Zz=b;c=F[int(round(Zz+6800))-3:int(round(Zz+6800))+4,int(round(X+7260))-3:int(round(X+7260))+4];c=c[np.isfinite(c)]
    return float(np.median(c)) if len(c)>4 else float(np.median([h(X+a,Zz+b) for a in(-1,0,1) for b in(-1,0,1)]))
S=set(zip(J['c'][::2],J['c'][1::2]))|set(zip(J['d'][::2],J['d'][1::2]));N=[]
for x in range(200,360,10):
    for z in range(240,430,10):
        c=((x+3500)//10,(z+6800)//10)
        if c in S:continue
        if dn(x+5,z+5)<22:N.append((x,z,c))
print('nových',len(N))
# výšky uzlů stávajících jemných buněk v okolí: nové buňky na ně musí přesně navázat
U={}
for cl,nn,per,y0,st in((J['c'],11,64,0,1),(J['d'],6,117,V1,2)):
    for q in range(len(cl)//2):
        X,Zz=cl[2*q]*10-3500,cl[2*q+1]*10-6800
        if not(180<X<370 and 220<Zz<450):continue
        ox,oy=q%per*nn,y0+q//per*nn;b=I[oy:oy+nn,ox:ox+nn].astype(int);b=(b[...,0]*256+b[...,1]-32768)/100
        for i in range(nn):
            for j in range(nn):U[(X+j*st,Zz+i*st)]=b[i,j]
def uu(x,z):
    v=uz(x,z);k=U.get((x,z))
    if k is not None:return k
    a=0;c=0
    for i in range(-4,5):
        for j in range(-4,5):
            q=U.get((x+i,z+j));d=(i*i+j*j)**.5
            if q is not None and d<4.2:w_=(1-d/4.3)**3/(d+.1);a+=w_*(q-uz(x+i,z+j))*(1-d/4.3);c+=w_
    return v+(a/c if c else 0)
n=n0+len(N);H=V1+-(-n//117)*6;O=np.zeros((max(H,I.shape[0]),I.shape[1],3),'u1');O[:I.shape[0]]=I
for q,(x,z,c) in enumerate(N,n0):
    ox=q%117*6;oy=V1+q//117*6
    for b in range(6):
        for a in range(6):
            v=int(round(uu(x+2*a,z+2*b)*100))+32768;O[oy+b,ox+a,:2]=v>>8,v&255
    J['d']+=list(c)
json.dump(J,open(Z+'zlin_zdi.json','w'),separators=(',',':'));Image.fromarray(O).save(Z+'zlin_zdi.png',optimize=True);print(O.shape)
