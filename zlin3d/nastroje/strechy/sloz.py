# složené střechy: půdorys = několik obdélníků, každý má hřeben, sklon a na koncích štít nebo valbu; tvar podle laseru (DMP 1 m)
import json,re,sys,math,numpy as np
from multiprocessing import Pool
from shapely.geometry import Polygon,box
from shapely import contains_xy
from shapely.affinity import rotate
S='/tmp/claude-0/s/296628641854/scratchpad/'
TY=[(a,h) for a in(0,1) for h in(0,1,2,3,4,5)]   # osa hřebene 0 = p, 1 = q; valba: 1 = na začátku, 2 = na konci
def shp(r,ty,p,q):
    a,h=ty;p0,p1,q0,q1=r
    if a:p,q,p0,p1,q0,q1=q,p,q0,q1,p0,p1
    if h>3:return p-p0 if h==4 else p1-p   # pultová: 4 stoupá k p1, 5 k p0
    d=(q1-q0)/2-np.abs(q-(q0+q1)/2)
    if h&1:d=np.minimum(d,p-p0)
    if h&2:d=np.minimum(d,p1-p)
    return d
def ls(d,y):
    k=np.ones(len(y),bool)
    for _ in range(3):
        dd,yy=d[k],y[k];v=dd.var()
        if v<.02:return None
        s=((dd-dd.mean())*(yy-yy.mean())).mean()/v;e=yy.mean()-s*dd.mean();r=np.abs(y-e-s*d);k=r<=max(.25,np.quantile(r,.85))
    return e,s
def trm(r):r=np.sort(r*r);return float(r[:max(1,int(.93*len(r)))].mean())
def rects(P,ex):
    c=np.array(P.simplify(.5).exterior.coords)[:-1]
    def cl(v,e):
        o=[]
        for t in sorted(v):
            if not o or t-o[-1][-1]>.8:o.append([t])
            else:o[-1].append(t)
        return sorted(set([float(np.mean(t)) for t in o]+e))
    ps,qs=cl(c[:,0],ex[0]),cl(c[:,1],ex[1])
    if len(ps)>16 or len(qs)>16:return []
    out=[]
    for a in range(len(ps)):
        for b in range(a+1,len(ps)):
            if ps[b]-ps[a]<3:continue
            for e in range(len(qs)):
                for f in range(e+1,len(qs)):
                    if qs[f]-qs[e]<3:continue
                    r=(ps[a],ps[b],qs[e],qs[f]);A=(ps[b]-ps[a])*(qs[f]-qs[e])
                    if A<14:continue
                    if box(ps[a],qs[e],ps[b],qs[f]).intersection(P).area>.92*A:out.append(r)
    return out
def cist(P):   # bez ostrých výběžků (chyby v půdorysu)
    if not P.is_valid:P=P.buffer(0)
    O=P.buffer(-.45,join_style=2).buffer(.45,join_style=2)
    if O.geom_type!='Polygon':O=max(O.geoms,key=lambda q:q.area,default=P)
    return O if O.is_valid and O.area>.86*P.area else P
def one(a):
    i,ring,mr,X,Z,Y=a;X=np.array(X);Z=np.array(Z);Y=np.array(Y);P=cist(Polygon(np.array(ring).reshape(-1,2)))
    if not P.is_valid or P.geom_type!='Polygon':return None
    R0=np.array(P.simplify(.4).exterior.coords);ed=np.diff(R0,axis=0);le=np.hypot(*ed.T);an=np.arctan2(ed[:,1],ed[:,0])
    A4=(np.exp(4j*an)*le).sum();th=np.angle(A4)/4;co,si=math.cos(th),math.sin(th)
    p=X*co+Z*si;q=-X*si+Z*co;Q=Polygon([(x*co+z*si,-x*si+z*co) for x,z in P.exterior.coords]);med=float(np.median(Y));flat=trm(Y-med)
    # současný tvar v modelu
    cur=flat
    if mr['t'] in(2,3,4):
        mrr=P.minimum_rotated_rectangle;c=np.array(mrr.exterior.coords)[:4];u=c[1]-c[0];w=c[3]-c[0];lu,lw=np.hypot(*u),np.hypot(*w)
        if lu<lw:u,w,lu,lw=w,u,lw,lu
        u/=lu;w/=lw;o=c.mean(0);pp=(X-o[0])*u[0]+(Z-o[1])*u[1];qq=(X-o[0])*w[0]+(Z-o[1])*w[1]
        d={2:lw/2-abs(qq),3:lu/2-abs(pp),4:np.minimum(lw/2-abs(qq),lu/2-abs(pp))}[mr['t']];cur=trm(Y-Y.mean()+0-(2*mr['k']*(d-d.mean())))
    elif mr['t']>4:return None
    CH=[];M=np.full(len(Y),np.nan);best=flat;ex=[[],[]]
    def ev(M):
        n=np.isnan(M);
        if n.any():
            M=M.copy();
            if n.mean()>.35:return 1e9
            M[n]=np.median(Y[n])
        return trm(Y-M)
    for it in range(4):
        C=rects(Q,ex);b=None
        if len(C)>400:C=sorted(C,key=lambda r:-(r[1]-r[0])*(r[3]-r[2]))[:400]
        for r in C:
            s=(p>=r[0]-.1)&(p<=r[1]+.1)&(q>=r[2]-.1)&(q<=r[3]+.1);n=s.sum()
            if n<10:continue
            new=s&(np.isnan(M)|(Y>np.nan_to_num(M,nan=-1e9)+.35))
            if new.sum()<max(7,.04*len(Y)):continue
            for ty in TY:
                d=shp(r,ty,p,q);W=(r[3]-r[2]) if ty[0]==0 else (r[1]-r[0]);Lh=(r[1]-r[0]) if ty[0]==0 else (r[3]-r[2])
                if ty[1] in(1,2) and Lh<.6*W or ty[1]==3 and Lh<.97*W:continue
                if ty[1]>3:W=2*Lh
                g=ls(d[new],Y[new])
                if not g or not (.12 if ty[1]>3 else .2)<g[1]<1.6 or g[1]*W/2<.7:continue
                if W>(30 if ty[1]>3 else 17):continue
                m=np.where(s,g[0]+g[1]*d,np.nan);N=np.fmax(M,m);sc=ev(N)
                if it==0:
                    # první kus hodnotit jen na své ploše a za nepokryté přičíst ploché
                    un=~s;sc=(trm(Y[s]-m[s])*s.sum()+(trm(Y[un]-np.median(Y[un]))*un.sum() if un.any() else 0))/len(Y)
                sc*=1+.03*(1 if ty[1]>3 else bin(ty[1]).count('1'))-.02*((r[1]-r[0])*(r[3]-r[2])/Q.area)
                if b is None or sc<b[0]:b=(sc,r,ty,g,N)
        if b is None or b[0]>best*(.6 if it==0 else .82):break
        best=b[0];M=b[4];CH.append((b[1],b[2],b[3]));r=b[1];ex[0].append((r[0]+r[1])/2);ex[1].append((r[2]+r[3])/2)
        if best<.02:break
    if not CH:return None
    fin=ev(M);un=np.isnan(M);uy=float(np.median(Y[un])) if un.sum()>8 else None
    return [i,round(math.sqrt(flat),2),round(math.sqrt(cur),2),round(math.sqrt(fin),2),th,[[*r,ty[0],ty[1],g[0],g[1]] for r,ty,g in CH],uy,round(float(un.mean()),2)]
