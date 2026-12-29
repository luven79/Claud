# Tyršovo nábřeží podle ortofota: osa a šířka vozovky, chodník u řeky, cyklopruh, značení. Lze spouštět opakovaně.
import json,numpy as np,math
F='/home/user/Claud/zlin3d/';S=json.load(open(F+'zlin_sirky.json'));Z=json.load(open(F+'zlin_znaceni.json'))
z=np.load('/tmp/claude-0/s/296628641854/scratchpad/tyr.npz');P,s=z['P'],z['s']
f=lambda t:np.array([np.interp(t,s,P[:,k]) for k in(0,1)])
def fr(q,o,h=4):
    d=f(min(q+h,s[-1]))-f(max(q-h,0));d/=np.hypot(*d);return f(q)+o*np.array([-d[1],d[0]])
def cara(tab,a,b,kr=4):
    q=np.r_[np.arange(a,b,kr if b>a else -kr),b];X,Y=zip(*tab);return [fr(t,np.interp(t,X,Y)) for t in q]
fl=lambda p:[round(float(v),2) for q in p for v in q]
W=[(0,0),(12,-.4),(35,-.4),(45,.6),(55,1.2),(142,1.3),(160.5,1.1)]
C=[(160.5,-.4),(175,-1),(193,-1.2),(200,-1.4),(225,-1.7),(245,-1.2),(262,-1),(272,-1.1),(283,-1.7),(312,-2.3),(330,-2),(355,-1.9),(390,-1.9),(400,-1.7),(420,-1.3),(440,-1.2),(485,-1.3),(500,-1.6),(525,-1.8),(560,-1.8),(600,-2),(640,-1.9),(655,-1.6),(662,-1),(672,0),(688,0)]
E=[(688,0),(696,-.4),(736,-.4),(746,0),(770,.2),(817,0)]
K=s[[np.argmin(np.hypot(*(P-np.array(p)).T)) for p in((-303.4,-233.4),(-187.7,-307),(170.5,-449.1))]];print('uzly',K)
CY=[(690,3.9),(735,3.9),(748,4.6)]
mine={3595,3603,3696,3973,3942,1014,3679,3608}
S['ox']=[e for e in S['ox'] if e[0] not in mine]
S['ox']+=[[3595,-433.4,-191.5,0,8.4,[fl(cara(W,0,K[0]))]],
 [3603,-187.7,-307,0,[6,8.4],[fl(cara(C,K[1],160.5)),fl(cara(W,160.5,K[0]))]],
 [3696,170.5,-449.1,0,6,[fl(cara(C,K[2],K[1]))]],
 [3973,297.7,-496.3,0,[6,4.8],[fl(cara(E,s[-1],740)),fl(cara(E,740,K[2]))]],
 [3942,174.4,-438.1,0,3.2,[[174.4,-438.1]+fl([fr(686,6)])+fl(cara(CY,691,733))]],
 [1014,224.8,-467.8,0,3.2,[fl(cara(CY,733,748))]],
 [3679,174.4,-438.1,0,2.6,[[174.4,-438.1,169.9,-435.4]+fl([fr(662,2.6)])]],
 [3608,-197.6,-298.6,0,0,[[-185,-303.1,-160.8,-277.8,-158.7,-276.1,-154.8,-274.1]]]]
S.setdefault('o',{});S['o']['d3603']=[-1,0,999];S['o']['d3696']=[-1,24,999]
S['sw']={'d3603':2.4,'d3696':2.4};S['je']={'d3603':1,'d3696':1}
pad=['#a39a92',fl([fr(262.4,4),fr(262.4,5.2),fr(264,6.4),fr(267,6.9),fr(267,4)])]
S['pl']=[e for e in S['pl'] if not(abs(e[1][0]-pad[1][0])<1.5 and abs(e[1][1]-pad[1][1])<1.5)]+[pad]
json.dump(S,open(F+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False)
# značení
def pr(x,y):
    b=(9e9,0,0)
    for i in range(len(P)-1):
        a=P[i];ab=P[i+1]-a;L=np.hypot(*ab);t=((x-a[0])*ab[0]+(y-a[1])*ab[1])/L;tt=min(max(t,0),L);d=np.hypot(*(np.array([x,y])-a-ab/L*tt));o=(-(x-a[0])*ab[1]+(y-a[1])*ab[0])/L
        if d<b[0]:b=(d,s[i]+tt,o)
    return b
def moje(e):
    q=np.cumsum(np.array(e[1:],float).reshape(-1,2),0)/20
    if not(-440<q[:,0].min()<300 and -510<q[:,1].min()<-180):return False
    a,b=pr(*q[0]),pr(*q[-1]);return a[0]<6.5 and b[0]<6.5 and 35<a[1]<760 and 35<b[1]<760
n0=len(Z['l']);Z['l']=[e for e in Z['l'] if not moje(e)];print('odebráno',n0-len(Z['l']))
def L(w,p):
    q=np.round(np.array(p)*20).astype(int);d=np.diff(q,axis=0);Z['l'].append([w,*q[0].tolist(),*d.reshape(-1).tolist()])
B=[(42,3.5),(48,2.6),(52,2.1),(60,1.9),(100,2),(115,2.3),(125,2.6),(140,2.9),(150,2.8),(160.3,2.6)]
L(20,cara(B,42,160.3));L(20,[fr(160.4,2.5),fr(160.4,4.7)])
D=[(50,3.6),(72,3.7),(92,3.5),(104,3.7),(118,3.9),(130,4.2),(148,4),(158,3.8)]
for q in np.arange(51,158,4):L(12,cara(D,q,q+1))
for q in np.arange(161,184,1.):L(30,cara([(161,.4),(172,.5),(184,.25)],q,q+.5))
# solo pruh pro kola u řeky na východě
L(20,cara([(690,2.1),(710,2.25),(735,2)],690,737))
for q in (691,697,701,709,721,728):L(12,cara(CY,q,q+1))
for o in(-1.9,-1.1,-.3,.5,1.3):L(28,cara([(0,o),(900,o)],732.6,737.4))
# piktogram kola (protisměr cyklistů, směr na východ) – polohy ze snímku
def kolo(q,o):
    T=lambda u,v:fr(q+u,o+v,6)
    for u in(-.42,.42):L(7,[T(u+.26*math.cos(a),.1+.26*math.sin(a)) for a in np.linspace(0,2*math.pi,9)])
    L(7,[T(-.42,.1),T(-.12,-.28),T(.3,-.28),T(.42,.1)]);L(7,[T(-.12,-.28),T(.02,.1),T(.3,-.28)]);L(7,[T(.3,-.28),T(.26,-.42),T(.42,-.44)])
    for u in(1,1.4):L(9,[T(u,-.36),T(u+.3,0),T(u,.36)])
KO=[(196,1.1),(236,.9),(254.5,1),(262.5,1.2),(273,.6),(315.5,-.1),(350.5,-.2),(369.5,.1),(377.5,.2),(395.5,.5),(431,.8),(440,.9),(450,.9),(476,.8),(531.5,.6),(543.5,.6),(551,.6),(559.5,.6),(569,.6),(579,.6),(587,.6),(625.5,.5),(635,.5),(644.5,.5),(657.5,.8)]
for q,o in KO:kolo(q-.4,o)
json.dump(Z,open(F+'zlin_znaceni.json','w'),separators=(',',':'),ensure_ascii=False);print('čar',len(Z['l']))
