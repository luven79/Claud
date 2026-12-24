import json,math,numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize,unary_union
Z='/home/user/Claud/zlin3d/'
R=[r for f in('zlin.json','zlin_zapad.json') for r in json.load(open(Z+f))['r']]+json.load(open(Z+'zlin_ulice.json'))
L=[]
for r in R:
    if r[0] in('path','steps','track','footway','rail'):continue
    if len(r[3])>=4:L.append(LineString(np.array(r[3]).reshape(-1,2)))
o=[]
for p in polygonize(unary_union(L)):
    q=4*math.pi*p.area/p.length**2;r=math.sqrt(p.area/math.pi)
    if q>.9 and 4<r<30 and len(p.exterior.coords)>8:o.append((round(p.centroid.x,1),round(p.centroid.y,1),round(r,1),round(q,3)))
print(len(o));[print(v) for v in o]
json.dump(o,open('obj.json','w'))
