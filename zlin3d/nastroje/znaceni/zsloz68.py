# 2. stupeň: z kousků (znac/*.json) čisté značení -> znaceni.json ; python3 -I zsloz.py [kontrolní x,z,r …]
import json,math,glob,sys,os,numpy as np,collections
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/296628641854/scratchpad/';R=json.load(open(S+'cesty68.json'))
I=[]
for f in glob.glob(S+'znac/*.json'):g=f.replace('/znac/','/znac65/');h=f.replace('/znac/','/znac68/');I+=json.load(open(h if os.path.exists(h) else g if os.path.exists(g) else f))
OB=json.load(open(S+'objezdy.json'));RB={(1615,-2472):17.4,(540,-1785):21,(-772,-1189):12,(-444,-186):16,(-313,-98):18.5,(262,-105):16,(-5215,2097):15.5,(-5581,1648):17}
def ven(x,z):
    for (a,b),r in RB.items():
        if (x-a)**2+(z-b)**2<r*r:return True
    for e in OB:
        if abs(e['c'][0]-x)>60 or abs(e['c'][1]-z)>60:continue
        for P in e.get('isl',[]):
            if min(math.hypot(p[0]-x,p[1]-z) for p in P)<1.5 or (min(p[0] for p in P)-.6<x<max(p[0] for p in P)+.6 and min(p[1] for p in P)-.6<z<max(p[1] for p in P)+.6):return True
        for q in e.get('zeb',[]):
            if math.hypot((q[0]+q[2])/2-x,(q[1]+q[3])/2-z)<math.hypot(q[2]-q[0],q[3]-q[1])/2+1.5:return True
        for q in e.get('ma',[]):
            if abs((q[0]+q[4])/2-x)<2.5 and abs((q[1]+q[5])/2-z)<2.5:return True
    return False
# osy ulic po 4 m
AX=[];AD=[];AW=[];AO=[];AD2=[]
for r in R:
    if r[0] in('primary','secondary','tertiary','residential','unclassified','motorway','service') and r[1]>=3:
        l=r[3]
        for i in range(0,len(l)-3,2):
            L=math.hypot(l[i+2]-l[i],l[i+3]-l[i+1])
            if L<.2:continue
            n=max(1,int(L/4))
            for k in range(n+1):AX.append((l[i]+(l[i+2]-l[i])*k/n,l[i+1]+(l[i+3]-l[i+1])*k/n));AD.append(math.atan2(l[i+3]-l[i+1],l[i+2]-l[i])%math.pi);AW.append(r[1]);AO.append(r[4] or 0);AD2.append(math.atan2(l[i+3]-l[i+1],l[i+2]-l[i]))
AT=cKDTree(AX);AD=np.array(AD);AW=np.array(AW)
_p=[]
for _,q in json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av']:
    q=np.array(q,float).reshape(-1,2);q=np.vstack([q,q[:1]])
    for u,v in zip(q,q[1:]):_p.append(u+(v-u)*np.linspace(0,1,max(2,int(np.hypot(*(v-u))/1.5)+1))[:,None])
AW=np.where(cKDTree(np.vstack(_p)).query(np.array(AX))[0]<AW/2+2,np.maximum(AW,9.),AW)
da=lambda a,b:abs((a-b+math.pi/2)%math.pi-math.pi/2)
def osa(x,z,a):                               # nejmenší odchylka směru od ulic v okolí, šířka
    q=AT.query_ball_point((x,z),13)
    return min(((da(a,AD[i]),AW[i]) for i in q),default=(9,0))
wn=lambda w:.12 if w<.44 else .25 if w<.66 else round(w-.2,2)
rects=[];polys=[];zeb=[]
for r in I:
    if r['t']=='s':p=r['p'];r['c']=[(p[0]+p[2])/2,(p[1]+p[3])/2];r['l']=math.hypot(p[2]-p[0],p[3]-p[1]);r['w']=p[4];r['a']=math.atan2(p[3]-p[1],p[2]-p[0])%math.pi
I=[r for r in I if not ven(*r['c'])]
# --- A) skupiny souběžných širokých pruhů: přechody a šrafy
B=[r for r in I if (r['t'] in 'ra' and .26<=r['w']<=1.0 and 1.1<=r['l']<=6.8 and r['f']>.55 and r['k']>1.1) or (r['t']=='s' and .4<=r['w']<=.8 and 1.1<=r['l']<=5 and r['k']>1.2)]
T=cKDTree([r['c'] for r in B]);par=list(range(len(B)))
def fnd(i):
    while par[i]!=i:par[i]=par[par[i]];i=par[i]
    return i
