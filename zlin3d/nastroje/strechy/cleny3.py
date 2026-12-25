"""Ručně rozdělené budovy (výškový plán z plan2.py): pořadí obdélníků = kdo dřív bere plochu."""
import json,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
S='/tmp/claude-0/s/296628641854/scratchpad/';D={q[0]:q for q in json.loads(json.loads(open(S+'dum55.txt').read()[5:]))};B=1e4
RU={7565:[(box(-B,-B,-541.3,-925),491),(box(-505,-B,B,-941),473),(box(-541.3,-B,-505,-906.7),437),(box(-B,-B,-559.7,-893),454),(box(-B,-893,-556,B),409),(box(-484.4,-B,B,-899),526),(box(-515.3,-B,B,B),516),(box(-546.6,-906.7,-515.3,B),488),(box(-B,-B,B,B),420)],
 6356:[(Polygon([(-1460,-1700),(-1460,-1681.8),(-1449,-1683.4),(-1414,-1687.2),(-1390,-1690.5),(-1390,-1700)]),695),(box(-B,-1675,-1422.5,B),731),(unary_union([box(-B,-B,-1413,B),box(-1420,-1677,-1404.7,B)]),769),(box(-B,-B,B,B),731)]}
R=json.load(open(S+'cleny.json'))
for i,L in RU.items():
    r=D[i][1];P=Polygon(np.array(r[0]).reshape(-1,2),[np.array(q).reshape(-1,2) for q in r[1:]]).buffer(0);O=[]
    for b,y in L:
        g=P.intersection(b);P=P.difference(b)
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and q.area>3:O.append([[[round(t*10) for t in np.array(c.coords)[:-1].ravel()] for c in[q.exterior,*q.interiors]],y,0]);print(i,round(q.area),y)
    k=next(k for k,q in enumerate(R) if q[0]==i);R[k]=[i,'díly',R[k][2][:11]+[O]]
json.dump(R,open(S+'cleny.json','w'))
