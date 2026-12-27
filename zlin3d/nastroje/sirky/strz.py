"""Co stojí v nově rozšířené vozovce: stromy, lampy, zastávky, auta mimo – jen souhrn stromů z dat"""
import json,osy68 as o,numpy as np
N=json.load(open('osy68.json'));B=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'];from shapely.geometry import LineString,Polygon
from shapely.strtree import STRtree
P=[(k,Polygon(np.array(b[4][0]).reshape(-1,2)).buffer(0)) for k,b in enumerate(B) if len(b[4][0])>7 and b[1]<50];T=STRtree([p for _,p in P])
for k,(l,w) in N.items():
    g=LineString(np.array(l).reshape(-1,2)).buffer(w/2-.1,cap_style=2)
    for i in T.query(g):
        a=P[i][1].intersection(g).area
        if a>1:print('dům',P[i][0],'ulice',k,o.B[int(k)][3],round(a,1),[round(v) for v in P[i][1].centroid.coords[0]])
