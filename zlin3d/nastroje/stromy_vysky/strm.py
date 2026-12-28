import json,numpy as np,cv2
from chst0 import dsm
from shapely.geometry import Polygon
from shapely import contains_xy
import osy73m as M
M.init()
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
d,_=r('mal_d.txt');D={q[0]:q for q in d};F=r('malo.txt');G=np.load('t5/G0.npy',mmap_mode='r')
import sys
O=[]
for i,o,fl,sp,cs in F:
    q=D.get(i)
    if q is None or q[3]>=200:continue
    A,h=q[3],q[5]
    if h<3.4 or h<4.6 and A>45:continue
    P=Polygon(np.array(o).reshape(-1,2)).buffer(0)
    if P.area<1:continue
    x0,z0,x1,z1=P.bounds;X,Z=np.meshgrid(np.arange(x0+.25,x1,.5),np.arange(z0+.25,z1,.5));m=contains_xy(P.buffer(-.4) if P.buffer(-.4).area>3 else P,X,Z)
    if m.sum()<4:continue
    X=X[m];Z=Z[m];c=np.asarray(M.smp(X,Z),float).reshape(-1,3);g=c[:,1]-(c[:,0]+c[:,2])/2;ex=(c[:,1]>c[:,0]+2)&(c[:,1]>c[:,2]-4)
    st=c.mean(1).std()
    k=slice(None,None,max(1,len(X)//24));y=dsm(X[k]-.75,Z[k]+.35);W=np.c_[X[k]-X.mean(),Z[k]-Z.mean(),np.ones(len(y))]
    rs=np.sqrt(np.mean((y-W@np.linalg.lstsq(W,y,rcond=None)[0])**2)) if len(y)>4 else 0
    O.append([i,round(float(ex.mean()),2),round(float(g.mean()),1),round(float(rs),2),round(float(np.ptp(y)),1),round(float(st),1),round(float(np.percentile(y,10)),1),A,h,q[4],q[6],q[1],q[2],fl,cs])
json.dump(O,open('strm.json','w'));print(len(O));E=np.array([[q[1],q[3],q[5]] for q in O]);print(np.percentile(E,[10,25,50,75,90,97],axis=0).round(2))
