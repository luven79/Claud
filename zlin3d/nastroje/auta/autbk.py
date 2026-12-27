import json,numpy as np,math,autg_f as g
from PIL import Image,ImageDraw
from multiprocessing import Pool
Q=np.load('autobn.npy');B=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)[:,:3]/[10,10,1]
def rh(a):t=math.radians(a[2]);c,s=math.cos(t),math.sin(t);return [np.array(a[:2])+[c*u,s*u] for u in(-1.5,0,1.5)]
def kol(a,b):return min(np.hypot(*(p-q)) for p in rh(a) for q in rh(b))<1.55
K=[];from collections import defaultdict
G=defaultdict(list)
def cl(a):return int(a[0]//6),int(a[1]//6)
for b in B:G[cl(b)].append(b)
for i in np.argsort(-Q[:,3]):
    q=Q[i]
    if q[3]<.7:break
    c=cl(q)
    if any(kol(q,b) for dx in(-1,0,1) for dz in(-1,0,1) for b in G.get((c[0]+dx,c[1]+dz),[])):continue
    G[c].append(q[:3]);K.append(i)
K=np.array(K);np.save('autbk.npy',Q[K]);print(len(K),(Q[K,3]>.93).sum(),(Q[K,3]>.85).sum())
P=78;R=5
def li(a):
    n,I=a;o=Image.new('RGB',(20*P,24*P));d=ImageDraw.Draw(o)
    for j,i in enumerate(I):
        x,z,w=Q[K[i],:3];t=g.vyr(x,z,R,P-2).point(lambda v:min(255,int((v/255)**.65*255)));e=ImageDraw.Draw(t);k=(P-2)/2/R;r=math.radians(w);c,s=math.cos(r),math.sin(r);e.polygon([((c*u-s*v+R)*k,(s*u+c*v+R)*k) for u,v in((-2.2,-.9),(2.2,-.9),(2.2,.9),(-2.2,.9))],outline=(255,255,0));o.paste(t,(j%20*P,j//20*P));d.text((j%20*P+2,j//20*P+1),str(i),fill=(0,255,0))
    o.save(f'bk_{n}.jpg',quality=85)
if __name__=='__main__':
    n=len(K)
    with Pool(4) as p:p.map(li,[(i//480,range(i,min(n,i+480))) for i in range(0,n,480)])
