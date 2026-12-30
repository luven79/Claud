import json,os,numpy as np
from shapely.geometry import Polygon,Point
c=open('chst0.py').read();a=c.index('N=1250;c={}');e=c.index('gr=lambda')
ns={'np':np,'os':os,'json':json,'S':''};exec(c[a:e],ns);D=ns['dsm'];G=np.load('t5/Gz.npy',mmap_mode='r')
d=lambda x,z:float(D(np.array([x-.75]),np.array([z+.35]))[0]);g=lambda x,z:float(G[int((z+6800)/2),int((x+7250)/2)])
L=json.loads(json.loads(open('cerp/dump.txt').read()[5:]));B={}
for x,z,h,o in L:
    for i,st,hh,cl,r,v in o:B[i]=r
for i in [31471,7775,1354,1355,1329,1332,11269,11271,11273,14005,14006,919,920,12061,12062,16195,23803,15959,23796,23880,21255,23933,35094,23965,26745,27336,16289,23809,23882,30797]:
    r=B[i];P=Polygon(list(zip(r[::2],r[1::2]))).buffer(-1);x0,z0,x1,z1=P.bounds
    v=[(d(x,z),g(x,z)) for x in np.arange(x0,x1,1.) for z in np.arange(z0,z1,1.) if P.contains(Point(x,z))]
    v=np.array(v);q=np.percentile(v[:,0],[10,50,90]);print(i,'strecha',np.round(q,2),'zem',np.round(np.percentile(v[:,1],[5,50,95]),2),'vyska',round(q[1]-np.median(v[:,1]),2))
print('Frystak prodejna');
for t in np.arange(-8,24,1.5):
    # napříč hřebenem: osa z rohu
    u=np.array([-.297,.955]);w=np.array([.955,.297]);o=np.array([1338,-5795.5])
    print(round(t,1),[round(d(*(o+u*t+w*s)),1) for s in (0,4,8,12)],round(g(*(o+u*t)),1))
