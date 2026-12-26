# auttz.py [zapis] : zpevněná plocha pod auty a kolem nich (do 6 m, souvisle od auta), kde podrobné ortofoto není zelené; auta v zeleni bez zpevněné plochy ven
import json,sys,numpy as np,functools
from PIL import Image,ImageFile
from collections import Counter
ImageFile.LOAD_TRUNCATED_IMAGES=True
Z='/home/user/Claud/zlin3d/';B='zaloha64/p3/';J=json.load(open(B+'zlin_auta.json'));A=np.array(J['a'],float).reshape(-1,4);I0=Image.open(B+'zlin_povrch.png');I1=Image.open(B+'zlin_zapad_povrch.png');P0=np.array(I0);P1=np.array(I1)
@functools.lru_cache(40)
def dl(a,b):   # podíl zelených a jas v buňkách 2 m (125×125)
    try:t=np.asarray(Image.open(f'hi/{a}_{b}.jpg').convert('RGB').resize((2000,2000))).astype('f4')
    except Exception:return None
    s=t.sum(2);g=((2*t[...,1]-t[...,0]-t[...,2])/(s+1)>.045);f=lambda q:q.reshape(125,16,125,16).mean((1,3));return f(g.astype('f4')),f(s),t,g
def bun(i,j):   # řádek i: z=-6800+2i, sloupec j: x=-7250+2j
    x,z=-7250+2*j+1,-6800+2*i+1;a,b=x//250,z//250;d=dl(a,b)
    if d is None:return 1,0
    u,v=(z-b*250)//2,(x-a*250)//2;return float(d[0][u,v]),float(d[1][u,v])
def cti(i,j):return P1[i,j] if j<1875 else P0[i,j-1875] if 0<=i<5000 and j<5625 else 0
def pis(i,j):
    if j<1875:P1[i,j]=1
    else:P0[i,j-1875]=1
R=json.load(open('autt.json'));c=Counter();zm=set();ven=[]
for q,x,z,n,g in R:
    if g<0:continue
    th=np.radians(A[q,2]);x,z=A[q,0]/10,A[q,1]/10;ca,sa=np.cos(th),np.sin(th);u,v=np.meshgrid(np.arange(-2.1,2.2,.2),np.arange(-.85,.9,.2));X=(x+ca*u-sa*v).ravel();Q=(z+sa*u+ca*v).ravel()
    a,b=int(x//250),int(z//250);d=dl(a,b)
    ff=d[3][np.clip(((Q-b*250)*8).astype(int),0,1999),np.clip(((X-a*250)*8).astype(int),0,1999)].mean()
    if ff>.5 and g>.3:c['v zeleni – ven']+=1;ven.append(q);continue
    if g>=.6:c['nejasné']+=1;continue
    F=set(zip(((Q+6800)//2).astype(int).tolist(),((X+7250)//2).astype(int).tolist()));fr=list(F);sn=set(F);k=0
    for i,j in F:
        if cti(i,j)>=4:zm.add((i,j))
    while fr:
        i,j=fr.pop()
        for di,dj in((0,1),(1,0),(0,-1),(-1,0)):
            e=(i+di,j+dj)
            if e in sn or not(0<=e[0]<5000 and 0<=e[1]<5625) or np.hypot(-7249+2*e[1]-x,-6799+2*e[0]-z)>6.5 or cti(*e)<4:continue
            sn.add(e);gg,ss=bun(*e)
            if gg<.25 and ss>70:zm.add(e);fr.append(e)
    c['zpevněno']+=1
print(dict(c),'buněk',len(zm),'=',len(zm)*4,'m²')
for e in zm:pis(*e)
# dírky: jednotlivá zelená buňka obklopená ze 3 stran změnou
if 'zapis' in sys.argv:
    for im,P,f in((I0,P0,'zlin_povrch.png'),(I1,P1,'zlin_zapad_povrch.png')):
        o=Image.fromarray(P,'P');o.putpalette(im.getpalette());o.save(Z+f,optimize=True)
    m=np.ones(len(A),bool);m[ven]=False;J['a']=[int(v) for v in np.array(J['a']).reshape(-1,4)[m].ravel()];json.dump(J,open(Z+'zlin_auta.json','w'),separators=(',',':'));print('zapsáno, aut',m.sum())
json.dump(ven,open('auttven.json','w'))
