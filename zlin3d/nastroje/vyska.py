import json,numpy as np,shapely,os,re
from shapely.geometry import Polygon
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'));l=[x for x in open('srv_out.txt',errors='ignore') if x.startswith('EVAL')][0];V=json.loads(l[5:])
if isinstance(V,str):V=json.loads(V)
src=open('duch.py').read();exec(src[src.index("G=np.load"):src.index("def it():")])
R=[]
for i,st,h,g,mr,t,y,x0,z0 in V:
    if i>=14730:continue
    r=np.array(D['b'][i][4][0],float).reshape(-1,2)
    if abs(r[0][0]-x0)>.2 or abs(r[0][1]-z0)>.2:continue
    P=Polygon(r).buffer(0)
    if P.area<10:continue
    q=hh(P.buffer(-.6))
    if len(q)<3:continue
    c=P.representative_point();m=float(np.median(q));R.append([i,st,h,round(m,1),round(float(np.percentile(q,20)),1),round(h-m,1),mr,t,round(P.area),round(c.x),round(c.y),D['b'][i][2],D['b'][i][3]])
d=np.array([r[5] for r in R]);print(len(V),len(R),'odchylka do 1,5 m:',(abs(d)<1.5).mean().round(3),'do 3 m',(abs(d)<3).mean().round(3))
B=[r for r in R if abs(r[5])>2.5];B.sort(key=lambda r:-abs(r[5])*r[8]**.5);print(len(B));json.dump(B,open('vyska.json','w'));json.dump(R,open('vyska_all.json','w'))
for r in B[:70]:print(r)
