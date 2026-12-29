"""srafc.py k n – šrafy nalezené sítí (srfnet.py): obkreslí je a sleduje dlouhé střední pásy dál -> zeb/sh{k}.json + výřezy"""
import json,sys,numpy as np,cv2,sraf as S
from PIL import Image,ImageDraw
A=np.load('srfk.npy');B=np.load('srfk2.npy')
P=[A[i][:2] for i in(6,14,23,31,38,41,56,57,67,96,114,123,153,166,174,176,185,190,220,222,226,244)]+[B[i][:2] for i in(11,20,21,32,33,34,36,37,39,40,41,43,45,54,55,56,63,67,78,86,87,96,98,104,105,107,110,113,116,118,128,139,140,144,148,164,174,175,177,180,181,183,189,217,236,237,239,240,244,252,257,266,269,273,274,290,293,295,297,312,331,372,391,397,402,406,407,411,418,422,424,426,437,451,459,460,461,476,485,488)]
k,n=map(int,sys.argv[1:]);O=[]
def uzel(x,z,a0=None):
    s,sc,a,l=S.sraf(x,z,10.,a0,rs=1.2);return [t for t in s if np.hypot((t[0]+t[2])/2-x,(t[1]+t[3])/2-z)<8.5],float(np.degrees(a)),l,sc
for i,(x,z) in list(enumerate(P))[k::n]:
    s,a,l,sc=uzel(x,z);R=list(s);
    if s:
        for sm in(1,-1):
            q=s;
            for _ in range(14):
                m=np.array([[(t[0]+t[2])/2,(t[1]+t[3])/2] for t in q])
                if len(m)<3:break
                d=np.linalg.svd(m-m.mean(0))[2][0]
                if _==0:d*=sm;D0=d
                elif d@D0<0:d=-d
                D0=d;e=m[np.argmax(m@d)];q,a2,l2,s2=uzel(e[0]+d[0]*4,e[1]+d[1]*4,a)
                if s2<.45*sc or not .85<l2/l<1.18:break
                nw=[t for t in q if all(np.hypot((t[0]+t[2]-r[0]-r[2])/2,(t[1]+t[3]-r[1]-r[3])/2)>.45*l for r in R)]
                if len(nw)<2:break
                R+=nw;a=a2;q=nw if len(nw)>2 else q
    h=16;I,C=S.plocha(x,z,h);im=Image.fromarray(np.clip(255*(C/255)**.52,0,255).astype('u1')).resize((384,384));d=ImageDraw.Draw(im)
    for t in R:d.line([((t[0]-x+h)*12,(t[1]-z+h)*12),((t[2]-x+h)*12,(t[3]-z+h)*12)],fill=(255,0,0),width=1)
    d.text((3,3),f'{i} {x:.0f},{z:.0f} l{l:.2f} n{len(R)}',fill=(255,255,0));im.save(f'zeb/sc_{i:03d}.png');O.append([i,float(l),[[round(float(v),2) for v in t] for t in R]])
json.dump(O,open(f'zeb/sh{k}.json','w'));print(len(P))
