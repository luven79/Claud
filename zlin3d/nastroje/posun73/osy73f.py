"""osy73f.py – nové osy a šířky z osy73b.pkl: po úsecích ~50 m kvantily okrajů; jen kde je měření stálé -> osy73f.json {k:[line,w,[[t,a,b],…]]}"""
import numpy as np,json,sys
from osy73s import P,D,geo
from shapely.geometry import LineString,Polygon
from shapely import STRtree,points,distance
Z='/home/user/Claud/zlin3d/';S=json.load(open(Z+'zlin_sirky.json'))
FT=('footway','path','cycleway','pedestrian','steps');RD=('residential','tertiary','secondary','unclassified','service');RDV=RD+('primary','motorway','track')
Ls=lambda c:[p for p in P.values() if p[1] in c and len(p[4])>=4]
fl=Ls(FT);TF=STRtree([LineString(np.array(p[4]).reshape(-1,2)) for p in fl]);rl=Ls(RDV);GR=np.array([LineString(np.array(p[4]).reshape(-1,2)) for p in rl],object);WR=np.array([(p[2] or 5)/2 for p in rl]);TR=STRtree(GR);IR=np.array([p[0] for p in rl])
AV=STRtree([Polygon(np.array(r[1]).reshape(-1,2)).buffer(.3) for r in S['av']+S['pp'] if len(r[1])>=6])
def dotaz(T,q,d,n):
    f=np.zeros(n,bool);i,_=T.query(q,predicate='dwithin',distance=d);f[i]=1;return f
def fit(k):
    t,A,B=D[k];p=P[k];foot=p[1] in FT
    if p[5] or p[6] or p[1] not in FT+RD or p[1]=='steps':return None
    c,n=geo(k,t);w=p[2] or 5;m=len(t);sh=(A+B)/2;W=B-A;Lp=points(c+n*np.nan_to_num(A)[:,None]);Rp=points(c+n*np.nan_to_num(B)[:,None])
    if foot:
        X=points(c+n*np.nan_to_num(sh)[:,None]);i,j=TR.query(X,predicate='dwithin',distance=10);bl=np.zeros(m,bool);np.logical_or.at(bl,i,distance(X[i],GR[j])<WR[j]+.5);g=np.isfinite(A)&~bl&(W<4.6)&(W>.9)
    else:
        f=dotaz(TF,Lp,2.6,m)|dotaz(TF,Rp,2.6,m)|dotaz(AV,Lp,1.,m)|dotaz(AV,Rp,1.,m)
        # křižovatky: cizí vozovka blíž než 3 m k okraji
        i,j=TR.query(points(c),predicate='dwithin',distance=9);o=(IR[j]!=k)&(distance(points(c)[i],GR[j])<WR[j]+1.);f[i[o]]=1
        g=np.isfinite(A)&~f&(W>max(2.3,w*.5))&(W<min(w+4.5,11.5))
    if g.sum()<max(10,.2*m):return None
    U=max(1,round(m/50));K=[]
    for u in range(U):
        a,b=m*u//U,m*(u+1)//U;h=np.flatnonzero(g[a:b])+a
        if len(h)<10:continue
        qa,qb=A[h],B[h];ia=np.subtract(*np.percentile(qa,[75,25]));ib=np.subtract(*np.percentile(qb,[75,25]))
        if ia>.8 or ib>.8:continue
        ea,eb=np.percentile(qa,60),np.percentile(qb,40);K.append([float(np.median(t[h])),float(ea),float(eb)])
    if not K:return None
    K=np.array(K);tw=float(np.median(K[:,2]-K[:,1]))-(.3 if not foot else .1);mn,mx=(1.2,4.5) if foot else (2.6,10.5);tw=min(max(tw,mn),mx);s=(K[:,1]+K[:,2])/2
    lim=.45 if foot else .45;ds=abs(s).max();dw=tw-w
    # šířka se mění jen při zřetelném rozdílu
    nw=round(tw,1) if abs(dw)>(.6 if foot else .7) else w
    if ds<lim and nw==w:return None
    return K,s,nw
if __name__=='__main__':
    R={};
    for k in D:
        r=fit(k)
        if r:R[k]=r
    rt=lambda q:sum(D[k][0][-1] for k in q);F=[k for k in R if P[k][1] in FT];V=[k for k in R if k not in F]
    print('chodníků',len(F),round(rt(F)),'m; ulic',len(V),round(rt(V)),'m; změna šířky ulic',sum(R[k][2]!=P[k][2] for k in V),'posun>1 m',sum(abs(R[k][1]).max()>1 for k in V))
    json.dump({str(k):[K.tolist(),s.tolist(),nw] for k,(K,s,nw) in R.items()},open('osy73f.json','w'))
