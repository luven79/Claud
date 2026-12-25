"""skel.py: střecha z kostry půdorysu (stejný sklon ze všech okapů). kostra(rings) → [(číslo hrany, [(x,z,t)…])…], t = vzdálenost od okapu"""
import math,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import polygonize,unary_union
def norm(P):
    P=Polygon(P.exterior,[h for h in P.interiors if Polygon(h).area>4]).simplify(.18);R=[]
    for r,s in [(P.exterior,1)]+[(h,-1) for h in P.interiors]:
        c=[tuple(p) for p in np.array(r.coords)[:-1]]
        if (sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))>0)!=(s>0):c=c[::-1]
        ch=True
        while ch and len(c)>3:   # téměř přímé vrcholy a krátké hrany pryč
            ch=False
            for i in range(len(c)):
                a,b,d=c[i-1],c[i],c[(i+1)%len(c)];u=(b[0]-a[0],b[1]-a[1]);v=(d[0]-b[0],d[1]-b[1]);lu,lv=math.hypot(*u),math.hypot(*v)
                if lu<.05 or lv<.05 or abs(u[0]*v[1]-u[1]*v[0])/(lu*lv)<.05 and u[0]*v[0]+u[1]*v[1]>0:c.pop(i);ch=True;break
        R.append(c)
    return R
