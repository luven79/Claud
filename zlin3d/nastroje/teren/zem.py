"""Oprava holého terénu: kde povrchový laser (DSM) spojitě navazuje na zem a výškopis DMR je pod domy a u nich jen dopočítaný, platí DSM.
Výstup t5/oprava.npy (rozdíl k G0 po 2 m, NaN = beze změny)."""
import json,numpy as np,os,time
from scipy import ndimage as nd
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';t0=time.time()
W0,Z0=-7250,-6800;NX,NZ=11250,10000
Y=np.full((NZ,NX),np.nan,'f4');N=1250
for i in range(-3,6):
    for j in range(8):
        p=S+(f'dsm/{i}_{j}.npy' if i>=0 else f'mal/dsm/{i}_{j}.npy')
        if not os.path.exists(p):print('neni',i,j);continue
        a=np.load(p)/100.;x=(i+3)*N;Y[j*N:(j+1)*N,x:x+N]=a[:N,:N][:NZ-j*N]
print('dsm',np.isnan(Y).mean(),round(time.time()-t0))
G=np.load(S+'t5/G0.npy').astype('f4');G1=np.kron(G,np.ones((2,2),'f4'))   # po 1 m
G1=nd.uniform_filter(G1,3)
im=Image.new('L',(NX,NZ),0);d=ImageDraw.Draw(im);T=lambda r,s=1:[(r[k]*s-W0,r[k+1]*s-Z0) for k in range(0,len(r)-1,2)]
DB=json.loads(json.loads(open(S+'dumb.txt').read()[5:]));nb=0
for b in DB:
    for r in b[7][:1]:
        if len(r)>=6:q=T(r);d.polygon(q,fill=1);d.line(q+q[:1],fill=1,width=3);nb+=1
D=json.load(open(Z+'zlin.json'));ZW=json.load(open(Z+'zlin_zapad.json'))
for r,s in [(r,1) for r in D['w']]+[(r,.1) for r in ZW['w']]:q=T(r[0],s);d.polygon(q,fill=2);d.line(q+q[:1],fill=2,width=9)
for q,s in [(q,1) for q in D['wl']]+[(q,.1) for q in ZW['wl']]:d.line(T(q[2],s),fill=2,width=int((q[1] or 2)+7))
MO=json.load(open(Z+'zlin_mosty.json'));import re
s=open(S+'r38.html').read();i=s.index('const BRIDGES=')+14;BR=json.JSONDecoder().raw_decode(s[i:])[0]
for b in BR:d.line(T(b[3]),fill=3,width=int(b[2]+8))
for b in MO['b']:d.line(T(b[4]),fill=3,width=int(b[2]+8))
for l in MO['l']:d.line(T(l[0]),fill=3,width=8)
M=np.asarray(im);print('domů',nb,round(time.time()-t0))
Dd=Y-G1;gy,gx=np.gradient(Y);fl=(np.hypot(gx,gy)<.28);fl&=nd.maximum_filter(np.nan_to_num(Y,nan=99),3)-nd.minimum_filter(np.nan_to_num(Y,nan=-99),3)<.55
ok=fl&(M==0)&(abs(Dd)<5)
lab,n=nd.label(ok);seed=ok&(abs(Dd)<.12);cs=np.bincount(lab.ravel(),seed.ravel());ca=np.bincount(lab.ravel());gd=(cs>=30)&(cs>.08*ca);gd[0]=0;zem=gd[lab]
print('zem',zem.mean(),round(time.time()-t0))
hi=zem&(Dd>.3);lo=(M==0)&fl&(Dd<-.3)
for nm,m in(('výš',hi),('níž',lo)):
    m=nd.binary_opening(m,iterations=2);l,k=nd.label(m);a=np.bincount(l.ravel());a[0]=0;keep=np.flatnonzero(a>=60);print(nm,'ploch',len(keep),'m2',a[keep].sum())
    o=nd.find_objects(l);R=[]
    for q in keep[np.argsort(-a[keep])][:40]:s_=o[q-1];R.append((int((s_[1].start+s_[1].stop)/2+W0),int((s_[0].start+s_[0].stop)/2+Z0),int(a[q]),round(float(np.median(Dd[s_][l[s_]==q])),2)))
    print(R)
np.savez_compressed(S+'t5/zem.npz',zem=zem,M=M);np.save(S+'t5/Y1.npy',Y)
print(round(time.time()-t0))
