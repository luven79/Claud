import json,numpy as np
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
from shapely import make_valid
Z='/home/user/Claud/zlin3d/';J=json.loads(open('ringy79.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
g=lambda r:Polygon(np.array(r,float).reshape(-1,2)).buffer(0)
R=[g(q[0][0]) for q in J if q];RT=STRtree(R)
B=json.load(open(Z+'zlin.json'))['b'];DM=json.load(open(Z+'zlin_domy.json'));ZP=json.load(open(Z+'zlin_zapad.json'))
print({k:(type(v).__name__,len(v)) for k,v in ZP.items()},ZP['n'][0])
S=[('b',i,g(b[4][0])) for i,b in enumerate(B)]+[('n',i,g(np.array(q[0])/10)) for i,q in enumerate(DM['n']) if len(q[0])>=6]+[('z',i,g(np.array(q[0])/10)) for i,q in enumerate(ZP['n']) if len(q[0])>=6]
ST=STRtree([s[2] for s in S]);OUT={}
for k,(a,x,z,h,f) in enumerate(json.load(open('chybd.json'))):
    p=Point(x,z);c=[int(i) for i in ST.query(p.buffer(6)) if S[i][2].distance(p)<4]
    for i in c:
        P=S[i][2];U=P
        for j in RT.query(P.buffer(1)):U=U.difference(R[j].buffer(.2))
        U=U.buffer(-.7).buffer(.7,join_style=2)
        if U.area>12:OUT[f'{S[i][0]}{S[i][1]}']=[k,round(P.area),round(U.area),round(x),round(z),h]
for q,v in OUT.items():print(q,v,end=' | ')
