import json,glob,numpy as np,shapely
from shapely.geometry import Polygon
from shapely.strtree import STRtree
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));A=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'));L=json.load(open('duch.json'))
B=[];AT=[]
for f in glob.glob('cuzkv/RUIAN_*.json'):
    J=json.load(open(f))
    for a,g in J:
        if not isinstance(g,list) or not g or not isinstance(g[0],list):continue
        k=' '.join(a.keys()).lower() if isinstance(a,dict) else ''
        if len(g[0])<8:continue
        if 'zpusobvyuziti' not in k and 'typstavebnihoobjektu' not in k and 'dokonceni' not in k:continue
        P=Polygon(np.array(g[0]).reshape(-1,2)).buffer(0);B.append(P);AT.append(a)
print('RUIAN',len(B),AT[0] if AT else '');t=STRtree(B);O=[]
for r in L:
    nm,q=r[:2];P=Polygon(np.array(D['b'][q][4][0] if nm=='b' else np.array(A['n'][q][0])/10,float).reshape(-1,2)).buffer(0)
    a=0;at=None
    for j in t.query(P):
        x=P.intersection(B[j]).area/P.area
        if x>a:a=x;at=AT[j]
    O.append([*r,round(a,2),at])
json.dump(O,open('duch2.json','w'))
print(sum(o[8]>.5 for o in O),'v registru;',sum(o[8]<=.5 for o in O),'mimo')
print('velké v registru:',[(k,o[1],o[4],o[9]) for k,o in enumerate(O) if o[8]>.5 and o[4]>=60])
