import json,numpy as np
from shapely.geometry import Polygon
from shapely import distance,points
exec(open('uhp.py').read().split("print(len(x)")[0].replace('sys.argv[1]',"'uh.txt'"))
v0=json.loads(json.loads(open('fl.txt').read().strip()[5:]))
for q in v0:
    p=Polygon(np.array(q[9]).reshape(-1,2)).buffer(0);D=distance(p,points(np.c_[x,z]));m=(D<17)
    for w in np.unique(v[m,0]):
        k=m&(v[:,0]==w);print(q[1:4],int(w),int(k.sum()),'max',round(float(e[k][abs(e[k]).argmax()]),2),'>.2:',int((abs(e[k])>.2).sum()),(int(x[k].min()),int(x[k].max()),int(z[k].min()),int(z[k].max())))
