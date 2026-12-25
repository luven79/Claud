"""rezyz.py: rezy pro celé město → zlin_doplnky.json "kp" (díly se střechou z ploch)"""
import json,math,sys,numpy as np
from multiprocessing import Pool
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
import rezy
from rezy import D,one,MO
from jehl import _r
from plochy import r5
OK={'plain','panel','panelak','bata','obec','hbrick','kgrey','kbrick','house','brick','segment','kntb','zs','shed'}
f='/home/user/Claud/zlin3d/zlin_doplnky.json';J=json.load(open(f));key=lambda a:(r5(a[0]),r5(a[1]),(r5(a[2])+r5(a[3]))*100+len(a))
C={tuple(r[:3]) for r in json.load(open('/home/user/Claud/zlin3d/zlin_casti.json')) if r[3]==1}|{tuple(k[:3]) for k in J['k']}|{tuple(k[:3]) for k in J['kp'] if k[3]}|{tuple(k) for k in J['h2']}|{tuple(r[:3]) for r in json.load(open('/home/user/Claud/zlin3d/zlin_strechy.json')) if type(r[3]) is not int}
ZN={30645,25983,15698,1349,25978,32409}   # čísla jen v tabulkách měřítek, ne ruční fasády
A=[]
for i,d in D.items():
    if i not in MO or d[6] or d[2] not in OK or d[11] or key(d[1][0]) in C or i in _r and i<15000 and i not in ZN:continue
    P=Polygon(np.array(d[1][0]).reshape(-1,2)).buffer(0).area
    if P<40:continue
    A.append(i)
print(len(A))
def safe(i):
    try:return one(i)
    except Exception as e:return None
