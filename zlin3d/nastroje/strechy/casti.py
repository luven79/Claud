"""cleny.json → zlin_casti.json: [klíč x,z,kn, 0, výška dm] nebo [klíč…, 1, [[obrysy dm], výška dm, střecha|0, svislé stěny s okny]…]"""
import json,math,sys,collections,os
S='/tmp/claude-0/s/296628641854/scratchpad/';D={q[0]:q for q in json.loads(json.loads(open(S+sys.argv[1]).read()[5:]))}
OK={'house','plain','brick','shed','panelak','panel','bata','obec','hbrick','kgrey','kbrick','zs','segment','kntb'};NE=set(json.load(open(S+'casti_ne.json'))) if os.path.exists(S+'casti_ne.json') else set()
r5=lambda v:math.floor(v*100+.5);KEY=lambda p:[r5(p[0]),r5(p[1]),(r5(p[2])+r5(p[3]))*100+len(p)]
from cleny import gr
from cleny import dsm
import numpy as np
from shapely.geometry import Polygon
def stromy(p,e):
    """Malý dům, nad který sahají koruny stromů: laser neukazuje jen střechu, dělení by bylo smyšlené."""
    P=Polygon([(p[k],p[k+1]) for k in range(0,len(p),2)])
    if P.area>150 or not P.is_valid:return False
    R=P.buffer(1.8);q=[R.exterior.interpolate(t,True) for t in np.linspace(0,1,60)];v=np.asarray(dsm(np.array([a.x for a in q]),np.array([a.y for a in q])),float);y=max(k[1] for k in e[11])/10
    from shapely.geometry import Point
    b=np.array([any(TP[j].contains(a) and TP[j].symmetric_difference(P).area>1 for j in TR.query(a)) for a in q])
    return float(((v>y+.8)&~b).mean())>.22
from shapely import STRtree
TP=[Polygon([(q[1][0][k],q[1][0][k+1]) for k in range(0,len(q[1][0]),2)]).buffer(1.2) for q in D.values() if len(q[1][0])>=6];TR=STRtree(TP)
I2=[];O=[];c=collections.Counter();I=[];dup=collections.Counter(tuple(KEY(q[1][0])) for q in D.values())
for i,t,e in json.load(open(S+'cleny.json')):
    if t not in('díly','posun'):continue
    d=D[i];st=d[2]
    if st not in OK or i==18967 or i in NE or d[6]:c['ruční styl' if st not in OK else 'vynecháno']+=1;continue
    k=KEY(d[1][0])
    if dup[tuple(k)]>1:c['dvojí klíč']+=1;continue
    if t=='posun':
        m=d[4]
        if m is None:c['bez střechy']+=1;continue
        y=e[10] if m['t']==1 and e[10] is not None else m['y']+d[12]-e[2];O.append(k+[0,[round(y*10),m['t'],round(m['k']*200)]]);c['posun',st]+=1
    else:
        if d[11]:c['fasáda z fotek']+=1;continue
        if stromy(d[1][0],e):c['pod stromy']+=1;I2.append(i);continue
        L=[]
        for rg,y,K in e[11]:
            p=rg[0];g=sum(float(gr(a/10,b/10)) for a,b in zip(p[::2],p[1::2]))/(len(p)/2);A=abs(sum(p[j]*p[(j+3)%len(p)]-p[(j+2)%len(p)]*p[j+1] for j in range(0,len(p),2)))/200;h=y/10-g
            L.append([rg,y,K,1 if h>4.2 or h>2.9 and A>70 else 0])
        O.append(k+[1,L]);c['díly',st]+=1
    I.append(i)
json.dump(O,open('/home/user/Claud/zlin3d/zlin_casti.json','w'),separators=(',',':'));json.dump(I,open(S+'castii.json','w'));print(len(O),c,os.path.getsize('/home/user/Claud/zlin3d/zlin_casti.json'))

print('pod stromy',I2[:60])
