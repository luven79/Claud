"""Které zpevněné plochy jsou asfalt: barva na ortofotu proti nejbližším vozovkám a chodníkům (místní měřítko). -> asfm.npz"""
import json,sys,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from multiprocessing import Pool
Z='/home/user/Claud/zlin3d/';C=json.loads(json.loads(open('cst.txt').read()[5:]))
FT=('footway','pedestrian','path','steps','cycleway');RT=('residential','tertiary','secondary','primary','unclassified','service')
P=[]
D=json.load(open(Z+'zlin.json'));rg=lambda f:[[v/10 for v in o[0]] for o in json.load(open(Z+f+'.json'))['n']]
BB=[(np.array(b,'f8').reshape(-1,2)) for b in [b[4][0] for b in D['b']]+rg('zlin_domy')+rg('zlin_doplnky')+rg('zlin_zapad')];BB=[(b,b.min(0),b.max(0)) for b in BB if len(b)>2]
for p in C:
    q=p[4];q=np.array(q,'f8').reshape(-1,2) if not isinstance(q[0],(list,tuple)) else np.array(q,'f8')
    if p[1] in FT or p[1] in RT:P.append((p[1] in FT,p[2],q,q.min(0),q.max(0)))
def ukol(a):
    zap,n,i,j=a;X0=-7250 if zap else -3500;f=('mal/' if zap else '')+f'ort/{i}_{j}.jpg'
    if not os.path.exists(f):return a,None
    F=np.asarray(Image.open(Z+('zlin_zapad_povrch.png' if zap else 'zlin_povrch.png')).crop((n*625,j*625,n*625+625,j*625+625)));O=np.asarray(Image.open(f).convert('RGB')).astype('f4');x0,z0=X0+n*1250,-6800+j*1250
    def ras(ft,w):
        im=Image.new('L',(2500,2500));d=ImageDraw.Draw(im)
        for t,b,q,lo,hi in P:
            if t==ft and hi[0]>x0 and hi[1]>z0 and lo[0]<x0+1250 and lo[1]<z0+1250:d.line([((u-x0)*2,(v-z0)*2) for u,v in q],fill=1,width=max(1,int(b*2*w)))
        return np.asarray(im)>0
    im=Image.new('L',(2500,2500));d=ImageDraw.Draw(im)
    for b,lo,hi in BB:
        if hi[0]>x0-5 and hi[1]>z0-5 and lo[0]<x0+1255 and lo[1]<z0+1255:
            for dx,dz in((0,0),(1,.5),(2,1)):d.polygon([((u-x0+dx)*2,(v-z0+dz)*2) for u,v in b],fill=1)
    st=nd.binary_dilation(np.asarray(im)>0,iterations=1)
    s=O.sum(2);ok=(s>330)&(s<640)&~st;rb=np.where(ok,(O[...,0]-O[...,2])/np.maximum(s,1),0);eg=(2*O[...,1]-O[...,0]-O[...,2])/np.maximum(s,1);ok&=eg<.02
    ft=ras(1,.5);rd=ras(0,.5)&~ras(1,1.6);c=lambda a:a.reshape(625,4,625,4).sum((1,3)).astype('f4');G=lambda a,g:nd.gaussian_filter(a,g)
    V=lambda m,g:(G(c(np.where(m&ok,rb,0)),g),G(c(m&ok),g))
    a1,w1=V(rd,75);a2,w2=V(ft,75);r=a1/np.maximum(w1,1e-6);h=a2/np.maximum(w2,1e-6);r=np.where(w1>.05,r,.031);h=np.where(w2>.03,h,.050);h=np.maximum(h,r+.010)
    sr,wr=G(c(np.where(rd&ok,s,0)),75),G(c(rd&ok),75);sr=np.where(wr>.05,sr/np.maximum(wr,1e-6),425)
    H=np.isin(F,(1,3));bg=np.kron(H,np.ones((4,4),bool))&~ft;m,w=V(bg,1.6);v=m/np.maximum(w,1e-6);k=np.where(w>2.5,(v-r)/(h-r),9);js=G(c(np.where(bg&ok,s,0)),1.6)/np.maximum(w,1e-6);k=np.where((w>2.5)&(js>sr+75),8,k)   # 0 = jako vozovka, 1 = jako chodník
    return a,(np.where(H,k,9).astype('f4'),(w/16).astype('f4'))
if __name__=='__main__':
    A=np.full((5000,5625),9,'f4');W=np.zeros((5000,5625),'f4')   # sloupec 0 = x -7250
    with Pool(4) as P_:
        for (zap,n,i,j),r in P_.imap_unordered(ukol,[(0,n,n,j) for n in range(6) for j in range(8)]+[(1,n,n-3,j) for n in range(3) for j in range(8)]):
            if r is None:print('chybí',i,j);continue
            o=(0 if zap else 1875)+n*625;A[j*625:j*625+625,o:o+625]=r[0];W[j*625:j*625+625,o:o+625]=r[1]
    np.savez_compressed('asfm.npz',k=A,w=W);q=A[A<9];print(len(q)*4,'m2 slunných zpevněných; rozložení',np.percentile(q,[5,25,50,75,95]).round(2))
