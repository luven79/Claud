import json,numpy as np,collections
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
from shapely.ops import unary_union
Z='/home/user/Claud/zlin3d/';M='/tmp/claude-0/s/296628641854/scratchpad/mal/'
D=json.load(open(Z+'zlin.json'));W=json.load(open(M+'w/zlin.json'));N=json.load(open(M+'w/zlin_domy.json'))['n'];U=json.load(open(M+'w/zlin_ulice.json'));UO=json.load(open(Z+'zlin_ulice.json'))
ls=lambda r:LineString(np.array(r).reshape(-1,2));pg=lambda r:Polygon(np.array(r).reshape(-1,2)).buffer(0)
CAR='primary secondary tertiary residential unclassified service track living_street pedestrian trunk motorway unknown'.split()
gr=lambda c:'rail' if c=='rail' else 'car' if any(c.startswith(k) for k in CAR) else 'foot'
C=collections.Counter()
def dd(L,O,get,put,g):
    B={}
    for o in O:
        l=get(o)
        if len(l)>=4 and min(l[::2])<-3300:B.setdefault(g(o),[]).append(ls(l).buffer(3))
    B={k:unary_union(v) for k,v in B.items()};out=[]
    for e in L:
        l=get(e)
        if len(l)<4:continue
        q=ls(l);b=B.get(g(e))
        if b is not None and q.intersects(b):
            if q.intersection(b).length<.5:out.append(e);continue
            d=q.difference(b);C['seříznuto '+str(g(e))]+=1
            for p in getattr(d,'geoms',[d]):
                if p.length>9 and p.centroid.x<-3380:out.append(put(e,[round(v,1) for c in p.coords for v in c]))
        elif q.centroid.x<-3380:out.append(e)
        else:C['mimo']+=1
    return out
R=dd(W['r']+[u for u in U],D['r']+UO,lambda e:e[3],lambda e,l:e[:3]+[l]+e[4:],lambda e:gr(e[0]))
WL=dd(W['wl'],D['wl'],lambda e:e[2],lambda e,l:e[:2]+[l]+e[3:],lambda e:0)
def ddp(L,O,get):
    P=[pg(get(o)) for o in O if min(get(o)[::2])<-3300];T=STRtree(P);out=[]
    for e in L:
        q=pg(get(e))
        if q.area<4 or q.centroid.x>-3380 and True:C['pl mimo']+=1;continue
        if sum(P[i].intersection(q).area for i in T.query(q))>.4*q.area:C['pl už je']+=1;continue
        out.append(e)
    return out
w=ddp(W['w'],D['w'],lambda e:e[0]);g=ddp(W['g'],[x for x in D['g'] if x[0]!='forest'],lambda e:e[1][0]);pk=ddp(W['pk'],D['pk'],lambda e:e);n=ddp([[ [v/10 for v in e[0]],*e] for e in N],D['b'],lambda e:e[4][0] if isinstance(e[4],list) and len(e)>4 and isinstance(e[4][0],list) else e[0]);n=[e[1:] for e in n]
g=[e for e in g if e[0] in('pitch','playground','cemetery','grass','garden','park','village_green','flowerbed','farmland','meadow','orchard','allotments')]
sl=[round(v,1) for a in zip(W['sl'][::2],W['sl'][1::2]) if a[0]<-3500 for v in a]
out=dict(r=R,w=w,wl=WL,g=g,pk=pk,tl=W['tl'],tp=[p for p in W['tp'] if p[0]<-3500],sl=sl,n=n)
json.dump(out,open(M+'zapad.json','w'),separators=(',',':'),ensure_ascii=False)
print(C,{k:len(v) for k,v in out.items()},collections.Counter(r[0] for r in R).most_common(12))
z={k:out[k]+[e for e in D[k] if (min(e[3][::2]) if k=='r' else min(e[2][::2]) if k=='wl' else min(e[0][::2]))<-3490] for k in('r','w','wl')}
z.update(g=g,pk=pk,b=[b for b in D['b'] if min(b[4][0][::2])<-3495],tl=[],tp=[],sl=[],hp=[]);json.dump(z,open(M+'z/zlin.json','w'));json.dump({'n':n},open(M+'z/zlin_domy.json','w'));np.save(M+'z/strechy.npy',np.zeros((15000,3),'u1'))
print('střechy',len(json.dumps(out)))
