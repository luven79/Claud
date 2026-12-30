# auto křivě uvnitř řady: soused vlevo i vpravo se stejným směrem (rozdíl <8°), rozteč 2,2-3,6 m, auto na jejich spojnici -> směr řady
import json,math,sys,numpy as np
from scipy.spatial import cKDTree
F='/home/user/Claud/zlin3d/zlin_auta.json';A=json.load(open(F));a=np.array(A['a']).reshape(-1,4);P=a[:,:2]/10;t=np.radians(a[:,2]);T=cKDTree(P);R=[]
df=lambda p,q:abs((np.degrees(p-q)+90)%180-90)
for i in range(len(a)):
    N=[j for j in T.query_ball_point(P[i],3.9) if j!=i];b=None
    for x in N:
        for y in N:
            if x>=y or df(t[x],t[y])>8 or df(t[i],t[x])<14:continue
            m=math.atan2(math.sin(2*t[x])+math.sin(2*t[y]),math.cos(2*t[x])+math.cos(2*t[y]))/2;u=np.array([math.cos(m),math.sin(m)]);v=np.array([-u[1],u[0]])
            dx,dy=P[x]-P[i],P[y]-P[i];l1,l2=dx@v,dy@v
            if l1*l2>0 or not(2.1<abs(l1)<3.7 and 2.1<abs(l2)<3.7) or max(abs(dx@u),abs(dy@u))>1.6:continue
            b=m
    if b is not None:R.append((i,int(a[i,2]),round(math.degrees(b))%180))
print(len(R),[(round(P[i][0]),round(P[i][1]),p,q) for i,p,q in R])
json.dump(R,open('cerp/rad.json','w'))
