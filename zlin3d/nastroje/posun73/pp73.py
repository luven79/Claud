"""pp73.py [zapis] – hrany stání (pp) a vozovkových ploch (av), které ležely na okraji posunuté ulice, přenést na nový okraj."""
import json,sys,numpy as np
from shapely.geometry import LineString,Point,Polygon
from shapely import STRtree
B='zaloha73o/';Z='/home/user/Claud/zlin3d/';xy=lambda l:np.array(l,'f8').reshape(-1,2);rd=lambda f:{p[0]:p for p in json.loads(json.loads(open(f).read()[5:]))}
O=rd(B+'cst.txt');N=json.load(open('osy73z.json'));S0=json.load(open(B+'zlin_sirky.json'));S=json.load(open(Z+'zlin_sirky.json'))
RD=('primary','secondary','tertiary','residential','service','unclassified','motorway','track');K=[k for k,p in O.items() if p[1] in RD and len(p[4])>=4]
G=[LineString(xy(O[k][4])) for k in K];T=STRtree(G);st=dict(vrcholů=0,ploch=0);MX=[]
for kl in('pp','av'):
    for e0,e in zip(S0[kl],S[kl]):
        assert e0[1]==e[1] or 'znovu' in sys.argv;q=xy(e0[1]);o=q.copy();z=0
        for i,p in enumerate(q):
            P=Point(p);c=[(abs(G[j].distance(P)-(O[K[j]][2] or 5)/2),j) for j in T.query(P,predicate='dwithin',distance=9)]
            c=[a for a in c if a[0]<.45]
            if not c or str(K[min(c)[1]]) not in N:continue
            j=min(c)[1];g=G[j];l,w=N[str(K[j])];n=LineString(xy(l));w=(w or 5)/2;s=g.project(P)
            if s<.3 or s>g.length-.3:continue
            a=np.array(g.interpolate(s).coords[0]);u=(p-a)/(np.hypot(*(p-a)) or 1);b=np.array(n.interpolate(n.project(Point(a))).coords[0]);r=(b-a)@u+w-(p-a)@u
            if abs(r)<.08 or abs(r)>3 or (kl=='av' and r>0):continue
            o[i]=p+u*r;z+=1;MX.append(r)
        if z:
            a0,a1=Polygon(q),Polygon(o)
            if not a1.is_valid or a1.area<.45*a0.area:st['zahozeno']=st.get('zahozeno',0)+1;continue
            e[1]=np.round(o,2).ravel().tolist();st['vrcholů']+=z;st['ploch']+=1
print(st,'posun p5/50/95',np.percentile(MX,[5,50,95]).round(2))
if 'zapis' in sys.argv:json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False)
