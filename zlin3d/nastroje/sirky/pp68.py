"""Parkovací pruhy (pp): část, kterou už pokrývá rozšířená vozovka, se odřízne (pruh ve vozovce má asfalt ulice)."""
import json,numpy as np
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
p='/home/user/Claud/zlin3d/zlin_sirky.json';S=json.load(open(p));N=json.load(open('osy68.json'))
U=unary_union([LineString(np.array(l).reshape(-1,2)).buffer(w/2,cap_style=2) for l,w in N.values()]);O=[];n=[0,0]
for q in S['pp']:
    a=Polygon(np.array(q[1]).reshape(-1,2)).buffer(0);i=a.intersection(U).area
    if i<1:O.append(q);continue
    d=a.difference(U.buffer(-.03)).buffer(-.45).buffer(.45,join_style=2)
    G=[g for g in getattr(d,'geoms',[d]) if g.area>8];n[0]+=1;n[1]+=len(G)
    for g in G:O.append([q[0],np.round(np.array(g.simplify(.05).exterior.coords)[:-1],2).ravel().tolist()]+q[2:])
print('upraveno',n[0],'zbylo částí',n[1],len(S['pp']),'->',len(O));S['pp']=O;json.dump(S,open(p,'w'),separators=(',',':'),ensure_ascii=False)
