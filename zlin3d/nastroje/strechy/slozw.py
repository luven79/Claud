# sloz.json → zlin_strechy.json: [[klíč x cm, klíč z cm, [[ring dm, y dm, [th, [p0,p1,q0,q1 cm, osa, konec, okap cm, sklon*1000]…]|0]…]]…]
import json,math,sys,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely import contains_xy
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,ns['G']]);gr=lambda x,z:GW[min(GW.shape[0]-1,max(0,int((z+6800)/2))),min(GW.shape[1]-1,max(0,int((x+7250)/2)))]
M={m[0]:m for m in json.load(open(S+'strd.json'))};R=json.load(open(S+'sloz.json'));out=[]
import re,importlib.util
sp=importlib.util.spec_from_file_location('sloz',S+'sloz.py');SL=importlib.util.module_from_spec(sp);sp.loader.exec_module(SL)
V='\n'.join(l for l in open(S+'r52_vydano.html').read().split('\n') if len(l)<20000)
_r=set();[_r.update(int(x) for x in g if x) for g in re.findall(r"i===(\d+)\b|\[(\d+),(?=['\[])|(?<![\d.])(\d+):(?= ?[\d.'\"\[{])|D\.b\[(\d+)\]|\"[a-z]\",(\d+)\]",V)]
KN=lambda p:(math.floor(p[2]*100+.5)+math.floor(p[3]*100+.5))*100+len(p)   # druhý roh + počet, ať je klíč jednoznačný
RUC=lambda i:i in _r   # čísla domů zmíněná v ručních úpravách
def fit(P):
    Q=P.buffer(-.6)
    if Q.is_empty:return None
    a,b,c,d=Q.bounds;X,Z=np.meshgrid(np.arange(a,c,.6),np.arange(b,d,.6));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z);X,Z=X[k],Z[k]
    if len(X)<20:return None
    Y=np.asarray(dsm(X,Z),float);md=np.median(Y);k=np.isfinite(Y)&(abs(Y-md)<6);X,Z,Y=X[k],Z[k],Y[k]
    if len(Y)<20 or np.percentile(Y,92)-np.percentile(Y,8)<1:return None
    r=SL.one((0,list(np.array(P.exterior.coords)[:-1].ravel()),{'t':1},X.tolist(),Z.tolist(),Y.tolist()))
    return r if r and r[3]<=.45 and r[3]<.65*r[1] else None
sk={};N=[0]*8;BYL=[]
def no(k):sk[k]=sk.get(k,0)+1
def pls(g):return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
def med(P):
    Q=P.buffer(-.5);Q=Q if not Q.is_empty else P;a,b,c,d=Q.bounds;X,Z=np.meshgrid(np.arange(a,c,.5),np.arange(b,d,.5));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z)
    if k.sum()<3:return None
    return float(np.nanmedian(dsm(X[k],Z[k])))
R+=[r for r in json.load(open(S+'slozr.json')) if not RUC(r[0])]
UG,UR=json.load(open(S+'slozug.json'));AA={r[0]:r for r in R};HID={}
ok=lambda r,t:(r[3]<=.42 and r[3]<.62*r[2] or r[3]<=.6 and r[3]<.35*r[2]) if t==1 else r[3]<=.45 and r[3]<.55*r[2]
ar=lambda i:Polygon(np.array(M[i][4]).reshape(-1,2)).buffer(0).area
for u in json.load(open(S+'slozu.json')):
    q=[u[0]]+UG[str(u[0])]
    if any(RUC(i) for i in q) or not(u[3]<=.42 and u[3]<.55*u[1]):continue
    w=[ar(i) for i in q];c=[(AA[i][3] if ok(AA[i],M[i][3]['t']) else AA[i][2]) if i in AA else .22 for i in q]
    if u[3]>.92*sum(a*b for a,b in zip(w,c))/sum(w):continue
    u[2]=u[1];R=[r for r in R if r[0] not in q]+[u];HID[u[0]]=q[1:]
