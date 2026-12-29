"""pes83.py uh_pc.txt uh_tel.txt [zapis] – pěšiny a cyklostezky mimo ulice: tam, kde se terén pod nimi liší od laseru, přidá buňky 5 m do zlin_teren5.png
(základ je vždy zebt/teren5_r82.png, dá se pouštět opakovaně)"""
import json,sys,numpy as np
from PIL import Image
Z='/home/user/Claud/zlin3d/'
def rd(f):return np.array(json.loads(json.loads(open(f).read().strip()[5:])),float).reshape(-1,4)
G=np.load('t5/Gz.npy',mmap_mode='r');F=np.load('t5/F.npy',mmap_mode='r')
def g(x,z):
    a=(np.asarray(z)+6800)/2;b=(np.asarray(x)+7250)/2;i=np.clip(np.floor(a).astype(int),0,4998);j=np.clip(np.floor(b).astype(int),0,5623);u=a-i;v=b-j
    return G[i,j]*(1-u)*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j]*u*(1-v)+G[i+1,j+1]*u*v
V=np.array(Image.open('zebt/vysky_r82.png').convert('RGB')).astype(int);W=np.array(Image.open('zebt/zvysky_r82.png').convert('RGB')).astype(int);GM=1001
de=lambda a:(a[...,0]*256+a[...,1]-32768)/100
w=de(W[:GM,:377]);v=de(V[:GM]);print(V.shape,W.shape);HG=np.hstack([w[:,:376],v]);HG=HG[:,:376+751];GN=HG.shape[1]
d=np.array(Image.open('zebt/teren5_r82.png').convert('RGB')).reshape(-1).astype(int);C=[];a=0
for q in range(0,len(d)-8,9):
    s=d[q]*256+d[q+1]
    if not s:break
    a+=s;C.append((a,d[q+2]*256+d[q+3],d[q+4]*256+d[q+5],d[q+6]*256+d[q+7]))
A={c[0]:c for c in C};print('GN',GN,'buněk',len(C));X0=-7260
# kontrola: středy stávajících buněk proti laseru
k=np.array([c[0] for c in C[::50]]);i=k%GN;j=k//GN;c0=(HG[j,i]+HG[j,i+1]+HG[j+1,i]+HG[j+1,i+1])/4+(np.array([c[1] for c in C[::50]])-32768)/100;print('kontrola rozdíl středů',np.percentile(abs(c0-g(X0+i*10+5,-6800+j*10+5)),[50,90]).round(2))
Zd=json.load(open(Z+'zlin_zdi.json'));zd=set()
for cl in(Zd['c'],Zd['d']):
    for n in range(0,len(cl),2):zd.add(cl[n+1]*GN+cl[n]+376)
S={}
for f in sys.argv[1:3]:
    r=rd(f);x,z,h=r[:,1]/10,r[:,2]/10,r[:,3]/100;ok=(x>-7250)&(x<3990)&(z>-6790)&(z<3190);x,z,h=x[ok],z[ok],h[ok]
    ff=np.isfinite(F[(z+6800).round().astype(int),(x+7260).round().astype(int)]);e=abs(h-g(x,z));m=(~ff)&(e>.3)&(np.hypot(x-227,z+360)>170)
    for p,q,t in zip(x[m],z[m],e[m]):
        n=int((q+6800)//10)*GN+int((p-X0)//10);S[n]=max(S.get(n,0),t)
vy=np.array(json.load(open('zebt/vyn.json')),float)
blz=lambda n:np.hypot(vy[:,0]-(X0+n%GN*10+5),vy[:,1]-(-6800+n//GN*10+5)).min()<16
new=[n for n in S if n not in A and n not in zd and not blz(n)];print('bodů cest mimo → buněk',len(S),'nových',len(new),'už pětimetrových',sum(n in A for n in S),'u zdí',sum(n in zd for n in S))
# rohy hrubé sítě: jen mimo ulice, zdi, ruční výřezy, domy a okolí dřívějších jemných buněk ulic
import re
t=open('r55.html').read();i=t.index('const GPS=[');MB=[tuple(map(float,m)) for m in re.findall(r'\{x0:(-?\d+),z0:(-?\d+),x1:(-?\d+),z1:(-?\d+)',t[i:i+60000])];print('ruční výřezy',len(MB))
FL=json.load(open('zebt/flats.json'));par=np.load('parr.npy',mmap_mode='r');Ns=set(new);kand={m for n in new for m in(n,n+1,n+GN,n+GN+1)};ZM={}
for m in kand:
    j,i=divmod(m,GN);x=X0+i*10;z=-6800+j*10
    if not(6<i<GN-6 and 6<j<GM-6) or abs(x+3500)<25:continue
    if any(c in zd or c in A for c in(m,m-1,m-GN,m-GN-1)) or blz(m):continue
    if any(q[0]-12<x<q[2]+12 and q[1]-12<z<q[3]+12 for q in MB+FL):continue
    if np.isfinite(F[z+6800-7:z+6800+8,x+7260-7:x+7260+8]).any():continue
    dl=float(g(x,z))-HG[j,i]
    if .25<abs(dl)<8:ZM[m]=dl
print('rohů posunout',len(ZM),'p50/90/max',np.percentile(np.abs(list(ZM.values())),[50,90,100]).round(2))
for m,dl in ZM.items():HG[m//GN,m%GN]+=dl
enc=lambda t:int(np.clip(round(t*100)+32768,1,65535))
for n in new:
    j,i=divmod(n,GN);x=X0+i*10;z=-6800+j*10;P,B,C2,E=HG[j,i],HG[j,i+1],HG[j+1,i],HG[j+1,i+1]
    A[n]=(n,enc(float(g(x+5,z+5))-(P+B+C2+E)/4),enc(float(g(x+10,z+5))-(B+E)/2),enc(float(g(x+5,z+10))-(C2+E)/2))
if 'zapis' in sys.argv:
    for m in ZM:
        j,i=divmod(m,GN);q=int(round(HG[j,i]*100))+32768
        if i>=376:V[j,i-376,:2]=q>>8,q&255
        if i<=376:W[j,i,:2]=q>>8,q&255
    Image.fromarray(V.astype('u1')).save(Z+'zlin_vysky.png',optimize=True);Image.fromarray(W.astype('u1')).save(Z+'zlin_zapad_vysky.png',optimize=True)
    o=[];p=0
    for n in sorted(A):
        c=A[n];s=n-p;p=n;assert 0<s<65536;o+=[s>>8,s&255,c[1]>>8,c[1]&255,c[2]>>8,c[2]&255,c[3]>>8,c[3]&255,0]
    w=1023;L=len(o)//3+1;hh=-(-L//w);b=np.zeros(hh*w*3,'u1');b[:len(o)]=o;Image.fromarray(b.reshape(hh,w,3)).save(Z+'zlin_teren5.png',optimize=True);print('zapsáno',len(A))
