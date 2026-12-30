import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
Z='/home/user/Claud/zlin3d/';pk=json.load(open(Z+'zlin.json'))['pk'];p=Z+'zlin_sirky.json';d=json.load(open(p))
I={(844.9,-545.4):[[824,-529,830,-530.5,838,-532,846,-534,856,-536,856,-522,846,-518.5,837,-517.5,832,-521.5,825.5,-522.5],[830,-504.5,840,-507,849,-509.5,860,-512,862,-502,850,-498,843,-496,838,-494,832,-492,829.5,-498],[834,-481,841,-484,850,-486,867,-490,868,-477,861,-475.5,856,-475,848,-474,843,-471.5,838,-470.5,835.5,-475]],
(-525.4,1055.6):[[-478.9,1015,-470,1015,-470,1064,-479,1064,-486,1057,-487,1040,-485,1025]]}
for k,L in I.items():
    P=[q for q in pk if (q[0],q[1])==k][0];g=Polygon(list(zip(P[::2],P[1::2]))).buffer(0).difference(unary_union([Polygon(list(zip(r[::2],r[1::2]))) for r in L])).buffer(-.05).buffer(.05)
    G=[q for q in getattr(g,'geoms',[g]) if q.area>8];print(k,[(round(q.area),len(q.interiors)) for q in G])
    d['pe']=[e for e in d['pe'] if (e[0],e[1])!=k]+[[*k,[[round(v,2) for c in q.simplify(.05).exterior.coords[:-1] for v in c] for q in G]]]
json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'))