for i,j in T.query_pairs(3.2):
    p,q=B[i],B[j]
    if da(p['a'],q['a'])>.16 or min(p['l'],q['l'])<.4*max(p['l'],q['l']):continue
    u,v=math.cos(p['a']),math.sin(p['a']);dx,dz=q['c'][0]-p['c'][0],q['c'][1]-p['c'][1];al=abs(dx*u+dz*v);pe=abs(-dx*v+dz*u)
    if .65<pe<1.75 and al<1.9 or pe<.35 and al<(p['l']+q['l'])/2+.8:par[fnd(i)]=fnd(j)
G=collections.defaultdict(list)
for i in range(len(B)):G[fnd(i)].append(B[i])
used=set();zg=[]
for g in G.values():
    if len(g)<3:continue
    a2=math.atan2(sum(math.sin(2*r['a'])*r['l'] for r in g),sum(math.cos(2*r['a'])*r['l'] for r in g))/2;u,v=math.cos(a2),math.sin(a2)
    P=sorted([(-r['c'][0]*v+r['c'][1]*u,r['c'][0]*u+r['c'][1]*v,r) for r in g],key=lambda t:t[0]);p0=np.array([p[0] for p in P]);al=np.array([p[1] for p in P]);k=np.median([r['k'] for r in g]);hl=np.array([p[2]['l']/2 for p in P])
    sl=np.polyfit(p0,al,1) if np.ptp(p0)>.5 else (0,al.mean())
    if abs(sl[0])>=.45 and np.ptp(p0)<1.5:sl=(0,al.mean())
    fi=np.polyval(sl,p0);lo_,hi_=np.percentile(al-hl-fi,20),np.percentile(al+hl-fi,80);ln=hi_-lo_;sl=(sl[0],sl[1]+(lo_+hi_)/2);res=np.abs((al-fi-(lo_+hi_)/2)) if ln<6.6 and np.median(hl)*2>.75*ln else np.zeros(1)
    pe=[p0[0]];cn=1
    for q in p0[1:]:
        if q-pe[-1]<.4:pe[-1]=(pe[-1]*cn+q)/(cn+1);cn+=1
        else:pe.append(q);cn=1
    pe=np.array(pe)
    dv,w0=osa(*np.mean([r['c'] for r in g],0),a2)
    d=np.diff(pe);d=d[(d>.7)&(d<1.6)]
    if not len(d):continue
    per=float(np.median(d))
    if abs(sl[0])<.45 and dv<.45 and 1.7<ln<6.6 and .8<per<1.4 and np.median(res)<.6 and k>1.15 and len(pe)>=4 and pe[-1]-pe[0]>2.7:
        n=int(round((pe[-1]-pe[0])/per))+1;per=(pe[-1]-pe[0])/max(1,n-1)
        if n>26:continue
        L=round(float(min(5,max(2.2,ln-.25))),2)
        zg.append((P,pe,sl,per,L,a2,n))
    if len(d) and zg and zg[-1][0] is P:used|={id(r) for r in g}
    elif k>1.2 and abs(sl[0])>=.3 and np.median(res)<.7 and dv>.2 and len(pe)>=4 and osa(*g[0]['c'],a2)[1]>=5.5:
        for r in g:rects.append((*r['c'],r['l']-.2,.45,a2))
        used|={id(r) for r in g}
