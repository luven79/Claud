"""tb5.py [zapis] – třída T. Bati, x 225 až 1790: čáry, šipky, příčné čáry, přechody, zálivy a osa podle narovnaného ortofota"""
import sys,json,math
from tb1 import *
from tb3 import cesta
from tb4 import faze
R='/home/user/Claud/zlin3d/';N=json.load(open('zaloha75/zlin_znaceni.json'));SI=json.load(open('zaloha75/zlin_sirky.json'))
from scipy.spatial import cKDTree as K
s_=np.arange(0,2160,.25);T=K(np.c_[bod(s_,0*s_)])
def so(g):
    g=np.asarray(g,float).reshape(-1,2);d,i=T.query(g);px,pz=bod(s_[i],0*s_[i]);a,b=bod(s_[i],0*s_[i]+1);return s_[i],(g[:,0]-px)*(a-px)+(g[:,1]-pz)*(b-pz),d
S0,S1=575,2146
def body(l,k0=1):
    P=[];x=z=0
    for k in range(k0,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
    return P
# 1) staré čáry ve vozovce pryč (parkovací stání a cyklopruh na chodníku zůstávají)
def uvnitr(P,sev=-6.4,jih=6.4):
    s,o,d=so(P);m=(s>S0)&(s<S1-3)&(o>sev)&(o<jih);return m.mean()>.6
n=len(N['l']);N['l']=[l for l in N['l'] if not uvnitr(body(l))];a=len(N['p']);N['p']=[p for p in N['p'] if not uvnitr(body(p,0))]
r=np.array(N['r']).reshape(-1,5);s,o,d=so(r[:,:2]/20);ang=np.degrees(np.array(r[:,4]/1000.));m=(s>S0)&(s<S1)&(abs(o)<7.6)&(d<8)&(abs((ang+90)%180-90)<15);r=r[~m];print('ven',n-len(N['l']),a-len(N['p']),m.sum())
# přechody: 0,5 m pruhy po 1 m
def cara(w,s,o):
    s=np.atleast_1d(np.asarray(s,float));o=np.broadcast_to(np.asarray(o,float),s.shape);x,z=bod(s,o);q=np.round(np.c_[x,z]*20).astype(int);N['l'].append([int(round(w*100)),int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
nr=[]
def rov(s0,s1,o,w):
    x0,z0=bod(s0,o);x1,z1=bod(s1,o);nr.append([round(float(x0+x1)*10),round(float(z0+z1)*10),round(math.hypot(x1-x0,z1-z0)*20),round(w*100),round(math.atan2(z1-z0,x1-x0)*1000)])
for a,b,p,q in((611,614.9,-5.5,6.5),(746.2,750.1,-5.6,6.6),(916.2,920.3,-4.7,6.8),(938.5,942.6,-5,7),(1122,1126,-5.2,7.2),(1391.3,1395.3,-5.6,6.4),(1415,1419,-5.2,7.4),(1671.8,1676,-5.3,6.2),(2140.6,2143.6,-2.9,6.2)):
    for v in np.arange(p,q+.01,1.):rov(a,b,v,.5)
# podélné čáry
L={k:cesta(k) for k in 'CNJV'}
_e=L['N'][1];_e[L['N'][0]>1955]=-3.1
def plna(k,a,b,w):
    s,e,_,_=L[k];q=np.r_[np.arange(a,b,8),b];cara(w,q,np.interp(q,s,e))
def prer(k,a,b,D,P,w=.125,f=None):
    s,e,g,_=L[k];best=(-9,)
    if f is None:
        for p in np.arange(P*.975,P*1.026,P*.0025):
            v,h=faze(s,g,a,b,D,p);best=max(best,(v,h,p))
        v,h,P=best
    else:h=f;v=0
    q=a-((a-h)%P);n=0
    while q<b:
        c,d=max(q,a),min(q+D,b)
        if d-c>.8:rov(c,d,float(np.interp((c+d)/2,s,e)),w);n+=1
        q+=P
    print(k,a,b,D,round(P,2),'kontrast',round(float(v),3),'čárek',n)
for a,b in((575,609.2),(616.2,744.3),(766,914.5),(945,1121),(1145,1385.5),(1422.5,1671),(1698,2058)):plna('C',a,b,.25)
s,e,_,_=L['C'];q=np.arange(2058,2138.1,5);cara(.25,q,np.interp(q,s,e))
for a,b in((616.2,650.6),(766,799),(945,974),(1143,1180),(1422.5,1455),(1698,1742)):plna('N',a,b,.125)
for a,b,P in((575,609,9),(651,704,4.5),(704,745,9),(799,845,4.5),(845,914,9),(921,937,4.5),(974,1015,4.5),(1015,1121,9),(1127,1142,4.5),(1180,1240,4.5),(1240,1390,9),(1455,1500,4.5),(1500,1671,9),(1742,1800,4.5),(1800,1955,9)):prer('N',a,b,3,P)
prer('N',1972,2092,3,9,f=6)
for a,b in((575,609.2),(712,744.3),(891,914.5),(1338,1385.5),(1645,1671),(2105,2138)):plna('J',a,b,.125)
for a,b,P in((617,662,9),(662,712,4.5),(766,828,9),(828,891,4.5),(948,1070,9),(1128,1295,9),(1295,1338,4.5),(1470,1600,9),(1600,1645,4.5),(1698,2060,9),(2062,2105,4.5)):
    if b-a>150:
        for c in np.arange(a,b-1,(b-a)/round((b-a)/75)):prer('J',c,c+(b-a)/round((b-a)/75),3,P)
    else:prer('J',a,b,3,P)
prer('V',2062,2105,3,4.5);plna('V',2105,2138,.125)
# příčné čáry
for s,p,q in((609,0,6.6),(616.1,-5.6,.3),(744.4,.3,6.9),(914.7,.8,6.9),(944.8,-4.6,.8),(1385.6,.2,6.3),(1422.4,-5.2,.8),(2138.2,-3,6.1)):cara(.45,[s,s],[p,q])
# čárkované okraje u vyústění a zálivů
for a,b,o in((921,937.5,-5.15),(1127,1148,-5.3),(1396,1414,-5.6),(1677,1698,-5.8)):
    for c in np.arange(a,b-1,3):rov(c,c+1.5,o,.25)
for a,b,o in((998,1060,-5.55),(1489,1545,-4.95)):
    for c in np.arange(a,b,1.):rov(c,c+.5,o,.25)
# šipky: smer −1 západ, +1 východ; bok 'L'/'R' = k tomu odbočení
def poly(s,o,sm,V):
    P=[bod(s+sm*u,o+sm*v) for u,v in V];q=np.round(np.array(P,float)*20).astype(int);N['p'].append([int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
def sip(s,o,sm,bok=''):
    h=2.45;poly(s,o,sm,[(-h,-.075),(h-1.4,-.075),(h-1.4,-.27),(h,0),(h-1.4,.27),(h-1.4,.075),(-h,.075)])
    if bok:
        k=1 if bok=='R' else -1;poly(s,o,sm,[(u,k*v) for u,v in((-1.5,.07),(-1.05,.07),(-.35,.42),(-.35,.27),(.45,.6),(-.35,.93),(-.35,.72),(-.6,.6))])
Z=[(586,1.75,1,''),(601,1.75,1,''),(586,5,1,'R'),(601,4.95,1,'R'),(624,-4.4,-1,''),(639,-4.4,-1,''),(654,-4.4,-1,''),(624,-1.35,-1,''),(639,-1.35,-1,''),(654,-1.35,-1,''),(706.6,2.05,1,''),(721.5,2.05,1,''),(736.5,2.05,1,''),(721.5,5.3,1,'R'),(736.5,5.3,1,'R'),
 (774.5,-4.2,-1,''),(790,-4.25,-1,''),(805,-4.35,-1,''),(774.5,-1.2,-1,'L'),(790,-1.25,-1,'L'),(805,-1.35,-1,'L'),(874.2,1.95,1,'L'),(893.5,2.05,1,'L'),(909,2.2,1,'L'),(893.5,5.6,1,''),(953,-3.9,-1,'R'),(968,-4,-1,'R'),(983,-4.05,-1,'R'),(968,-1,-1,'L'),(983,-1,-1,'L'),
 (1080.5,2.1,1,'L'),(1097,2.1,1,'L'),(1112.5,2.1,1,'L'),(1080.5,5.4,1,''),(1155.5,-4.4,-1,'R'),(1170.5,-4.55,-1,'R'),(1185.5,-4.7,-1,'R'),(1155.5,-1.3,-1,''),(1170,-1.3,-1,''),(1185,-1.4,-1,''),(1342.5,1.5,1,'L'),(1342.5,5,1,''),
 (1431.5,-1,-1,''),(1447,-.85,-1,''),(1462,-.7,-1,''),(1447,-3.9,-1,'R'),(1664,2.1,1,'L'),(1704,-4.5,-1,'R'),(1724,-4.5,-1,'R'),(1744,-4.35,-1,'R'),(1704,-1.3,-1,'L'),(1724,-1.25,-1,'L'),(1744,-1.05,-1,'L'),
 (2099,-1.45,1,'L'),(2099,1.6,1,''),(2131,-1.6,1,'L'),(2131,1.6,1,''),(2131,5.05,1,'R')]
for q in Z:sip(*q)
# zastávky: rám, klikatá čára, nápis BUS na obou koncích
BUS=([[(0,0),(0,1),(.8,1),(1,.88),(1,.62),(.8,.5),(0,.5)],[(.8,.5),(1,.38),(1,.12),(.8,0),(0,0)]],[[(0,1),(0,.15),(.2,0),(.8,0),(1,.15),(1,1)]],[[(1,.9),(.8,1),(.2,1),(0,.85),(0,.65),(.2,.5),(.8,.5),(1,.35),(1,.15),(.8,0),(.2,0),(0,.1)]])
def zast(a,b,p,q):
    for l in([a,b,b,a,a],[p,p,q,q,p]),([a+2,a+2],[p,q]),([b-2,b-2],[p,q]):cara(.125,*l)
    n=4;u=np.linspace(a+2,b-2,n+1);cara(.125,u,[p if k%2 else q for k in range(n+1)])
    h=q-p;w=h*.24;m=h*.07
    for s0 in(a+.4,b-1.6):
        for k,G in enumerate(BUS):
            for c in G:
                x0=q-m-k*(w+m)-w*0;cara(.09,[s0+1.2-v*1.2 for u_,v in c],[x0-u_*w for u_,v in c])
zast(1016,1038,-8.2,-6.1);zast(1509.6,1529,-7.8,-5.6);zast(1957.4,1971,-6,-3.55)
r=np.vstack([r,np.array(nr)]).astype(int);N['r']=r.ravel().tolist()
# 2) osa a šířka vozovky, zálivy
P_={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))}
def osa2(i,U,w):
    g=np.array(P_[i][4]).reshape(-1,2);s,o,_=so(g);q=np.r_[s[0],np.arange(math.ceil(s[0]/12)*12+6,s[-1]-5,12),s[-1]];x,z=bod(q,np.interp(q,*zip(*U)));x[0],z[0]=g[0];x[-1],z[-1]=g[-1];SI['ox'].append([i,float(g[0,0]),float(g[0,1]),0,w,[[round(float(v),2) for p in zip(x,z) for v in p]]]);print('osa',i,len(q))
osa2(4262,((929,0),(950,.7),(1100,.8),(1137.5,0)),12.6);osa2(4323,((1137,0),(1160,.4),(1250,.3),(1404.5,0)),12.4);osa2(4579,((1404.5,0),(1425,.6),(1460,1.1),(1500,1.7),(1560,1.8),(1600,1.6),(1650,.9),(1688.5,0)),12.9)
SI['av']=[a for k,a in enumerate(SI['av']) if k not in(251,273,294)]
def av(U):x,z=bod(*np.array(U,float).T);SI['av'].append(['primary',[round(float(v),2) for p in zip(x,z) for v in p]])
av([(999,-5),(1003,-6),(1008,-7.4),(1013,-8.3),(1018,-8.5),(1040,-8.5),(1046,-7.9),(1052,-6.9),(1059,-5.8),(1062,-5)])
av([(1487,-4),(1491,-5.3),(1497,-6.6),(1503,-7.6),(1508,-8.2),(1530,-8.2),(1537,-7),(1545,-5.4),(1549,-4)])
if 'zapis' in sys.argv:
    json.dump(N,open(R+'zlin_znaceni.json','w'),separators=(',',':'));json.dump(SI,open(R+'zlin_sirky.json','w'),separators=(',',':'));print('zapsáno',len(N['l']),len(N['r'])//5,len(N['p']))
# 3) jižní obrubník u zastávky Divadlo a předpolí u x 382–406 (dlažba, ne vozovka) – hladká křivka podle ortofota
g=np.array(SI['v'][0],float).reshape(-1,2).tolist();assert g[29]==[239.3,84.3];g[28:33]=[[267.3,84.6],[246,84.35],[240,84.55],[235.5,85.2],[230,86.2],[226,86.7]];SI['v'][0]=[v for p in g for v in p]
b=[a for a in SI['av'] if not(a[1][0] in(229.38,) or 382<min(a[1][::2])<383 and 406<max(a[1][::2])<407)];print('av',len(SI['av']),len(b));SI['av']=b
if 'zapis' in sys.argv:json.dump(SI,open(R+'zlin_sirky.json','w'),separators=(',',':'))
# 4) severozápadní roh křižovatky s Vizovickou: hladký obrubník; útržky starých krajních čar v zeleném pásu pryč
for a in SI['av']:
    g=np.array(a[1],float).reshape(-1,2).tolist()
    if len(g)==89 and g[20]==[1803.68,123.42]:
        g=g[:16]+[[1805.8,102],[1804.9,111],[1803.7,121.4],[1803.3,124.2],[1802.2,127.2],[1799,130.2],[1795.5,133],[1791.8,135.3],[1788,136.1],[1786,138],[1800,139],[1807,139]]+g[87:];a[1]=[v for p in g for v in p];print('roh Vizovická')
def lem(P):s,o,d=so(P);return (s>1697)&(s<2140)&(o<-5.6)&(o>-8.9)&(d<10)
n=len(N['l']);N['l']=[l for l in N['l'] if not lem(body(l)).mean()>.7];r=np.array(N['r']).reshape(-1,5);m=lem(r[:,:2]/20)&(abs((np.degrees(r[:,4]/1000)+90)%180-90)<15);m[-len(nr):]=False;N['r']=r[~m].ravel().tolist();print('útržky v zeleni',n-len(N['l']),m.sum())
if 'zapis' in sys.argv:json.dump(SI,open(R+'zlin_sirky.json','w'),separators=(',',':'));json.dump(N,open(R+'zlin_znaceni.json','w'),separators=(',',':'))
