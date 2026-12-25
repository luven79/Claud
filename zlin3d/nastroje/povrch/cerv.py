"""cerv.py: červené (tartan, antuka) a sytě zelené/modré umělé plochy z ortofota 0,5 m na zemi (povrch − terén < 1,5 m), které v modelu nejsou jako hřiště"""
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import cleny
from cleny import gr
Image.MAX_IMAGE_PIXELS=None
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));out=[]
P=[g for g in D['g'] if g[0] in('pitch','playground')]
try:
    for f in('zlin_zapad.json',):
        P+=[g for g in json.load(open('/home/user/Claud/zlin3d/'+f)).get('g',[]) if g[0] in('pitch','playground')]
except Exception as e:print(e)
import glob,re
for f in sorted(glob.glob(S+'ort/*.jpg')):
    i,j=map(int,re.findall(r'(-?\d+)_(-?\d+)\.jpg',f)[0]);A=np.asarray(Image.open(f).convert('RGB')).astype(int);n=A.shape[0];W=1250.;k=n/W
    R,G,B=A[...,0],A[...,1],A[...,2]
    red=(R>85)&(R-G>28)&(abs(G-B)<24)&(R-G>.22*R)
    red=nd.binary_opening(nd.binary_closing(red,np.ones((3,3))),np.ones((4,4)))
    L,m=nd.label(red);
    if not m:continue
    sz=nd.sum(red,L,range(1,m+1));sl=nd.find_objects(L)
    for q in range(m):
        if sz[q]/k/k<90:continue
        yy,xx=np.nonzero(L[sl[q]]==q+1);yy=yy+sl[q][0].start;xx=xx+sl[q][1].start;s=max(1,len(yy)//200)
        X=-3500+i*W+(xx[::s]+.5)/k;Z=-6800+j*W+(yy[::s]+.5)/k
        try:hh=dsm(X,Z)-gr(X,Z)
        except Exception as e:continue
        if not np.nanmedian(hh)<1.2:continue
        out.append([round(float(X.mean())),round(float(Z.mean())),round(sz[q]/k/k),[int(v) for v in np.median(A[yy,xx],0)],round((xx.max()-xx.min())/k),round((yy.max()-yy.min())/k),round(float(np.nanmedian(hh)),1)])
def inp(r,x,z):
    c=False;n=len(r)//2
    for a in range(n):
        x1,z1,x2,z2=r[2*a],r[2*a+1],r[(2*a+2)%(2*n)],r[(2*a+3)%(2*n)]
        if (z1>z)!=(z2>z) and x<(x2-x1)*(z-z1)/(z2-z1)+x1:c=not c
    return c
for o in sorted(out,key=lambda o:-o[2]):
    o.append(next((g[0]+':'+str(g[2] if len(g)>2 else '') for g in P if inp(g[1],o[0],o[1])),''));print(o)
json.dump(out,open(S+'cerv.json','w'))