print('celky',len(HID))
R+=[r for r in json.load(open(S+'slozn.json')) if r[0] not in HID and not RUC(r[0])]
NE=set(json.load(open(S+'sloz_ne.json')));R=[r for r in R if r[0] not in NE]   # kde je původní jednoduchá střecha blíž laseru (strpo3.py)
ST=json.load(open(S+'styly52.json'));SN=json.load(open(S+'styly53.json'))
for i,fl,cu,fi,th,K,uy,uf in sorted(R,key=lambda r:r[0]):
    m=M[i];t=1 if i in HID or not m[3] else m[3]['t'];rg=UR[str(i)] if i in HID else m[4]
    if not((fi<=.42 and fi<.62*cu or fi<=.6 and fi<.35*cu) if t==1 else fi<=.45 and fi<.55*cu):no('nepřesné');continue
    P=SL.cist(Polygon(np.array(rg).reshape(-1,2)));co,si=math.cos(th),math.sin(th);g=min(gr(*c) for c in P.exterior.coords)
    W=[Polygon([(p*co-q*si,p*si+q*co) for p,q in((r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3]))]) for r in K]
    o=sorted(range(len(K)),key=lambda k:-K[k][6]);G=[]
    for k in o:
        if G and K[G[-1][0]][6]-K[k][6]<1.2:G[-1].append(k)
        else:G.append([k])
    parts=[];used=Polygon()
    for q in G:
        A=unary_union([W[k].buffer(.02,join_style=2) for k in q]).intersection(P).difference(used);A=pls(A)
        if not A:continue
        b=max(A,key=lambda a:a.area);parts.append([b,min(K[k][6] for k in q),q]);used=unary_union([used,b])
    rest=[a for a in pls(P.difference(used))]
    for a in rest:
        nb=[p for p in parts if p[0].buffer(.1).intersects(a)];y=med(a);wide=not a.buffer(-.8).is_empty and a.area>6
        if nb:
            n=min(nb,key=lambda p:abs(p[1]-(y if y is not None else p[1])))
            if not wide or y is None or abs(n[1]-y)<.7 and not(a.area>25 and fit(Polygon(a.exterior))):
                u=unary_union([n[0].buffer(.06,join_style=2),a.buffer(.06,join_style=2)]).buffer(-.06,join_style=2).intersection(P)
                u=max(pls(u),key=lambda z:z.area,default=n[0]);n[0]=Polygon(u.exterior);continue
        if wide and y is not None and y-g>1.5:
            f=fit(Polygon(a.exterior)) if a.area>16 else None
            if f and min(k[6] for k in f[5])-g>1.6:parts.append([a,min(k[6] for k in f[5]),list(range(len(K),len(K)+len(f[5]))),f[4]]);K=K+f[5];sk['křídla navíc']=sk.get('křídla navíc',0)+1
            else:parts.append([a,y,[]])
    parts=[p for p in parts if p[0].area>3]
    if not parts or len(parts)>6:no('moc částí');continue
    cov=unary_union([p[0] for p in parts]).area/P.area
    if cov<.93:no('nepokryto');continue
    if any(p[1]-g<1.6 for p in parts if p[2]):no('okap nízko');continue
    parts.sort(key=lambda p:-p[0].area);L=[]
    for A,y,q,*t2 in parts:
        tt=t2[0] if t2 else th
        c=np.array(Polygon(A.exterior).simplify(.06).exterior.coords)[:-1]
        L.append([[round(v*10) for v in c.ravel()],round(y*10),[round(tt,5)]+[[round(v*100) for v in K[k][:4]]+[K[k][4],K[k][5],round(K[k][6]*100),round(K[k][7]*1000)] for k in q] if q else 0]+([1] if y-g>4 else []))
    N[len(L)]+=1;out.append([round(m[4][0]*100),round(m[4][1]*100),KN(m[4]),L]+[[[round(M[h][4][0]*100),round(M[h][4][1]*100),KN(M[h][4])] for h in HID[i]] if i in HID else 0]+([[ST[i][0],1 if ST[i][0]!=SN[i][0] else 0]] if ST[i][0] in('house','brick','panelak','panel','obec') or ST[i][0]!=SN[i][0] else []));BYL.append(i)
for i,st,h,md,r,A,cx,cz in json.load(open(S+'bezd.json')):   # ploché domy bez údaje: výška z laseru
    if i in BYL or i in NE or st not in('house','plain','shed','panel','panelak','obec') or r>=1.1 or abs(md-h)<=.8 or md<2 or RUC(i):continue
    m=M[i];g=min(gr(m[4][k],m[4][k+1]) for k in range(0,len(m[4]),2));out.append([round(m[4][0]*100),round(m[4][1]*100),KN(m[4]),[[[round(v*10) for v in m[4]],round((g+md)*10),0]],0,[st,1]]);sk['výška']=sk.get('výška',0)+1
import os
if os.path.exists(S+'vysk.json'):out+=json.load(open(S+'vysk.json'))   # [x,z,délka,posun cm]
json.dump(out,open('/home/user/Claud/zlin3d/zlin_strechy.json','w'),separators=(',',':'));json.dump(BYL,open(S+'slozi.json','w'))
import os;print(len(out),sk,'částí',N,os.path.getsize('/home/user/Claud/zlin3d/zlin_strechy.json'))
