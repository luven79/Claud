# chovv.py SEED N : náhodné vzorky doplněných chodníků, výřez ortofota otočený tak, že ulice jde svisle; červené čárky = okraj vozovky a konec chodníku
import sys,numpy as np
from PIL import Image,ImageDraw
Z=np.load('chov.npz');Q,O,R,ok=[Z[k] for k in('Q','O','RGB','ok')]
import os
id=list(map(int,open(sys.argv[3]).read().split())) if len(sys.argv)>3 else None
if id is None:
    r=np.random.RandomState(int(sys.argv[1]));c=np.flatnonzero(ok.all(1));id=sorted(r.choice(c,int(sys.argv[2]),replace=False))
B=int(sys.argv[2]);im=Image.new('RGB',(10*182,((len(id)+9)//10)*302));d=ImageDraw.Draw(im)
import functools
@functools.lru_cache(40)
def til(a,b):
    f=f'hi/{a}_{b}.jpg'
    from PIL import ImageFile;ImageFile.LOAD_TRUNCATED_IMAGES=True
    return np.asarray(Image.open(f).convert('RGB').resize((2000,2000))) if os.path.exists(f) else np.zeros((2000,2000,3),'u1')
for n,k in enumerate(id):
    q=Q[k];o=np.arange(-7,9,.09);t=np.arange(-13,13,.09);T,OO=np.meshgrid(t,o,indexing='ij');u=(q[6],-q[5]);X=q[3]+q[5]*(q[7]+OO)+u[0]*T;Y=q[4]+q[6]*(q[7]+OO)+u[1]*T
    a=np.floor(X/250).astype(int);b=np.floor(Y/250).astype(int);v=np.zeros(X.shape+(3,),'u1')
    for g in set(zip(a.ravel(),b.ravel())):
        m=(a==g[0])&(b==g[1]);v[m]=til(*g)[((Y[m]-g[1]*250)*8).astype(int)%2000,((X[m]-g[0]*250)*8).astype(int)%2000]
    x0,y0=(n%10)*182,(n//10)*302;im.paste(Image.fromarray(v),(x0,y0+10))
    for e in(0,2.1):
        x=x0+(e+7)/.09
        for y in(y0+10,y0+274):d.line((x,y,x,y+22),fill=(255,0,0),width=2)
    d.text((x0+2,y0),f'{n+B} {q[3]:.0f} {q[4]:.0f}',fill=(255,255,0))
im.save('chovw.png');np.save('chovv.npy',id)
