import json,math,numpy as np,sys
from PIL import Image,ImageDraw
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
R=[(i,r[3]) for i,r in enumerate(json.load(open('/home/user/Claud/zlin3d/zlin_zapad.json'))['r']) if r[0]=='rail']
for i,l in R:
    L=sum(math.hypot(l[k+2]-l[k],l[k+3]-l[k+1]) for k in range(0,len(l)-3,2));print(i,round(L),l[:2],l[-2:])
# narovnané pásy: 9 px/m, šířka ±4,5 m, řádky po 190 m
import os
C={}
def tl(a,b):
    if (a,b) not in C:
        try:C[a,b]=np.array(Image.open(f'hi/{a}_{b}.jpg').convert('RGB').resize((2000,2000)))
        except Exception:C[a,b]=None
    return C[a,b]
def pix(x,z):
    o=np.zeros(x.shape+(3,),'u1');A=np.floor(x/250).astype(int);B=np.floor(z/250).astype(int)
    for a,b in set(zip(A.ravel().tolist(),B.ravel().tolist())):
        t=tl(a,b);m=(A==a)&(B==b)
        if t is not None:o[m]=t[((z[m]-b*250)*8).astype(int).clip(0,1999),((x[m]-a*250)*8).astype(int).clip(0,1999)]
    return o
A=json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'));CA=np.vstack([np.array(A['a']).reshape(-1,4)[:,:2],np.array(A['l']).reshape(-1,3)[:,:2]])/10
rows=[];K=7;W=260
for i,l in R:
    
    s=0;S=[]
    for k in range(0,len(l)-3,2):
        d=math.hypot(l[k+2]-l[k],l[k+3]-l[k+1]);S.append((s,l[k],l[k+1],(l[k+2]-l[k])/d,(l[k+3]-l[k+1])/d,d));s+=d
    for q in range(0,int(s)+1,W):
        t=q+np.arange(W*K)/K;v=(np.arange(9*K)-4.5*K)/K;X=np.full(t.shape,np.nan);Z=X.copy();U=X.copy();V=X.copy()
        for a,x,z,ux,uz,d in S:
            m=(t>=a)&(t<=a+d);X[m]=x+ux*(t[m]-a);Z[m]=z+uz*(t[m]-a);U[m]=ux;V[m]=uz
        ok=np.isfinite(X);X=np.nan_to_num(X);Z=np.nan_to_num(Z);U=np.nan_to_num(U);V=np.nan_to_num(V)
        im=pix(X[None]-V[None]*v[:,None],Z[None]+U[None]*v[:,None]);im[:,~ok]=0;p=Image.fromarray(im).point([int(255*(e/255)**.6) for e in range(256)]*3);dr=ImageDraw.Draw(p)
        for g in range(0,W,10):
            if ok[g*K]:dr.line([(g*K,0),(g*K,6)],fill=(255,255,0))
        for a,x,z,ux,uz,d in S:
            w=(CA[:,0]-x)*ux+(CA[:,1]-z)*uz;n=-(CA[:,0]-x)*uz+(CA[:,1]-z)*ux
            for e in np.flatnonzero((w>=0)&(w<=d)&(abs(n)<2.3)):
                g=(a+w[e]-q)*K
                if 0<=g<W*K:dr.ellipse([g-5,(n[e]+4.5)*K-5,g+5,(n[e]+4.5)*K+5],outline=(255,0,0),width=2)
        dr.text((3,8),f'{i} @{q}',fill=(0,255,255));rows.append(p)
print(len(rows))
n=26
for c in range(0,len(rows),n):
    o=Image.new('RGB',(W*K,min(n,len(rows)-c)*67))
    for e,p in enumerate(rows[c:c+n]):o.paste(p,(0,e*67))
    o.save(f'kow{c//n}.png')
