"""Dvojice překrývajících se aut v zlin_auta.json. python3 prek.py [zapis]: z dvojice zůstane auto, které síť na ortofotu potvrdila přesněji."""
import json,sys,math,numpy as np
from scipy.spatial import cKDTree as K
from shapely.geometry import Polygon
f='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(f));A=np.array(J['a'],float).reshape(-1,4);x,z,t=A[:,0]/10,A[:,1]/10,np.radians(A[:,2]);N=np.load('autnn.npy');tn=K(N[:,:2])
def o(i,L=2.1,W=.88):c,s=math.cos(t[i]),math.sin(t[i]);return Polygon([(x[i]+c*u-s*v,z[i]+s*u+c*v) for u,v in((-L,-W),(L,-W),(L,W),(-L,W))])
P=[(i,j,o(i).intersection(o(j)).area/7.4) for i,j in K(np.c_[x,z]).query_pairs(4.2)];P=[p for p in P if p[2]>.1];nove=len(x)-len(np.load('a69n.npy'))
print('dvojic >10 %',len(P),'>30 %',sum(p[2]>.3 for p in P),'stará+stará',sum(max(p[:2])<nove for p in P),'stará+nová',sum(min(p[:2])<nove<=max(p[:2]) for p in P),'nová+nová',sum(min(p[:2])>=nove for p in P))
def sk(i):   # shoda s nejbližším nálezem: jistota minus odchylka
    q=[N[k,3]-.35*math.hypot(N[k,0]-x[i],N[k,1]-z[i])-.01*abs((N[k,2]-A[i,2]+90)%180-90) for k in tn.query_ball_point((x[i],z[i]),1.5)];return max(q,default=0)
def nal(i):
    q=tn.query_ball_point((x[i],z[i]),1.6);return min(q,key=lambda k:math.hypot(N[k,0]-x[i],N[k,1]-z[i])) if q else -1
pr=set();pos=0
for i,j,a in sorted(P,key=lambda p:-p[2]):
    if i in pr or j in pr:continue
    a_,b_=nal(i),nal(j)
    if a_>=0 and b_>=0 and a_!=b_ and a<.35:   # dvě skutečná auta: přesně na nálezy
        for k,n in((i,a_),(j,b_)):x[k],z[k]=N[n,:2];t[k]=math.radians(N[n,2]);pos+=1
        if o(i).intersection(o(j)).area/7.4<.22:continue
    pr.add(i if sk(i)<sk(j) else j)
print('vyřadit',len(pr),'zpřesněno',pos)
if 'zapis' in sys.argv:
    A[:,0]=np.round(x*10);A[:,1]=np.round(z*10);A[:,2]=np.round(np.degrees(t))%180;k=np.array([i not in pr for i in range(len(A))]);J['a']=A[k].astype(int).ravel().tolist();json.dump(J,open(f,'w'),separators=(',',':'));print('aut',k.sum())
