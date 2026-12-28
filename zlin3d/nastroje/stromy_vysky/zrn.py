import json,sys,os
import numpy as np,cv2
sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split("L=[tuple")[0])
from shapely.geometry import Polygon
from shapely import contains_xy
F={q[0]:q[1] for q in json.loads(json.loads(open('malo.txt').read()[5:]))};R={q[0]:q for q in json.load(open('strm.json'))}
L=json.load(open('mal_c.json'))+json.load(open('mal_w.json'));o=[]
def raw(x,z,n):
    xs=x-n/8+(np.arange(n)+.5)/4;zs=z-n/8+(np.arange(n)+.5)/4;o=np.zeros((n,n,3),'f4')
    for i in np.unique(np.floor(xs/250).astype(int)):
        for j in np.unique(np.floor(zs/250).astype(int)):
            k=I.get((int(i),int(j)))
            if k is None:continue
            a=np.flatnonzero(np.floor(xs/250)==i);b=np.flatnonzero(np.floor(zs/250)==j);o[np.ix_(b,a)]=np.array(D[k])[np.ix_(((zs[b]-j*250)*4).astype(int),((xs[a]-i*250)*4).astype(int))]
    return xs,zs,o
for q in L:
    P=Polygon(np.array(F[q[0]]).reshape(-1,2)).buffer(0);Pi=P.buffer(-.7);Pi=Pi if Pi.area>2 else P
    n=int((max(P.bounds[2]-P.bounds[0],P.bounds[3]-P.bounds[1])+4)*4)//2*2;xs,zs,im=raw((P.bounds[0]+P.bounds[2])/2,(P.bounds[1]+P.bounds[3])/2,n);g=im.mean(2)
    lp=np.abs(g-cv2.GaussianBlur(g,(0,0),1.2));X,Z=np.meshgrid(xs,zs);m=contains_xy(Pi,X,Z)
    if m.sum()<6:continue
    t=float(lp[m].mean()/max(8,g[m].mean()));gr=float(((im[...,1]>im[...,0]+1)&(im[...,1]>im[...,2]-2))[m].mean());o.append(q[:9]+[round(t,3),round(gr,2)])
json.dump(o,open('zrn.json','w'));t=np.array([q[9] for q in o]);print(np.percentile(t,[5,25,50,75,95]).round(3))
o.sort(key=lambda q:q[9]);json.dump(o,open('mal_c.json','w'))
