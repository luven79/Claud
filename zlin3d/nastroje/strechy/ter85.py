"""ter85.py: terasový dům 8591 (717,-1320) – šest sekcí po 10 m, v každé čtyři terasy po 3 m výšky (laser DMP)"""
import json,math,numpy as np
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from rezy import D
from plochy import r5
A=math.radians(77);u=np.array([math.cos(A),math.sin(A)]);w=np.array([-u[1],u[0]]);o=D[8591][1][0];r=np.array(o).reshape(-1,2);P=Polygon(np.c_[r@u,r@w]).buffer(0);p0,q0,p1,q1=P.bounds
B=[]
for k in range(6):
    X=15.6+10*k;y0,y1=(-.3,4.55) if k==0 else (4.55+4.93*(k-1),4.55+4.93*k)
    for n,h in enumerate((91.2,94.2,97.0,100.2)):
        a,b=X-4.85*(n+1),X-4.85*n
        if k==0 and n==3:continue
        B.append((max(a,-1) if k==0 and n==2 else a,b+(.4 if n==0 else 0),y0,y1,h if not(k==0 and n==2) else 96.6))
yb=4.55+4.93*5
B+=[(56,61.2,yb,34.4,100.1),(61.2,66,yb,34.4,94.2),(56.3,61.8,34.4,42,102.6),(61.8,66,34.4,42,97.7)]
T=[];U=[]
for a,b,c,d,h in B:
    g=P.intersection(box(p0+a,q0+c,p0+b,q0+d))
    if g.area<4:continue
    g=max(getattr(g,'geoms',[g]),key=lambda q:q.area);T.append((g,h));U.append(g.buffer(.02))
M=P.difference(unary_union(U));M=max(getattr(M,'geoms',[M]),key=lambda q:q.area).simplify(.1);print(P.area,M.area,len(T),sum(g.area for g,_ in T))
def ring(g):return [r5(t) for p in list(g.simplify(.05).exterior.coords)[:-1] for t in (p[0]*u[0]+p[1]*w[0],p[0]*u[1]+p[1]*w[1])]
L=[[ring(M),10580,'panel',0]]+[[ring(g),round(h*100),'panel',0,[202,168,148]] for g,h in T]
f='/home/user/Claud/zlin3d/zlin_doplnky.json';J=json.load(open(f));k=[r5(o[0]),r5(o[1]),(r5(o[2])+r5(o[3]))*100+len(o)];J['kp']=[q for q in J['kp'] if q[:3]!=k]+[[*k,0,1,L]]
# hala 25983: pásy prosklených světlíků místo „panelů“
H=Polygon(np.array(D[25983][1][0]).reshape(-1,2)).buffer(0);from shapely.geometry import Point
J['p']=[q for q in J['p'] if not H.contains(Point(q[0]/10,q[1]/10))];a=-.21;c,s=math.cos(a),math.sin(a)
for v in(-12.1,-1.6,9.1,19.5,30.2,40.9):
    for u0,u1 in((-77.5,-61.3),(-55,66.6)):
        U_,V_=(u0+u1)/2-1.2,v-.8;J['p'].append([round((-6985+U_*c-V_*s)*10),round((2130+U_*s+V_*c)*10),round((u1-u0)*10),34,round(math.degrees(a)*10),2])
json.dump(J,open(f,'w'),separators=(',',':'),ensure_ascii=False)