if __name__=='__main__':
    ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
    html=open(S+'r52_vydano.html').read();V='\n'.join(l for l in html.split('\n') if len(l)<20000);ids=set(map(int,re.findall(r'(?<![\d.\-#\w])\d{3,5}(?![\d.\w])',V)))
    M=json.load(open(S+'strd.json'));T=[];sk={}
    def no(k):sk[k]=sk.get(k,0)+1
    for i,h,st,mr,ring,c,o in M:
        if mr is None:no('bez dat');continue
        P=cist(Polygon(np.array(ring).reshape(-1,2)))
        if not P.is_valid or P.geom_type!='Polygon' or not 30<P.area<1600:no('velikost');continue
        if (i in ids)!=(len(sys.argv)>1 and sys.argv[1]=='r'):no('ručně');continue
        Q=P.buffer(-.7)
        if Q.is_empty:no('úzké');continue
        x0,z0,x1,z1=Q.bounds;sx=.7 if P.area<350 else 1.
        X,Z=np.meshgrid(np.arange(x0,x1,sx),np.arange(z0,z1,sx));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z);X,Z=X[k],Z[k]
        if len(X)<25:no('málo bodů');continue
        Y=np.asarray(dsm(X,Z),float);k=np.isfinite(Y);X,Z,Y=X[k],Z[k],Y[k];md=np.median(Y);k=np.abs(Y-md)<7
        if k.mean()<.9:no('nerovné');continue
        X,Z,Y=X[k],Z[k],Y[k]
        if np.percentile(Y,92)-np.percentile(Y,8)<1.1:no('rovná');continue
        T.append((i,ring,mr,X.tolist(),Z.tolist(),Y.tolist()))
    if sys.argv[1:]==['u']:   # domy dřív rozdělené na části: zkusit celek
        from shapely.ops import unary_union
        Gr={}
        for m in M:
            if m[6]>=0 and m[3]:Gr.setdefault(m[6],[]).append(m)
        MM={m[0]:m for m in M};T=[];US={}
        for pa,ch in Gr.items():
            if pa not in MM or not MM[pa][3]:continue
            q=[MM[pa]]+ch;Ps=[cist(Polygon(np.array(m[4]).reshape(-1,2))) for m in q];U=unary_union([p.buffer(.12,join_style=2) for p in Ps]).buffer(-.12,join_style=2)
            if U.geom_type!='Polygon' or not 30<U.area<1600 or len(U.interiors):continue
            Q=U.buffer(-.7)
            if Q.is_empty:continue
            x0,z0,x1,z1=Q.bounds;X,Z=np.meshgrid(np.arange(x0,x1,.7),np.arange(z0,z1,.7));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z);X,Z=X[k],Z[k]
            if len(X)<25:continue
            Y=np.asarray(dsm(X,Z),float);md=np.median(Y);k=np.isfinite(Y)&(np.abs(Y-md)<7)
            if k.mean()<.9:continue
            US[pa]=[m[0] for m in ch];T.append((pa,np.array(U.exterior.coords)[:-1].ravel().tolist(),{'t':1},X[k].tolist(),Z[k].tolist(),Y[k].tolist()))
        json.dump([US,{t[0]:t[1] for t in T}],open(S+'slozug.json','w'))
    print(len(T),sk,flush=True)
    if len(sys.argv)>1 and sys.argv[1] not in 'ru':T=T[::int(sys.argv[1])]
    with Pool(4) as pl:R=[r for r in pl.imap_unordered(one,T,chunksize=8) if r]
    json.dump(R,open(S+({'r':'slozr.json','u':'slozu.json'}.get(''.join(sys.argv[1:]),'sloz.json')),'w'));mt={m[0]:m[3]['t'] for m in M if m[3]}
    g=[r for r in R if r[3]<.62*r[2] and r[3]<.75];print(len(R),len(g),'z plochých',sum(mt[r[0]]==1 for r in g),'kusů',np.bincount([len(r[5]) for r in g]))
