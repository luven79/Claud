import json,numpy as np,subprocess,os,sys
sys.path[:0]=[]
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
P='/tmp/claude-0/s/296628641854/scratchpad/'
Z={r[0]:r for r in json.load(open(P+'foto/zarov.json'))}
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['b'];_p=json.load(open(P+'pryc.json'));pr={x for y in _p for x in (y if isinstance(y,list) else [y]) if isinstance(x,int)}
N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n'];Dn=len(D)
for q in N:D.append([0,0,'','',[[v/10 for v in q[0]]]])
B=[];I=[]
cam=np.array([[r[1],r[2]] for r in Z.values()]);ks=list(Z)
for i,b in enumerate(D):
    if i<Dn and i in pr:continue
    r=np.array(b[4][0]).reshape(-1,2)
    if len(r)<3 or np.hypot(*(cam-r.mean(0)).T).min()>60:continue
    q=Polygon(r).buffer(0)
    if q.area>45:B.append(q);I.append(i)
T=STRtree(B);out=[]
for n,i in enumerate(I):
    r=np.array(D[i][4][0]).reshape(-1,2)
    if Polygon(r).exterior.is_ccw:r=r[::-1]
    best=[]
    for j in range(len(r)):
        a=r[j];b=r[(j+1)%len(r)];Lg=np.hypot(*(b-a))
        if Lg<4.5:continue
        m=(a+b)/2;t=(b-a)/Lg;nn=np.array([t[1],-t[0]])
        if B[n].contains(Point(m+nn*.3)):nn=-nn
        for k in ks:
            c=np.array(Z[k][1:3]);v=c-m;d=np.hypot(*v)
            if d>38 or d<4:continue
            cs=v@nn/d
            if cs<.42 or Z[k][5]>3.6:continue
            ln=LineString([m+nn*.4,c]);
            if any(I[h]!=i and B[h].intersects(ln) for h in T.query(ln)):continue
            best.append((round(d/cs**.7+Z[k][5]*2,1),j,k,a.tolist(),b.tolist(),nn.tolist(),round(d,1),Lg))
    best.sort(key=lambda x:x[0]);W={}
    for x in best:
        W.setdefault(x[1],[]).append(x)
    for j,l in W.items():out.append([i]+list(l[0][1:])+[l[1][2] if len(l)>1 else None])
json.dump(out,open(P+'foto/pruceli.json','w'));print('domů',len({o[0] for o in out}),'stěn',len(out),'panoramat',len({o[2] for o in out}))
