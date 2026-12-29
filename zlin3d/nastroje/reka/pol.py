import json,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
exec(open('reka84/sir.py').read().split("ZP=Polygon")[0])
ZR=max(Z,key=lambda q:Polygon(q[2][0]).area)[2];print('prstenců',len(ZR),[len(r) for r in ZR][:8]);Rg=[Polygon(r) for r in ZR];Rg=[r.buffer(0) for r in Rg if len(r.exterior.coords)>3];Rg.sort(key=lambda p:-p.area)
P=Polygon()
for r in Rg:P=P.symmetric_difference(r)
P=P.intersection(B);print('ZABAGED',P.geom_type,round(P.area),[round(p.area) for p in getattr(P,'geoms',[P])][:12],len(getattr(P,'interiors',[])))
import pickle;pickle.dump(P,open('reka84/zp.pkl','wb'))
src=open('reka84/sir.py').read();src=src[src.index("G=np.load"):];ZP=P;exec(src)
