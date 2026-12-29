"""srafm.py – šrafy v pásu podél zadané osy (okolí se vymaže) -> zeb/sh.json, sm.jpg"""
import json,numpy as np,sraf as S,cv2
from PIL import Image,ImageDraw
from multiprocessing import Pool
P=[([(-7170.2,2382.5),(-7165.7,2395.2),(-7162.5,2404)],1.2),([(-575.1,627.5),(-564.7,624.3)],1.6),([(-211.2,410.8),(-206.6,415)],2.),([(224,479.6),(231,484)],1.4),([(475.6,-603.2),(482,-596),(489.5,-588.5)],1.1),
 ([(1586.2,-2470.5),(1592.2,-2467.8),(1597,-2465.2),(1601.2,-2459.6),(1604.8,-2453.2)],.8),([(1586.4,-2471.9),(1592.8,-2469.2),(1598,-2466.8),(1602.6,-2460.6),(1606.2,-2453.6)],.8),([(-849.5,-855.5),(-846.5,-850)],1.2)]
org=S.plocha
def job(a):
    i,(V,hw)=a;V=np.array(V);m=(V.min(0)+V.max(0))/2;h=max(13.,(V.max(0)-V.min(0)).max()/2+2)
    def pl(x,z,hh):
        I,C=org(x,z,hh);n=I.shape[0];k=np.zeros((n,n),'u1');q=((V-[x,z]+hh)/S.st).astype('i4');cv2.polylines(k,[q.reshape(-1,1,2)],False,1,int(2*(hw+.35)/S.st));k=k>0;I=I-np.median(I[k]);I[~k]=0;return I.astype('f4'),C
    S.plocha=pl;c=V[len(V)//2] if len(V)>2 else m;s,sc,a,lam=S.sraf(m[0],m[1],h,rs=max(2.,(V.max(0)-V.min(0)).max()/2-1),th=.3)
    I,C=org(m[0],m[1],h);A=np.clip(255*(C/255)**.52,0,255).astype('u1');im=Image.fromarray(A).resize((480,480));d=ImageDraw.Draw(im);k=240/h
    for t in s:d.line([((t[0]-m[0]+h)*k,(t[1]-m[1]+h)*k),((t[2]-m[0]+h)*k,(t[3]-m[1]+h)*k)],fill=(255,0,0),width=2)
    d.text((3,3),f'{i} l{lam:.2f}',fill=(255,255,0));return [300+i,float(lam),float(a),[[round(float(v),2) for v in t] for t in s]],np.array(im)
with Pool(4) as p:R=p.map(job,list(enumerate(P)))
json.dump([r[0] for r in R],open('zeb/sh.json','w'));T=[r[1] for r in R];Image.fromarray(np.vstack([np.hstack(T[:4]),np.hstack(T[4:])])).save('sm.jpg',quality=88)
