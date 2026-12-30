import json,math,collections,datetime
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
R=json.load(open('cuzkv/RUIAN_3.json'))
def P(r):
    try:
        p=Polygon([(r[k],r[k+1]) for k in range(0,len(r),2)] if not isinstance(r[0],(list,tuple)) else r);return p if p.is_valid else p.buffer(0)
    except Exception:return None
G=[];A=[]
for a,rs in R:
    p=P(rs[0])
    if p is not None and p.area>5:G.append(p);A.append(a)
T=STRtree(G)
O=json.loads(json.loads(open('cerp/ring.txt').read()[5:]))
def rok(a):
    d=a.get('dokonceni')
    return None if d is None else (datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=d)).year
out=[]
for q in O:
    if q[2]!='brick':continue
    p=P(q[1])
    if p is None:continue
    b=None;m=0
    for k in T.query(p):
        w=p.intersection(G[k]).area
        if w>m:m=w;b=k
    c=p.centroid;a=A[b] if b is not None and m>.4*p.area else {}
    out.append([q[0],round(c.x,1),round(c.y,1),round(p.area),q[8],rok(a) if a else None,a.get('druhkonstrukcekod'),a.get('pocetpodlazi'),a.get('zpusobvyuzitikod'),a.get('cisladomovni'),bool(a)])
json.dump(out,open('cerp/bat1.json','w'))
if __name__=='__main__':
    print(len(out),'bez RÚIAN',sum(not o[10] for o in out))
    print(sorted(collections.Counter((o[5]//10*10 if o[5] else None) for o in out).items(),key=lambda t:(t[0] is None,t[0])))
    print('1900/01',collections.Counter(o[5] for o in out if o[5] and o[5]<1921))
    print('konstr',collections.Counter(o[6] for o in out))
    N=[o for o in out if o[5] and o[5]>=1950];print('po 1950',len(N))
    for o in out:
        if -320<o[1]<-235 and -620<o[2]<-560:print(o)
    cl=collections.Counter((round(o[1]/150)*150,round(o[2]/150)*150) for o in N);print(cl.most_common(70))
