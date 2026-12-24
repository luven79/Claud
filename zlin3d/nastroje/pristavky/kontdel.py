import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
import numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/'
d=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'));p=json.load(open(S+'domy_pred.json'));DB=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b']
for k in set(d['v'])-set(p['v'])|set(d['c'])-set(p['c']):
    L=d['v'][k][1] if k in d['v'] else d['c'][k];Q=[Polygon(np.array(o[0]).reshape(-1,2)/10) for o in L]
    if not all(q.is_valid for q in Q):print('neplatny',k);continue
    P=Polygon(np.array(DB[int(k)][4][0]).reshape(-1,2)).buffer(0);U=unary_union(Q);ov=sum(q.area for q in Q)-U.area;mi=P.difference(U).area
    if ov>3 or mi>.1*P.area:print(k,'překryv',round(ov),'chybí',round(mi),round(P.area))