def kostra(R,seed=1):
    g=np.random.default_rng(seed);E=[];L=[]
    for c in R:
        c=[(x+g.uniform(-2e-3,2e-3),z+g.uniform(-2e-3,2e-3)) for x,z in c];n=len(c);l=[]
        for i in range(n):
            a,b=c[i],c[(i+1)%n];d=np.array([b[0]-a[0],b[1]-a[1]]);d/=np.hypot(*d);nn=np.array([-d[1],d[0]]);l.append(len(E));E.append((d,nn,float(nn@np.array(a)),a,b))
        L.append(l)
    def vtx(i,j):   # průsečík posouvaných hran i,j: p = A + B t
        M=np.array([E[i][1],E[j][1]]);D=np.linalg.det(M)
        if abs(D)<1e-9:return None
        I=np.linalg.inv(M);return I@np.array([E[i][2],E[j][2]]),I@np.ones(2)
    seg=[[] for _ in E]
    def arc(i,j,p,q,t0,t1):
        for k in(i,j):seg[k].append((p,q))
    # smyčka: [(hrana, vrchol před ní: (A,B), začátek p0,t0)]
    def mk(l,t0,old=None):
        o=[]
        for k in range(len(l)):
            v=vtx(l[k-1],l[k])
            if v is None:return None
            o.append([l[k],v,v[0]+v[1]*t0,t0])
        return o
    LP=[mk(l,0.) for l in L]
    if any(l is None for l in LP):return None
    t=0.;it=0
    while LP:
        it+=1
        if it>400:return None
        best=None
        for li,l in enumerate(LP):
            n=len(l)
            for k in range(n):
                e,(A,B),_,_=l[k];A2,B2=l[(k+1)%n][1];d=E[e][0];l0=(A2-A)@d;l1=(B2-B)@d
                if l1<-1e-12:
                    te=-l0/l1
                    if te>=t-1e-7 and (best is None or te<best[0]):best=(te,'h',li,k)
                ep=l[k-1][0];
                if E[ep][0][0]*d[1]-E[ep][0][1]*d[0]<-1e-6:   # vydutý vrchol
                    for lj,m in enumerate(LP):
                        for q in range(len(m)):
                            f=m[q][0]
                            if f in(e,ep):continue
                            nf,cf=E[f][1],E[f][2];b=nf@B-1
                            if abs(b)<1e-12:continue
                            ts=(cf-nf@A)/b
                            if ts<t-1e-7 or best is not None and ts>=best[0]:continue
                            p=A+B*ts;df=E[f][0];C,D=m[q][1];C2,D2=m[(q+1)%len(m)][1]
                            if (p-(C+D*ts))@df>=-1e-6 and ((C2+D2*ts)-p)@df>=-1e-6 and nf@(A+B*(ts-.01))-cf-(ts-.01)>0:best=(ts,'s',li,k,lj,q)
        if best is None:return None
        te=max(best[0],t);t=te
        def end(l,ks):
            for k in ks:
                e=l[k][0];ep=l[k-1][0];A,B=l[k][1];p=A+B*te;arc(ep,e,(*l[k][2],l[k][3]),(*p,te),0,0)
        if best[1]=='h':
            li,k=best[2:];l=LP[li];n=len(l)
            if n<=3:end(l,range(n));LP.pop(li);continue
            k2=(k+1)%n;end(l,[k,k2]);ea,eb=l[k-1][0],l[k2][0];A,B=l[k][1];p=A+B*te;v=vtx(ea,eb)
            l[k2]=[eb,v,p,te]
            l.pop(k)
            if len(l)==2:
                # zbylé dvě hrany: hřeben mezi oběma konci
                a,b=l[0],l[1];pa=a[1][0]+a[1][1]*te if a[1] is not None else a[2];pb=b[1][0]+b[1][1]*te if b[1] is not None else b[2]
                pa=a[2] if a[3]==te else pa;pb=b[2] if b[3]==te else pb
                for q,pp in((a,pa),(b,pb)):
                    if q[3]<te:arc(a[0],b[0],(*q[2],q[3]),(*pp,te),0,0)
                arc(a[0],b[0],(*pa,te),(*pb,te),0,0);LP.pop(li)
            elif v is None:return None
        else:
            li,k,lj,q=best[2:];l=LP[li];m=LP[lj];e,ep=l[k][0],l[k-1][0];f=m[q][0];A,B=l[k][1];p=A+B*te;end(l,[k])
            v1=vtx(ep,f);v2=vtx(f,e)
            if v1 is None or v2 is None:return None
            if li==lj:
                n=len(l);# smyčka 1: e … hrana před f, f ; smyčka 2: f … ep
                a=[];i=k
                while i!=q:a.append(l[i]);i=(i+1)%n
                b=[];i=(q+1)%n
                while i!=k:b.append(l[i]);i=(i+1)%n
                a[0]=[e,v2,p,te];nl1=a+[[f,l[q][1],l[q][2],l[q][3]]]
                nl2=[[f,v1,p,te]]+b;LP.pop(li);new=[nl1,nl2]
            else:
                n=len(l);M=len(m);a=[l[(k+i)%n] for i in range(n)];b=[m[(q+1+i)%M] for i in range(M-1)]
                a[0]=[e,v2,p,te];new=[a+[[f,v1,p,te]]+b+[[f,m[q][1],m[q][2],m[q][3]]]]
                for i in sorted((li,lj),reverse=True):LP.pop(i)
            for l in new:
                if len(l)==2:
                    a,b=l
                    pa=a[1][0]+a[1][1]*te;pb=b[1][0]+b[1][1]*te
                    if np.hypot(*(pa-pb))>300:return None
                    for q9,pp in((a,pa),(b,pb)):
                        if q9[3]<te:arc(a[0],b[0],(*q9[2],q9[3]),(*pp,te),0,0)
                    arc(a[0],b[0],(*pa,te),(*pb,te),0,0)
                elif len(l)>2:LP.append(l)
    F=[]
    for i,(d,nn,c,a,b) in enumerate(E):
        ls=[LineString([(round(x,2),round(z,2)) for x,z in(a,b)])]
        for p,q in seg[i]:
            s=[(round(p[0],2),round(p[1],2)),(round(q[0],2),round(q[1],2))]
            if s[0]!=s[1]:ls.append(LineString(s))
        G=list(polygonize(unary_union(ls)))
        if not G:F.append((i,None));continue
        g=max(G,key=lambda q:q.area);F.append((i,[(x,z,max(0.,float(nn@np.array([x,z])-c))) for x,z in g.exterior.coords[:-1]]))
    A0=Polygon(R[0],R[1:]).area;A1=sum(Polygon([q[:2] for q in f]).area for _,f in F if f)
    return F,E,abs(A1-A0)/A0
if __name__=='__main__':
    for P in([(0,0),(20,0),(20,8),(0,8)],[(0,0),(20,0),(20,8),(8,8),(8,20),(0,20)],[(0,0),(30,0),(30,8),(20,8),(20,15),(12,15),(12,8),(0,8)]):
        r=kostra(norm(Polygon(P)));print(None if r is None else (round(r[2],4),[(i,[(round(x,1),round(z,1),round(t,1)) for x,z,t in f] if f else None) for i,f in r[0]]))
    r=kostra(norm(Polygon([(0,0),(30,0),(30,30),(0,30)],[[(8,8),(22,8),(22,22),(8,22)]])));print(None if r is None else (r[2],r[0]))
