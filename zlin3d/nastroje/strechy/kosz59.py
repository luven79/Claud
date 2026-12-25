"""kosz59.py: kos59.json → zlin_doplnky.json klíč "k": [klíč x,z,kn (cm), okap dm, body [x,z od prvního vrcholu cm, výška nad okapem cm…], plochy [[body…]…], štíty [[body…]…], hřeben [body a,b]|0]"""
import json,math,sys,numpy as np
from shapely.geometry import Polygon,LineString,box
from shapely import STRtree
from shapely.geometry import Point
from skel import norm,kostra
S='/tmp/claude-0/s/296628641854/scratchpad/';D={q[0]:q for q in json.loads(json.loads(open(S+'dum59.txt').read()[5:]))}
R=[r for r in json.load(open(S+'kos59.json')) if r[1]=='ok' and (not r[12] or r[0]>=15000 or r[0] in set(map(int,sys.argv[1:])))];OV=.35
r5=lambda v:math.floor(v*100+.5)
IDS=[i for i,d in D.items() if len(d[1][0])>=6 and not d[6]];TP=[Polygon(np.array(D[i][1][0]).reshape(-1,2)).buffer(0) for i in IDS];TR=STRtree(TP);O=[];st=[0,0,0]
def clip(f,c,up):   # část plochy pod (nad) úrovní t=c
    o=[]
    for a,b in zip(f,f[1:]+f[:1]):
        A,B=(a[2]-c)*(1 if up else -1),(b[2]-c)*(1 if up else -1)
        if A>=0:o.append(a)
        if A*B<0:q=A/(A-B);o.append(tuple(a[k]+(b[k]-a[k])*q for k in range(3)))
    return o if len(o)>2 else None
for r in R:
    i=r[0];d=D[i];e,s,cap,g=r[4],r[5],r[6],r[7];o=d[1][0];K=kostra(norm(Polygon(np.array(o).reshape(-1,2),[np.array(q).reshape(-1,2) for q in d[1][1:]]).buffer(0)),r[16])
    F,E,_=K;F=[(k,[tuple(p) for p in f]) for k,f in F];n=len(F);V=[];VI={};FA=[];SW=[]
    near=lambda x,z:any(IDS[j]!=i and TP[j].contains(Point(x,z)) for j in TR.query(Point(x,z)))
    ov={}
    for k,(dd,nn,c,a,b) in enumerate(E):
        L=math.dist(a,b);ov[k]=0 if sum(near(a[0]+dd[0]*L*q-nn[0]*.5,a[1]+dd[1]*L*q-nn[1]*.5) for q in(.2,.5,.8))>=2 else OV
    GA={F[j][0]:nb for j,nb in g}
    # štíty: vrchol valby se posune na hranu
    for j,nb in g:
        k,f=F[j];ap=max(f,key=lambda p:p[2]);ed=E[k];q1,q2=E[F[nb[0]][0]],E[F[nb[1]][0]]
        u=q1[0]-q2[0];u=u/np.hypot(*u);p=np.array(ap[:2]);t=(ed[2]-ed[1]@p)/(ed[1]@u);np_=p+u*t;new=(float(np_[0]),float(np_[1]),ap[2])
        for m in nb:
            km,fm=F[m];F[m]=(km,[new if math.dist(q[:2],ap[:2])<.03 else q for q in fm])
        # když sousední plochy vrchol neměly, nic se nemění
        F[j]=(k,None);SW.append([(*ed[3],0.),(*ed[4],0.),new])
    polys=[]
    for k,f in F:
        if f is None:continue
        if cap is None:polys.append(f)
        else:
            a=clip(f,cap,0);b=clip(f,cap,1)
            if a:polys.append(a)
            if b:polys.append([(x,z,cap) for x,z,_ in b])
    # přesahy: pás podél okapu a podél štítu
    nx={k:next((q for q,E2 in enumerate(E) if math.dist(E2[3],E[k][4])<1e-6),None) for k in range(len(E))};pv={v:k for k,v in nx.items()}
    def roh(k1,k2):   # roh mezi hranou k1 a následující k2 s přesahy
        M=np.array([E[k1][1],E[k2][1]]);return np.linalg.solve(M,[E[k1][2]-ov[k1],E[k2][2]-ov[k2]]) if abs(np.linalg.det(M))>.12 else np.array(E[k1][4])-E[k1][1]*ov[k1]
    for k,(dd,nn,c,a,b) in enumerate(E):
        if not ov[k]:continue
        A=roh(pv[k],k);B=roh(k,nx[k])
        if k in GA:
            ap=next(w[2] for w in SW if math.dist(w[0][:2],a)<1e-6);w=-nn*ov[k];tA=-ov[pv[k]];tB=-ov[nx[k]]
            am=np.array(ap[:2])+w;c2=cap
            for q0,Q,tq in((a,A,tA),(b,B,tB)):polys.append([(*q0,0.),(float(Q[0]),float(Q[1]),tq),(float(am[0]),float(am[1]),ap[2]),ap])
        else:polys.append([(*a,0.),(*b,0.),(float(B[0]),float(B[1]),-ov[k]),(float(A[0]),float(A[1]),-ov[k])])
    x0,z0=o[0],o[1]
    def vi(p,tm=1):
        q=(r5(p[0]-x0),r5(p[1]-z0),round(p[2]*s*100))
        if q not in VI:VI[q]=len(V);V.append(q)
        return VI[q]
    FL=[]
    for f in polys:
        l=[]
        for p in f:
            v=vi(p)
            if not l or l[-1]!=v:l.append(v)
        if len(l)>1 and l[0]==l[-1]:l.pop()
        if len(set(l))>2:FL.append(l)
    WL=[[vi(p) for p in w] for w in SW]
    # nejdelší vodorovný hřeben
    hb=0;hl=2.5
    for f in FL:
        for a,b in zip(f,f[1:]+f[:1]):
            A,B=V[a],V[b]
            if A[2]>120 and abs(A[2]-B[2])<8 and A[2]>.8*max(v[2] for v in V):
                q=math.dist(A[:2],B[:2])/100
                if q>hl:hl=q;hb=[a,b]
    O.append([r5(o[0]),r5(o[1]),(r5(o[2])+r5(o[3]))*100+len(o),round(e*10),[c for v in V for c in v],FL,WL,hb]);st[0]+=1;st[1]+=len(g);st[2]+=len(FL)
P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'));P['k']=O;json.dump(P,open('/home/user/Claud/zlin3d/zlin_doplnky.json','w'),separators=(',',':'),ensure_ascii=False)
print(st,len(json.dumps(O,separators=(',',':'))))
