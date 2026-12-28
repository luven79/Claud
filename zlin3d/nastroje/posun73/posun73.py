"""posun73.py [zapis] – data odečtená z ortofota o (-0,7; +0,3) m (snímek byl čtený s opravou, která platí jen pro laser). Vždy ze zaloha73."""
import json,math,numpy as np,sys
from shapely.geometry import LineString,Point
from shapely import STRtree,points,distance
Z='/home/user/Claud/zlin3d/';B='zaloha73/';DX,DZ=-.7,.3;d=np.array([DX,DZ]);rd=lambda n:json.load(open(B+n))
C=json.loads(json.loads(open(B+'cst.txt').read()[5:]));S=rd('zlin_sirky.json');R0=json.load(open(Z+'zlin.json'))['r'];xy=lambda l:np.array(l,'f8').reshape(-1,2)
OXL=[];
for e in S['ox']:
    for l in e[5]:OXL.append(l)
key=lambda l:(round(l[0]),round(l[1]),round(l[-2]),round(l[-1]))
OK={key(l) for l in OXL};U=[p for p in C if key(p[4]) not in OK and len(p[4])>=4];print('cest',len(C),'neposunutých',len(U),'řádků ox',len(OXL))
KON=points(np.vstack([[p[4][:2],p[4][-2:]] for p in U]));TK=STRtree(KON)
def vaha(l,orig):
    q=xy(l)
    if orig is not None and len(orig)>=4:
        o=LineString(xy(orig))
        if max(distance(points(q),o))<.12:return np.zeros(len(q))
    D=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];L=D[-1];w=np.ones(len(q))
    for e,s in((0,D),(-1,L-D)):
        if len(TK.query(Point(q[e]),predicate='dwithin',distance=.15)):r=np.clip(s/min(14,max(L*.45,.1)),0,1);w=np.minimum(w,r*r*(3-2*r))
    return w
NOV={};st=[0,0,0]
def zhust(l):   # body po 6 m, aby náběh u konce byl plynulý
    q=xy(l);o=[q[0]]
    for a,b in zip(q,q[1:]):
        n=max(1,int(np.hypot(*(b-a))//6)) if np.hypot(*(b-a))<9e9 else 1;o+=[a+(b-a)*k/n for k in range(1,n+1)]
    return np.array(o)
LO=[]
for e in S['ox']:
    orig=R0[e[0]][3] if e[0]<len(R0) and math.hypot(R0[e[0]][3][0]-e[1],R0[e[0]][3][1]-e[2])<3.5 else None
    for k,l in enumerate(e[5]):
        w=vaha(l,orig);st[0 if w.max()==0 else 1 if w.min()==1 else 2]+=1
        if w.max()==0:LO.append((l,w,l));continue
        q=xy(l) if w.min()==1 else zhust(l);w=vaha(q.ravel(),orig);n=np.round(q+w[:,None]*d,2).ravel().tolist();LO.append((q.ravel().tolist(),w,l));NOV[tuple(l)]=n;e[5][k]=n
print('osy: beze změny',st[0],'celé posunuté',st[1],'s náběhem',st[2])
# plochy vozovky a stání: vrchol na okraji neposunuté ulice zůstává, ostatní se posunou
RD=('primary','secondary','tertiary','residential','service','unclassified','motorway','track');G=[];W=[];WT=[]
for p in U:
    if p[1] in RD:G.append(LineString(xy(p[4])));W.append((p[2] or 5)/2);WT.append(None)
wo={key(p[4]):(p[1],p[2]) for p in C}
for q,w,l in LO:
    c=wo.get(key(l))
    if c and c[0] in RD:G.append(LineString(xy(q)));W.append((c[1] or 5)/2);WT.append((np.r_[0,np.cumsum(np.hypot(*np.diff(xy(q),axis=0).T))],w))
T=STRtree(G);W=np.array(W);GG=np.array(G,dtype=object);pv=[0,0]
def plocha(r):
    q=xy(r);P=points(q);a,b=T.query(P,predicate='dwithin',distance=14);o=q+d
    if len(a):
        h=distance(P[a],GG[b])-W[b]
        for i in np.unique(a):
            m=np.flatnonzero(a==i);k=m[h[m].argmin()]
            if h[k]<.4:
                j=b[k];f=0 if WT[j] is None else float(np.interp(G[j].project(P[i]),*WT[j]));o[i]=q[i]+f*d;pv[0]+=1
    pv[1]+=len(q);return np.round(o,2).ravel().tolist()
for k in('av','pp'):
    pv[:]=[0,0]
    for e in S[k]:e[1]=plocha(e[1])
    print(k,'vrcholů u ulice',pv[0],'z',pv[1])
S['v']=[np.round(xy(r)+d,2).ravel().tolist() for r in S['v']]
for e in S['pl']:e[1]=np.round(xy(e[1])+d,2).ravel().tolist()
A=rd('zlin_auta.json');a=np.array(A['a']).reshape(-1,4);a[:,:2]+=[-7,3];A['a']=a.ravel().tolist();l=np.array(A['l']).reshape(-1,3);l[:,:2]+=[-7,3];A['l']=l.ravel().tolist()
N=rd('zlin_znaceni.json')
for l in N['l']:l[1]-=14;l[2]+=6
for p in N['p']:p[0]-=14;p[1]+=6
for k in('r','z'):v=np.array(N[k]).reshape(-1,5);v[:,:2]+=[-14,6];N[k]=v.ravel().tolist()
H=rd('zlin_zahrady.json');k=np.array(H['k']).reshape(-1,3);k[:,:2]+=[-7,3];H['k']=k.ravel().tolist()
for b in H['b']:b[0]=round(b[0]-.7,1);b[1]=round(b[1]+.3,1)
for f in H['p']:
    if f[0] in(1,11):
        for j in range(2,len(f),2):f[j]-=6
if 'zapis' in sys.argv:
    for n,o in(('zlin_sirky',S),('zlin_auta',A),('zlin_znaceni',N),('zlin_zahrady',H)):
        s=json.dumps(o,separators=(',',':'),ensure_ascii=False);print(n,len(open(B+n+'.json').read()),len(s));open(Z+n+'.json','w').write(s)
    R,ZB,PP=json.loads(json.loads(open(B+'rds2.txt').read()[5:]));K={};c=0
    for l,n in NOV.items():K[(round(l[0]),round(l[1]),round(l[-2]),round(l[-1]))]=n
    for r in R:
        n=K.get(key(r[2]))
        if n:r[2]=n;c+=1
    print('v rds2 nahrazeno',c,'z',len(NOV));open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