ZC=np.array([[(pe[0]+pe[-1])/2*-math.sin(a)+np.polyval(sl,(pe[0]+pe[-1])/2)*math.cos(a),(pe[0]+pe[-1])/2*math.cos(a)+np.polyval(sl,(pe[0]+pe[-1])/2)*math.sin(a)] for P,pe,sl,per,L,a,n in zg])
for gi,(P,pe,sl,per,L,a2,n) in enumerate(zg):
    u,v=math.cos(a2),math.sin(a2);lo,hi=pe[0],pe[-1];m=(lo+hi)/2;cx,cz=ZC[gi]
    oth=[i for i in range(len(zg)) if i!=gi and math.dist(ZC[i],ZC[gi])<14 and da(zg[i][5],a2)<.3 and abs((ZC[i][0]-cx)*u+(ZC[i][1]-cz)*v)<3]
    q=[i for i in AT.query_ball_point((cx,cz),10) if da(a2,AD[i])<.45 and AW[i]>=5]
    if q and not oth:                         # zakrytá část (stín, auta): dotáhnout k okraji vozovky podle osy ulice
        i=min(q,key=lambda i:math.dist(AX[i],(cx,cz)));o=-AX[i][0]*v+AX[i][1]*u;A,B_=o-AW[i]/2+.55,o+AW[i]/2-.55
        while lo-per>=A and pe[0]-lo<7:lo-=per
        while hi+per<=B_ and hi-pe[-1]<7:hi+=per
    n=int(round((hi-lo)/per))+1
    for i in range(n):
        t=lo+i*per;w_=np.polyval(sl,t);rects.append((w_*u-t*v,w_*v+t*u,L,.5,a2))
    m=(lo+hi)/2;w_=np.polyval(sl,m);zeb.append([round(float(w_*u-m*v),2),round(float(w_*v+m*u),2),round(a2,3),round(float(hi-lo+.5),2),L])
# přechody ověřené okem, které zakryla auta: x, z středu, směr pruhů, rozsah napříč, délka pruhu
for x,z,a,E2,L in [(55.9,71.9,0.,9.3,3.5)]:
    n=int(E2)+1
    for i in range(n):t=-(E2-.5)/2+i*(E2-.5)/(n-1);rects.append((x-t*math.sin(a),z+t*math.cos(a),L,.5,a))
    zeb.append([x,z,a,E2,L])
# zbylé kousky uvnitř přechodů pryč
ZT=cKDTree([z[:2] for z in zeb]) if zeb else None
def vz(x,z):
    for i in ZT.query_ball_point((x,z),14):
        q=zeb[i];u,v=math.cos(q[2]),math.sin(q[2]);dx,dz=x-q[0],z-q[1]
        if abs(dx*u+dz*v)<q[4]/2+.15 and abs(-dx*v+dz*u)<q[3]/2+.6:return True
    return False
# --- D1) kandidáti na šipky: tenký dřík na jednom konci, široký hrot na druhém
from shapely.geometry import Polygon,Point,LineString
from shapely.strtree import STRtree
KS=[]
for r in I:
    if r['t']=='s' or 'q' not in r or r['t']=='r' and r['f']>.72 or vz(*r['c']) or len(r['q'])<10 or len(r['q'])>36:continue
    if not(3.0<=r['l']<=6.8 and .5<=r['w']<=2.3 and r['b']<.25 and r['k']>1.17 and .16<r['f']<.72):continue
    dv,w0=osa(*r['c'],r['a'])
    if dv>.2 or w0<5.5:continue
    P=Polygon(np.array(r['q']).reshape(-1,2)).buffer(0)
    if P.geom_type!='Polygon' or not .5<P.area<3.4:continue
    u=np.array([math.cos(r['a']),math.sin(r['a'])]);n=np.array([-u[1],u[0]]);c=np.array(r['c']);wd=[]
    for t in np.linspace(-.42,.42,9):
        q=c+u*t*r['l'];X=P.intersection(LineString([q-n*2,q+n*2]));wd.append(0 if X.is_empty else math.hypot(X.bounds[2]-X.bounds[0],X.bounds[3]-X.bounds[1]))
    a_,b_=np.mean(wd[:3]),np.mean(wd[-3:]);th,bi=min(a_,b_),max(wd[:4]) if a_>b_ else max(wd[-4:])
    if th>.5 or bi<1.5*max(th,.15) or bi<.5 or sum(v==0 for v in wd)>1:continue
    KS.append(r)
