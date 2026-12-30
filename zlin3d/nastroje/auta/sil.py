# auta v řadě u obrubníku: natočení podle osy ulice, ne podle odhadu sítě (uživatel 30. 12. 2026 „dost šikmé stání“)
import json,sys,numpy as np,math
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
J=json.loads(json.loads(open('cerp/sil.txt').read()[5:]));C=np.array(J['c'],float)
ok={'primary','secondary','tertiary','residential','unclassified','living_street','service','primary_link','secondary_link','tertiary_link','trunk'}
L=[];W=[]
for c,w,n,p in J['r']:
    if c in ok and len(p)>=4:L.append(LineString([(p[k],p[k+1]) for k in range(0,len(p),2)]));W.append((w,c))
T=STRtree(L);out=[]
def smer(l,s):
    a=l.interpolate(max(0,s-4));b=l.interpolate(min(l.length,s+4));return math.degrees(math.atan2(b.y-a.y,b.x-a.x))
rz=lambda a,b:(a-b+90)%180-90
for i,q in enumerate(C):
    P=Point(q[0]/10,q[1]/10);best=None
    for j in T.query(P.buffer(11)):
        l=L[j];d=l.distance(P);e=d-W[j][0]/2
        if e>2.6:continue      # auto dál než pruh stání u kraje
        s=l.project(P)
        if s<.3 or s>l.length-.3:continue
        r=rz(q[2],smer(l,s))
        if abs(r)<30 and (best is None or e<best[0]):best=(e,r,j,s,d)
    if best:out.append((i,)+best)
O=np.array([(o[0],o[1],o[2]) for o in out]);print('aut',len(C),'podél ulice',len(O));print('odchylka p50/75/90/97',np.percentile(abs(O[:,2]),[50,75,90,97]).round(1),'>5°',(abs(O[:,2])>5).sum(),'>10°',(abs(O[:,2])>10).sum())
h=C[:,4:]/100;ro=(h[:,0]+h[:,3]-h[:,1]-h[:,2])/2/1.6;pi=(h[:,0]+h[:,1]-h[:,2]-h[:,3])/2/3.2
print('příčný sklon % p50/90/97',(np.percentile(abs(ro),[50,90,97])*100).round(1))
m=np.hypot((C[:,0]/10-700),(C[:,1]/10+130))<65
for i in np.where(m)[0]:
    o=[x for x in out if x[0]==i];print(C[i,:3],'příčně %.1f podél %.1f'%(ro[i]*100,pi[i]*100),[round(v,1) for v in o[0][1:3]] if o else '')
json.dump([[int(o[0]),round(float(o[2]),2),round(o[1],2),round(o[4],2)] for o in out],open('cerp/sil.json','w'))
