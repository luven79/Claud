"""Stromy na chodníku, parkovišti nebo u vozovky: posun na nejbližší zeleň do 5 m, jinak vyřadit. python3 strf.py sv/X [zapis]"""
import sys,json,numpy as np
from collections import Counter
from PIL import Image
from svrl import *
M=Mapa(sys.argv[1]);Z='/home/user/Claud/zlin3d/';t=np.array(json.loads(json.loads(open('strp.txt').read()[5:])),float);x,z=t[:,0]/10,t[:,1]/10;ru=t[:,3]>0
P=np.hstack([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))]);pv=lambda x,z:P[np.clip(((z+6800)/2).astype(int),0,4999),np.clip(((x+7250)/2).astype(int),0,5624)]
VOZ=[k+1 for k,l in enumerate(M.L) if l[3]==-4];TER=[k+1 for k,l in enumerate(M.L) if l[4]=='TERÉN']+[0]
import os
from concurrent.futures import ThreadPoolExecutor
F_=sys.argv[1]+'/trida3.npy'
if os.path.exists(F_):TR=np.load(F_,mmap_mode='r')
else:
    TR=np.zeros((25*1024,28*1024),'u1');lut=np.ones(65536,'u1');lut[TER]=0;lut[VOZ]=2;lut[[k+1 for k,l in enumerate(M.L) if l[3]==-6]]=3
    def _j(q):i,j=q;TR[j*1024:j*1024+1024,i*1024:i*1024+1024]=lut[M._t(i,j)[::2,::2]]
    with ThreadPoolExecutor(4) as e:list(e.map(_j,[(i,j) for i in range(28) for j in range(25)]))
    np.save(F_,TR)
tr=lambda x,z:TR[np.clip(((z+6800)/.4).astype(int),0,TR.shape[0]-1),np.clip(((x+7260)/.4).astype(int),0,TR.shape[1]-1)]
def spatne(x,z):   # 0 dobré, 1 malovaný asfalt/dlažba, 2 kreslený povrch pod kmenem, 3 vozovka do 1,2 m
    r=np.zeros(len(x),int);p=pv(x,z);n=sum((pv(x+a,z+b)==1).astype(int) for a in(-.8,.8) for b in(-.8,.8));r[((p==1)&(n>=3))|(p==3)]=1
    for d,q in((0,1),(.55,6)):
        for k in range(q):r[tr(x+d*np.cos(k*1.0472),z+d*np.sin(k*1.0472))>0]=2
    for k in range(8):r[tr(x+1.2*np.cos(k*.7854),z+1.2*np.sin(k*.7854))==2]=3
    return r
s=spatne(x,z);print('stromů',len(x),'podle druhu',np.bincount(s,minlength=4),'z toho ručně umístěných',np.bincount(s[ru],minlength=4),'kmen přímo na ploše',(tr(x,z)>0).sum())
# ruční podle fotek smí stát v dlažbě chodníku nebo náměstí, ne ve vozovce
b=np.flatnonzero((s>0)&~(ru&(s!=3)));nx=np.full(len(b),np.nan);nz=nx.copy();zb=np.arange(len(b))
for d in(.5,1,1.5,2,2.5,3,3.5,4,4.5,5):
    for k in range(16):
        if not len(zb):break
        X=x[b[zb]]+d*np.cos(k*.3927);Y=z[b[zb]]+d*np.sin(k*.3927);X=np.round(X,1);Y=np.round(Y,1);ok=(spatne(X,Y)==0)&(pv(X,Y)>=4);nx[zb[ok]]=X[ok];nz[zb[ok]]=Y[ok];zb=zb[~ok]
print('posunout',(~np.isnan(nx)).sum(),'vyřadit',len(zb),'ručních ve vozovce',ru[b].sum(),[(int(a),int(c)) for a,c in zip(x[b[ru[b]]],z[b[ru[b]]])][:30])
# skutečné stromy v široké dlažbě (náměstí, předprostor): zůstanou, jen se kolem nich nakreslí mísa se zeminou
sir=[]
for q in zb:
    a,c=x[b[q]],z[b[q]];an=np.arange(12)*.5236;R1=tr(a+2.4*np.cos(an),c+2.4*np.sin(an));R0=tr(a+1.4*np.cos(an),c+1.4*np.sin(an));Pk=pv(a+2.4*np.cos(an),c+2.4*np.sin(an))
    if s[b[q]]!=3 and not np.isin(R1,(2,3)).any() and ((R1==1)|(Pk==3)).mean()>.85 and ((R0==1)|(pv(a+1.4*np.cos(an),c+1.4*np.sin(an))==3)).all():sir.append(q)
print('v široké dlažbě ponechat s mísou',len(sir),[(int(x[b[q]]),int(z[b[q]])) for q in sir][:40]);SZ=[]
for q in sir:nx[q]=x[b[q]];nz[q]=z[b[q]];SZ+=[int(t[b[q],0]),int(t[b[q],1])]
out=[]
for i,a,c in zip(b,nx,nz):out+=[int(t[i,0]),int(t[i,1]),None if np.isnan(a) else int(round(a*10)),None if np.isnan(a) else int(round(c*10))]
if 'zapis' in sys.argv:f=Z+'zlin_sirky.json';D=json.load(open(f));D['st']=out;D['sz']=SZ;json.dump(D,open(f,'w'),separators=(',',':'),ensure_ascii=False);print('zapsáno',len(out)//4)