with Pool(4) as p:R=[r for r in p.imap_unordered(safe,A,8) if r and r[1] is not None]
NE=set(json.load(open('rezy_ne.json'))) if __import__('os').path.exists('rezy_ne.json') else set()
VYS=lambda r:r[7]>1.2   # model je celý nad laserem – stromy to způsobit nemohou
PL=lambda r:Polygon(np.array(D[r[0]][1][0]).reshape(-1,2)).buffer(0).area
G=[r for r in R if r[0] not in NE and r[1]>.55 and r[2]<.6*r[1] and r[1]-r[2]>.3 and r[3]<=34 and r[4]/r[3]>14 and (VYS(r) or r[3]>1 and PL(r)>=(45 if D[r[0]][2]=='brick' else 80))]
from shapely import STRtree
from shapely.geometry import Point
TP=[Polygon(np.array(q[1][0]).reshape(-1,2)).buffer(1.2) for q in D.values() if len(q[1][0])>=6];TR=STRtree(TP);dsm=rezy.dsm
def stromy(i,L):
    P=Polygon(np.array(D[i][1][0]).reshape(-1,2)).buffer(0);q=[P.buffer(1.8).exterior.interpolate(t,True) for t in np.linspace(0,1,80)] if P.geom_type=='Polygon' else []
    if not q:return True
    v=np.asarray(dsm(np.array([a.x for a in q]),np.array([a.y for a in q])),float);ys=sorted(m[1] if m[0]=='f' else m[5] for _,m,_ in L);y=ys[len(ys)//2]
    b=np.array([any(TP[j].contains(a) and TP[j].symmetric_difference(P).area>1 and not TP[j].contains(P) for j in TR.query(a)) for a in q]);return float(((v>y-.8)&~b).mean())>(.12 if P.area<250 else .3)
G=[r for r in G if (VYS(r) or not stromy(r[0],r[6])) and (VYS(r) or D[r[0]][2]!='house' or r[2]<.42)]
G0=np.load('t5/G0.npy');gz=lambda x,z:float(G0[int(np.clip((z+6800)/2,0,G0.shape[0]-1)),int(np.clip((x+7250)/2,0,G0.shape[1]-1))])
def stoji(r):
    # laser musí v půdorysu ukázat stavbu (jinak je to novostavba nebo odstraněná stavba)
    P=Polygon(np.array(D[r[0]][1][0]).reshape(-1,2)).buffer(0);x,z=P.representative_point().coords[0];y=max((m[1] if m[0]=='f' else m[5]) for _,m,_ in r[6]);return y-gz(x,z)>1.7
G=[r for r in G if stoji(r)]
print('zlepší',len(G),'m2',round(sum(r[4] for r in G)),'dílů',sum(r[3] for r in G));json.dump(G,open('rezy.json','w'))
N=[]
def pul(P,u,ax,s,c):
    w=(-u[1],u[0]);n,t=(u,w) if ax==0 else (w,u);B=1e4;d=-B if s==0 else B;f=lambda a,b:(n[0]*a+t[0]*b,n[1]*a+t[1]*b);x,z=P.centroid.coords[0];m=t[0]*x+t[1]*z
    return P.intersection(Polygon([f(c,m-B),f(c,m+B),f(c+d,m+B),f(c+d,m-B)]))
def bez_der(q,u):
    """díl kolem dvora se rozřízne středem dvora, ať dvůr zůstane volný"""
    O=[]
    for g in(q.geoms if hasattr(q,'geoms') else [q]):
        if g.geom_type!='Polygon':continue
        D_=[h for h in g.interiors if Polygon(h).area>1]
        if not D_:O.append(g);continue
        x,z=Polygon(D_[0]).centroid.coords[0];c=x*u[0]+z*u[1]
        for s in(0,1):O+=bez_der(pul(g,u,0,s,c),u)
    return O
for i,e0,e1,n,area,U,L,_dv in G:
    d=D[i];P=Polygon(np.array(d[1][0]).reshape(-1,2),[np.array(h).reshape(-1,2) for h in d[1][1:]]).buffer(0);TL=[];W=lambda p:(p[0],p[1])
    for RZ,m,_ in L:
        q=P
        for f_,ax,s,c in RZ:q=pul(q,U[f_],ax,s,c)
        for g in bez_der(q,U[0]):
            if g.geom_type!='Polygon' or g.area<2.5:continue
            g=Polygon(g.exterior).simplify(.08);c=np.array(g.exterior.coords)[:-1]
            if len(c)<3:continue
            o=[W(p) for p in c];rg=[r5(t) for p in o for t in p]
            if m[0]=='f':TL.append([rg,round(m[1]*100),0]);continue
            nm,f_,ax,l0,l1,e,s=m;uu=U[f_];mid=(l0+l1)/2;T=(lambda p:p[0]*uu[0]+p[1]*uu[1]) if ax==0 else (lambda p:-p[0]*uu[1]+p[1]*uu[0]);h=(lambda p:e+s*min(T(p)-l0,l1-T(p))) if nm=='s' else (lambda p:e+s*(T(p)-l0))
            hs=[g] if nm=='p' else [pul(g,uu,ax,0,mid),pul(g,uu,ax,1,mid)]
            y=min(h(p) for p in c);V=[];VI={};FL=[];WL=[]
            def vi(p,t):
                X,Z=W(p);k=(r5(X-o[0][0]),r5(Z-o[0][1]),round((t-y)*100))
                if k not in VI:VI[k]=len(V)//3;V.extend(k)
                return VI[k]
            for q2 in hs:
                for g2 in(q2.geoms if hasattr(q2,'geoms') else [q2]):
                    if g2.geom_type=='Polygon' and g2.area>.05:FL.append([vi(p,h(p)) for p in list(g2.exterior.coords)[:-1]])
            for p,t in zip(c,np.roll(c,-1,0)):
                pts=[p,t]
                if nm=='s' and (T(p)-mid)*(T(t)-mid)<-1e-6:k=(mid-T(p))/(T(t)-T(p));pts=[p,p+(t-p)*k,t]
                for a,b in zip(pts,pts[1:]):
                    ha,hb=h(a)-y,h(b)-y
                    if max(ha,hb)<.06:continue
                    WL.append([vi(a,y),vi(b,y)]+([vi(b,h(b)),vi(a,h(a))] if min(ha,hb)>.03 else [vi(b,h(b))] if hb>ha else [vi(a,h(a))]))
            TL.append([rg,round(y*100),0,[V,FL,WL,0]])
    for q in TL:
        x,z=np.array(q[0]).reshape(-1,2).mean(0)/100;hh=q[1]/100-gz(x,z);A_=Polygon(np.array(q[0]).reshape(-1,2)/100).buffer(0).area;q[2]=(d[2] if hh>4.2 or hh>2.9 and A_>70 or d[2]=='brick' and hh>2.3 else 'plain')
    TL=[q for q in TL if d[2]!='brick' or q[1]/100-gz(*(np.array(q[0]).reshape(-1,2).mean(0)/100))>1.3] or TL
    TL.sort(key=lambda q:-Polygon(np.array(q[0]).reshape(-1,2)).buffer(0).area)
    N.append([*key(d[1][0]),0,0,TL])
J['kp']=[k for k in J['kp'] if k[3]]+N;json.dump(J,open(f,'w'),separators=(',',':'),ensure_ascii=False);print('kB',len(json.dumps(N,separators=(',',':')))//1000)
