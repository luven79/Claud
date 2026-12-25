"""leszam.py: zámek Lešná po částech (laser DMP + ortofoto) → zlin_doplnky.json klíč "kp" """
import json,math,numpy as np
from shapely.geometry import Polygon
from skel import norm,kostra
from plochy import plochy,r5
D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))};X,Z,A=3695,-5195,np.radians(41);c,s=np.cos(A),np.sin(A);v=np.load('les.npy');R0=D[15780][1][0]
W=lambda u,w:(X+u*c-w*s,Z+u*s+w*c)
def at(u,w):
    a,b=int((w+22)*2),int((u+32)*2);return v[a,b] if 0<=a<v.shape[0] and 0<=b<v.shape[1] else np.nan
# u0,u1,w0,w1, okap, sklon, seříznutí (m od okapu), které strany mají štít (S=w0, J=w1, Z=u0, V=u1), okna
PART=[(-26.3,-15,-6.6,14,88.6,1.05,None,'SJ',1),(-15.4,-5,-3.6,10.6,88.6,.8,None,'ZV',1),(-6.6,-.6,-6.2,10.6,88.6,1.9,None,'SJ',1),(-1.2,14,-6,10.6,88.9,1.05,5.0,'ZV',1),(6.6,13.2,4,14.2,87.4,1.75,None,'J',1),(11.5,21,-11.2,12.2,87.4,1.0,None,'SJ',1),
 (-15,-6.6,-6.4,-3.4,83.8,0,None,'',1),(-7.6,-.6,-12.8,-6,78.3,0,None,'',0),(11.4,23.4,-13.4,-11,80.6,0,None,'',0),(-13.8,7,10.5,13.2,79.2,0,None,'',0),(-5.4,-2.4,13,15.9,78.2,0,None,'',0),(20.8,23.6,-2.2,3.2,86.5,.9,None,'V',1)]
def mod(u,w,PP=None):
    h=np.nan
    for u0,u1,w0,w1,e,k,cap,st,ok in (PP or PART):
        if u0<=u<=u1 and w0<=w<=w1:
            d=[]
            if 'S' not in st or not k:d.append(w-w0)
            if 'J' not in st:d.append(w1-w)
            if 'Z' not in st:d.append(u-u0)
            if 'V' not in st:d.append(u1-u)
            y=e+k*min(min(d),cap or 99);h=np.nanmax([h,y])
    return h

C=[(u,w,at(u,w)) for u in np.arange(-27,24,1.) for w in np.arange(-13,16,1.)];C=[q for q in C if q[2]==q[2] and q[2]>82 and not math.hypot(q[0]-9,q[1]+8)<3.6 and mod(q[0],q[1])==mod(q[0],q[1])]
err=lambda PP:sum(min(abs(mod(u,w,PP)-h),4) for u,w,h in C)/len(C)
B=[list(p) for p in PART];b=err(B)
for st in(.8,.4,.2):
    for it in range(4):
        for p in B:
            if not p[5]:continue
            for h,d in((4,st),(5,st*.25),(6,st),(0,st),(1,st),(2,st),(3,st)):
                if p[h] is None:continue
                for s_ in(1,-1):
                    o=p[h];p[h]=round(o+s_*d,2)
                    if p[4]<86.5 or p[5]<.3 or p[5]>2 or p[1]-p[0]<5.5 or abs(p[0]-PART[B.index(p)][0])>1.4 or abs(p[1]-PART[B.index(p)][1])>1.4 or abs(p[2]-PART[B.index(p)][2])>1.4 or abs(p[3]-PART[B.index(p)][3])>1.4:p[h]=o;continue
                    n=err(B)
                    if n<b-1e-4:b=n
                    else:p[h]=o
print('chyba',err(PART),'→',b);[print(p) for p in B];PART=[tuple(p) for p in B];PART[3]=(-7,14.6,-7.2,10.0,88.9,1.05,5.0,'ZV',1)
P=[];tot=[];SEDA=[134,140,146];TAS=[176,84,54];KAM=[196,182,158]
# vikýřové štíty na jižní straně (ortofoto, opraveno o náklon střechy)
PART+=[(q-1.7,q+1.7,8.0,w,89.0,1.5,None,'J',1) for q,w in((-13.2,11.5),(-9.9,11.5),(2.3,10.9),(5.0,10.9))]
for u0,u1,w0,w1,e,k,cap,st,ok in PART:
    ring=[q for p in((u0,w0),(u1,w0),(u1,w1),(u0,w1)) for q in W(*p)];ring=[round(float(q),2) for q in ring]
    if not k:P.append([[r5(q) for q in ring],round(e*100),ok,0,KAM]);continue
    K=kostra(norm(Polygon(np.array(ring).reshape(-1,2))));F,E,_=K;g=[]
    for j,(h,f) in enumerate(F):
        if len(f)!=3:continue
        mid=(np.array(E[h][3])+E[h][4])/2-[X,Z];u,w=mid[0]*c+mid[1]*s,-mid[0]*s+mid[1]*c
        side='S' if abs(w-w0)<.1 else 'J' if abs(w-w1)<.1 else 'Z' if abs(u-u0)<.1 else 'V'
        if side in st:g.append((j,[(j-1)%4,(j+1)%4]))
    P.append([[r5(q) for q in ring],round(e*100),ok,list(plochy(K,ring,k,cap,g)),SEDA if k==1.7 else TAS]+([SEDA] if cap else []))
E_=[];g=np.zeros((22*2,26*2))
for w in np.arange(-14,16,2):
    l=''
    for u in np.arange(-27,25,2):
        m,q=mod(u,w),at(u,w);l+='%4s'%('.' if m!=m else '%+.0f'%(m-q));
        if m==m and q>79:E_.append(abs(m-q))
    print('%4d'%w,l)
print('průměr chyby',np.mean(E_))
for u,w,r,e,h in((9,-8,2.9,94.6,7.4),(-16.5,13.5,1.5,91.2,4.6)):   # kulatá věž a věžička
    n=14;ring=[round(float(q),2) for a in range(n) for q in W(u+r*math.cos(a*2*math.pi/n),w+r*math.sin(a*2*math.pi/n))];o=ring[:2];V=[];ov=1+.3/r;cu,cw=W(u,w)
    for a in range(n):
        x,z=ring[2*a:2*a+2];V+=[r5(cu+(x-cu)*ov-o[0]),r5(cw+(z-cw)*ov-o[1]),-15]
    V+=[r5(cu-o[0]),r5(cw-o[1]),round(h*100)];P.append([[r5(q) for q in ring],round(e*100),1,[V,[[a,(a+1)%n,n] for a in range(n)],[],0],TAS])
f='/home/user/Claud/zlin3d/zlin_doplnky.json';J=json.load(open(f));a=R0;J['kp']=[[r5(a[0]),r5(a[1]),(r5(a[2])+r5(a[3]))*100+len(a),'#d9cfb8','#a5432f',P]];json.dump(J,open(f,'w'),separators=(',',':'),ensure_ascii=False)