SK={id(r) for r in KS}
# přímé šipky: 5 m dlouhé uprostřed pruhu (po obou stranách 1,1–2,2 m souběžná čára); rozmazaný hrot sám nestačí
IT=cKDTree([r['c'] for r in I]);SA=[]
for r in I:
    if id(r) in SK or id(r) in used or r['t']!='r' or not(4.2<=r['l']<=5.7 and .44<=r['w']<=.8 and r['h']>.8 and r['k']>1.22):continue
    dv,w0=osa(*r['c'],r['a'])
    if dv>.16 or w0<5.5:continue
    c=np.array(r['c']);u=np.array([math.cos(r['a']),math.sin(r['a'])]);n=np.array([-u[1],u[0]]);sd=set();bad=False
    for i in IT.query_ball_point(c,10):
        q=I[i]
        if q is r or q['l']<1.2 or da(q['a'],r['a'])>.12:continue
        d=np.array(q['c'])-c;o=d@n;t=abs(d@u)
        if abs(o)<.35 and t>1.5 and not 4.<=q['l']<=5.9:bad=True
        if 1.05<abs(o)<2.3 and t-q['l']/2<5:sd.add(o>0)
    if bad or len(sd)<2:continue
    # směr: širší konec obrysu, jinak pravá strana ulice / jednosměrka
    dr=0
    if 'q' in r:
        Q=np.array(r['q']).reshape(-1,2)-c;t=Q@u;o=Q@n;A=np.ptp(o[t>.8]) if (t>.8).sum()>1 else 0;B=np.ptp(o[t<-.8]) if (t<-.8).sum()>1 else 0;dr=1 if A>B*1.15 else -1 if B>A*1.15 else 0
    i=min(AT.query_ball_point(r['c'],13),key=lambda i:math.dist(AX[i],r['c']));m=c-np.array(AX[i])
    if not dr:
        ow=AO[i];e=np.array([math.cos(AD2[i]),math.sin(AD2[i])])
        dr=(1 if (e@u)*ow>0 else -1) if ow else (1 if m@n>0 else -1)   # vpravo od osy ve směru jízdy (z roste k jihu)
    SA.append((r['c'],r['a'] if dr>0 else r['a']+math.pi,r['l']));SK.add(id(r))
stat0=len(SA)
# --- B) řetězení čar
C=[]
for r in I:
    if id(r) in used or id(r) in SK or r['t']=='a' or r['w']>.8 or r['l']<.45 or r['h']<.55 or r['k']<1.09 or (r['t']=='r' and r['f']<.62) or vz(*r['c']):continue
    if 'b' in r and r['b']>.35:continue
    u,v=math.cos(r['a'])*r['l']/2,math.sin(r['a'])*r['l']/2;x,z=r['c'];C.append(((x-u,z-v),(x+u,z+v),r))
E=np.array([e for c in C for e in c[:2]]);ET=cKDTree(E);best={}
for i,c in enumerate(C):
    L=c[2]['l']
    for s in(0,1):
        p=E[2*i+s];o=E[2*i+1-s];u=(p-o)/L;b=(1e9,None);mg=min(13,3+L*3)
        for j in ET.query_ball_point(p,mg):
            if j//2==i:continue
            q=E[j];q2=E[j^1];D=q-p;al=D@u;la=abs(-D[0]*u[1]+D[1]*u[0]);L2=np.linalg.norm(q2-q);u2=(q2-q)/L2
            if al<-.8 or la>.28+.035*al or u@u2<math.cos(.12+.012*max(al,0)+(.35 if min(L,L2)<1.6 else 0)+(.25 if al<.4 else 0)):continue
            if al>3+3*L2:continue
            t=max(al,0)+8*la+(abs(L-L2)*.3)
            if t<b[0]:b=(t,j)
        best[2*i+s]=b[1]
lk={i:j for i,j in best.items() if j is not None and best.get(j)==i};seen=set();CH=[]
for i in range(len(C)):
    if i in seen:continue
    e=2*i;vis={i}
    while e in lk and lk[e]//2 not in vis:e=lk[e]^1;vis.add(e//2)
    ch=[];cur=e
    while True:                               # vstup koncem cur, výstup cur^1
        ch.append((tuple(E[cur]),tuple(E[cur^1]),C[cur//2][2]));seen.add(cur//2);n=lk.get(cur^1)
        if n is None or n//2 in seen:break
        cur=n
    CH.append(ch)
def okraj(x,z,a):                             # (šířka nejbližší souběžné ulice, vzdálenost od její osy)
    q=[i for i in AT.query_ball_point((x,z),13) if da(a,AD[i])<.35]
    if not q:return 0,9
    i=min(q,key=lambda i:math.dist(AX[i],(x,z))-AW[i]/2);return AW[i],abs(-(x-AX[i][0])*math.sin(AD[i])+(z-AX[i][1])*math.cos(AD[i]))
lines=[];stat=collections.Counter()
for ch in CH:
    P=sum(c[2]['l'] for c in ch);gp=[math.dist(a[1],b[0]) for a,b in zip(ch,ch[1:])];L=P+sum(gp);n=len(ch);h=sum(c[2]['h']*c[2]['l'] for c in ch)/P;k=sum(c[2]['k']*c[2]['l'] for c in ch)/P;w=wn(float(np.median(np.repeat([c[2]['w'] for c in ch],[max(1,int(c[2]['l']*2)) for c in ch]))))
    pts=[p for c in ch for p in c[:2]];mid=ch[n//2][0];a=math.atan2(ch[-1][1][1]-ch[0][0][1],ch[-1][1][0]-ch[0][0][0]);dv,w0=osa(*mid,ch[n//2][2]['a']%math.pi)
    W,o=okraj(*ch[n//2][2]['c'],ch[n//2][2]['a'])
    if W<6.9 and not(o<W/2-.6 and k>1.2 and h>.82):continue
    # sloučit navazující kousky do čárek
    D=[]
    for c in ch:
        if D and math.dist(D[-1][-1],c[0])<.7:D[-1]+=[c[0],c[1]]
        else:D.append([c[0],c[1]])
    ln=[sum(math.dist(p,q) for p,q in zip(d,d[1:])) for d in D];g2=[math.dist(a[-1],b[0]) for a,b in zip(D,D[1:])]
    dash=False
    if len(D)>=3:
        md=float(np.median(ln));mg=float(np.median(g2));per=md+mg;ok=np.mean([abs(l-md)<.3*md+.3 for l in ln]);okg=np.mean([min(abs((g+md)/per-m) for m in(1,2,3))<.2 for g in g2])
        dash=ok>=.6 and okg>=.6 and md<8 and mg>.3 and P/L<.85 and(len(D)>=4 or(ok==1 and okg==1 and md>1))
    if dash and k>1.1 and h>.7 and (md>.9 or len(D)>=5) and (dv<.5 or md<1.2):
        for d,l in zip(D,ln):lines.append(([d[0],d[-1]],w));
        for a_,b_,g in zip(D,D[1:],g2):
            m=round((g+md)/per)
            if m in(2,3) and md>.9:
                for q in range(1,m):
                    c=[(a_[-1][i]+(b_[0][i]-a_[-1][i])*((q*per-md/2)/g)) for i in(0,1)];u=[(b_[0][i]-a_[-1][i])/g for i in(0,1)];lines.append(([(c[0]-u[0]*md/2,c[1]-u[1]*md/2),(c[0]+u[0]*md/2,c[1]+u[1]*md/2)],w))
        stat['přerušované']+=1;ch_ok=True
    elif P>=9 and P/L>.6 and h>.78 and k>1.12 and (dv<.4 or P>14):
        cur=[]
        for d in D:
            if cur and math.dist(cur[-1],d[0])<6:cur+=d
            else:
                if cur:lines.append((cur,w))
                cur=list(d)
        lines.append((cur,w));stat['plné']+=1;ch_ok=True
    elif P>=4.5 and P/L>.7 and h>.85 and k>1.25 and dv<.3 and w0>=6:lines+=[(d,w) for d in D];stat['krátké']+=1;ch_ok=True
    else:ch_ok=False
    if ch_ok:
        for c in ch:used.add(id(c[2]))
LM=[((p[0]+q[0])/2,(p[1]+q[1])/2) for l,w in lines for p,q in zip(l,l[1:])];LT=cKDTree(LM)
# --- C) příčné čáry
for r in I:
    if id(r) in used or r['t']!='r' or vz(*r['c']):continue
    if .3<=r['w']<=1. and 2.2<=r['l']<=14 and r['k']>1.2 and r['f']>.7 and r['h']>.8 and r['b']<.3:
        dv,w0=osa(*r['c'],(r['a']+math.pi/2)%math.pi)
        if dv<.25 and w0>=5.5 and (LT.query(r['c'])[0]<8 or ZT.query(r['c'])[0]<9):rects.append((*r['c'],r['l']-.2,.5 if r['w']>.45 else .25,r['a']));stat['stop']+=1
# --- D) šipky
LS=[LineString(l) for l,w in lines];TS=STRtree(LS);sip=[]
for r in KS:
    c=np.array(r['c']);u=np.array([math.cos(r['a']),math.sin(r['a'])]);n=np.array([-u[1],u[0]])
    near=[LS[i] for i in TS.query(Point(c).buffer(4.5)) if LS[i].length>2]
    near=[g for g in near if .7<g.distance(Point(c))<2.7 and da(math.atan2(g.coords[-1][1]-g.coords[0][1],g.coords[-1][0]-g.coords[0][0]),r['a'])<.3]
    if not near:continue
    ax=LineString([c-u*13,c+u*13]);bad=False
    for i in TS.query(ax.buffer(.6)):
        g=LS[i];q=np.array(g.coords);o=(q-c)@n;t=(q-c)@u
        if np.abs(o).max()<.55 and np.abs(t).min()<12 and np.ptp(t)>1.:bad=True;break
    if not bad:sip.append(r)
for c,a,L in SA:
    u,v=math.cos(a),math.sin(a);h=L/2;f=lambda s,o:[round(c[0]+u*s-v*o,2),round(c[1]+v*s+u*o,2)]
    polys.append(sum([f(-h,-.1),f(h-1.5,-.1),f(h-1.5,-.36),f(h,0),f(h-1.5,.36),f(h-1.5,.1),f(-h,.1)],[]))
for r in sip:polys.append(r['q'])
if sip:
    AP=[Polygon(np.array(r['q']).reshape(-1,2)).buffer(.25) for r in sip];AS=STRtree(AP);nl=[]
    for (l,w),g in zip(lines,LS):
        if g.length<7.5 and any(AP[i].intersection(g).length>.45*g.length for i in AS.query(g)):continue
        nl.append((l,w))
    lines=nl
    rects=[r for r in rects if not any(AP[i].contains(Point(r[0],r[1])) for i in AS.query(Point(r[0],r[1])))]
stat['šipky']=len(sip);stat['přímé']=len(SA);stat['přechody']=len(zeb)
def dp(P,t):
    if len(P)<3:return P
    a,b=np.array(P[0]),np.array(P[-1]);d=b-a;L=np.linalg.norm(d) or 1;q=np.array(P)-a;e=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/L;i=int(e.argmax())
    return [P[0],P[-1]] if e[i]<t else dp(P[:i+1],t)[:-1]+dp(P[i:],t)
out=[[w]+[round(v,2) for p in dp(l,.13) for v in p] for l,w in lines]
json.dump(dict(l=out,r=[[round(float(v),3) for v in r] for r in rects],p=polys,z=zeb),open(S+'znaceni68.json','w'))
print(dict(stat),'čar',len(out),'obdélníků',len(rects),'bodů čar',sum(len(l)//2 for l in out),'%.1f km'%(sum(math.dist(p,q) for l,w in lines for p,q in zip(l,l[1:]))/1000))
from PIL import Image,ImageDraw
for n,t in enumerate(sys.argv[1:]):
    x,z,r=map(float,t.split(','));K=8;im=Image.new('RGB',(int(2*r*K),)*2)
    for i in range(int((x-r)//250),int((x+r)//250)+1):
        for j in range(int((z-r)//250),int((z+r)//250)+1):
            if os.path.exists(S+f'hi/{i}_{j}.jpg'):im.paste(Image.open(S+f'hi/{i}_{j}.jpg').convert('RGB').resize((2000,2000)),(round((i*250-x+r)*8),round((j*250-z+r)*8)))
    im=Image.fromarray((np.asarray(im)*.65).astype(np.uint8));d=ImageDraw.Draw(im);f=lambda X,Y:((X-x+r)*K,(Y-z+r)*K)
    for l in out:
        for i in range(1,len(l)-3,2):d.line([f(l[i],l[i+1]),f(l[i+2],l[i+3])],fill=(80,170,255) if l[0]<.2 else (255,200,60),width=2)
    for q in rects:
        if abs(q[0]-x)<r and abs(q[1]-z)<r:
            u,v=math.cos(q[4])*q[2]/2,math.sin(q[4])*q[2]/2;a,b=-math.sin(q[4])*q[3]/2,math.cos(q[4])*q[3]/2;d.polygon([f(q[0]+u+a,q[1]+v+b),f(q[0]-u+a,q[1]-v+b),f(q[0]-u-a,q[1]-v-b),f(q[0]+u-a,q[1]+v-b)],outline=(255,60,60))
    for p in polys:d.polygon([f(p[i],p[i+1]) for i in range(0,len(p),2)],outline=(80,255,80))
    im.save(S+f'z{n+1}.png')
