"""Budovy s křídly různé výšky: půdorys se podle laseru rozdělí na části (řezy rovnoběžné se stěnami, přichycené na rohy),
každá část dostane vlastní výšku, případně sedlovou/valbovou střechu. Jen kde to laseru prokazatelně odpovídá líp než současný model.
python3 cleny.py strv4_XX.pkl dumXX.txt  ->  cleny.json"""
import json,sys,math,pickle,re,numpy as np,importlib.util,collections
from multiprocessing import Pool
from shapely.geometry import Polygon,box,MultiPolygon
from shapely.ops import unary_union
from shapely import contains_xy
from shapely.affinity import rotate
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load(S+'t5/G0.npy')
sp=importlib.util.spec_from_file_location('sloz',S+'sloz.py');SL=importlib.util.module_from_spec(sp);sp.loader.exec_module(SL)
gr=lambda X,Z:G0[np.clip(((np.asarray(Z)+6800)/2).astype(int),0,G0.shape[0]-1),np.clip(((np.asarray(X)+7250)/2).astype(int),0,G0.shape[1]-1)]
def body(P,st):
    a,b,c,d=P.bounds;X,Z=np.meshgrid(np.arange(math.floor(a)+st/2,c,st),np.arange(math.floor(b)+st/2,d,st));X=X.ravel();Z=Z.ravel();k=contains_xy(P,X,Z);return X[k],Z[k]
def pls(g,m=1):return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
def fit(P,Y0):
    Q=P.buffer(-.6)
    if Q.is_empty or P.area>1600:return None
    X,Z=body(Q,.6 if P.area<350 else 1.)
    if len(X)<20:return None
    Y=np.asarray(dsm(X,Z),float);md=np.median(Y);k=np.isfinite(Y)&(abs(Y-md)<6);X,Z,Y=X[k],Z[k],Y[k]
    if len(Y)<20 or np.percentile(Y,92)-np.percentile(Y,8)<.9:return None
    r=SL.one((0,list(np.array(P.exterior.coords)[:-1].ravel()),{'t':1},X.tolist(),Z.tolist(),Y.tolist()))
    return r if r and r[3]<=.45 and r[3]<.6*r[1] else None
def nizka(P):
    # velká střecha s mírným sklonem (sedlo, valba, pult) na jednom obdélníku
    R=np.array(P.minimum_rotated_rectangle.exterior.coords)
    if len(R)<5:return None
    u=R[1]-R[0];w=R[2]-R[1];A=np.hypot(*u)*np.hypot(*w)
    if P.area<.88*A or min(np.hypot(*u),np.hypot(*w))<5:return None
    th=math.atan2(u[1],u[0]);co,si=math.cos(th),math.sin(th);Q=P.buffer(-1.)
    if Q.is_empty:return None
    X,Z=body(Q,1. if P.area<4000 else 2.)
    if len(X)<20:return None
    Y=np.asarray(dsm(X,Z),float);k=np.isfinite(Y);X,Z,Y=X[k],Z[k],Y[k]
    if len(Y)<20:return None
    k=Y<np.percentile(Y,97)+.3;X,Z,Y=X[k],Z[k],Y[k];p=X*co+Z*si;q=-X*si+Z*co;pr=R[:,0]*co+R[:,1]*si;qr=-R[:,0]*si+R[:,1]*co;r=(pr.min(),pr.max(),qr.min(),qr.max());fl=math.sqrt(SL.trm(Y-np.median(Y)));B=None
    for ty in SL.TY:
        W,Lh=(r[3]-r[2],r[1]-r[0])[::1 if ty[0]==0 else -1]
        if ty[1] in(1,2) and Lh<.6*W or ty[1]==3 and Lh<.97*W:continue
        d=SL.shp(r,ty,p,q);g=SL.ls(d,Y);run=Lh if ty[1]>3 else W/2
        if not g or not .03<g[1]<1.2 or not .6<g[1]*run<9:continue
        e=math.sqrt(SL.trm(Y-g[0]-g[1]*d))
        if B is None or e<B[0]:B=(e,ty,g)
    if not B or B[0]>.5*fl or B[0]>.4:return None
    return [0,fl,fl,B[0],th,[[*r,B[1][0],B[1][1],B[2][0],B[2][1]]],None,0]
def fit2(P):return fit(P,0) or nizka(P)
VOLNE=False
def deleni(P,X,Z,V,th,minA):
    WM=2.9 if P.area>120 else 2.2
    co,si=math.cos(th),math.sin(th);p=X*co+Z*si;q=-X*si+Z*co;R=np.array(P.exterior.coords);VP=[np.unique((R[:,0]*co+R[:,1]*si)),np.unique((-R[:,0]*si+R[:,1]*co))]
    L=[(np.arange(len(V)),(-1e9,1e9,-1e9,1e9))];fin=[]
    while L:
        k,bx=L.pop();v=V[k];n=len(k);best=None
        if n>=30 and v.std()>.35:   # celek už je jedna šikmá střecha
            a,b,c,d=[max(-2e4,min(2e4,t)) for t in bx];g=pls(P.intersection(Polygon([(u*co-w*si,u*si+w*co) for u,w in((a,c),(b,c),(b,d),(a,d))])),.5)
            if len(g)==1 and not g[0].interiors and fit2(g[0]):fin.append((k,bx));continue
        if n>=2*minA and len(L)+len(fin)<14:
            c0=v.sum();s2=(v*v).sum();E=s2-c0*c0/n
            if E/n>.18:
                for ax,t in((0,p[k]),(1,q[k])):
                    o=np.argsort(t);ts=t[o];vs=v[o];cs=np.cumsum(vs);m=np.arange(1,n+1);e=s2-cs**2/m-np.divide((c0-cs)**2,n-m,out=np.zeros(n),where=n>m)
                    ok=(m>=minA)&(n-m>=minA)&(ts-ts[0]>WM)&(ts[-1]-ts>WM)&(np.append(ts[1:],ts[-1])-ts>1e-6)
                    if not ok.any():continue
                    # skutečný skok, ne místo uprostřed šikmé střechy: rozdíl přes řez musí být větší než sklon po obou stranách
                    bn=np.floor((ts-ts[0])/.5).astype(int);nb=bn[-1]+1;pr=np.bincount(bn,vs,nb)/np.maximum(1,np.bincount(bn,minlength=nb));cs2=np.append(0,np.cumsum(pr));mn=lambda a,b:(cs2[np.clip(b,0,nb)]-cs2[np.clip(a,0,nb)])/np.maximum(1,np.clip(b,0,nb)-np.clip(a,0,nb))
                    jn=np.arange(nb)+1;Lb,Ra=mn(jn-4,jn-1),mn(jn+1,jn+4);L2=mn(jn-9,jn-6);R2=mn(jn+6,jn+9);J=abs(Lb-Ra);sl=np.maximum(np.where(jn>=9,abs(Lb-L2),0),np.where(jn+9<=nb,abs(Ra-R2),0));ok&=((J>.45)&(J>1.5*sl))[bn] if not VOLNE else True
                    if not ok.any():continue
                    e=np.where(ok,e,1e18);j=int(e.argmin());g=E-e[j]
                    if best is None or g>best[0]:best=(g,ax,(ts[j]+ts[min(n-1,j+1)])/2,abs(cs[j]/(j+1)-(c0-cs[j])/(n-j-1)))
                if best and not(best[0]>.12*E and best[0]>.02*len(V) and best[3]>.7):best=None
        if best is None:fin.append((k,bx));continue
        _,ax,c,_=best;w=VP[ax][np.argmin(abs(VP[ax]-c))];c=w if abs(w-c)<.9 else round(c*4)/4;t=(p,q)[ax][k];b1=list(bx);b2=list(bx);b1[ax*2+1]=c;b2[ax*2]=c;A,B=k[t<=c],k[t>c]
        if len(A)<minA*.6 or len(B)<minA*.6:fin.append((k,bx));continue
        L+=[(A,tuple(b1)),(B,tuple(b2))]
    O=[]
    for k,bx in fin:
        a,b,c,d=[max(-2e4,min(2e4,t)) for t in bx];W=Polygon([(u*co-w*si,u*si+w*co) for u,w in((a,c),(b,c),(b,d),(a,d))])
        for g in pls(P.intersection(W),.5):O.append([g,None])
    return O
def med(P):
    for e in(-1.,-.5,0):
        Q=P.buffer(e)
        if not Q.is_empty:
            X,Z=body(Q,.5)
            if len(X)>=6:
                v=np.asarray(dsm(X,Z),float);v=v[np.isfinite(v)]
                if len(v)>5:
                    m=float(np.median(v));return m,float(np.median(abs(v-m)))
    return None
def rozp(P):
    Q=P.buffer(-1.);Q=P.buffer(-.5) if Q.is_empty else Q
    if Q.is_empty:return 0
    X,Z=body(Q,.5);v=np.asarray(dsm(X,Z),float);v=v[np.isfinite(v)];return float(np.percentile(v,90)-np.percentile(v,10)) if len(v)>8 else 0
def uni(a,b,P):
    u=unary_union([a.buffer(.05,join_style=2),b.buffer(.05,join_style=2)]).buffer(-.05,join_style=2).intersection(P);u=pls(u);return max(u,key=lambda z:z.area) if u else a
def vysky(parts,X,Z):
    y=np.full(len(X),np.nan)
    for g,h,K,th,*_ in parts:
        k=contains_xy(g.buffer(.02),X,Z)&np.isnan(y)
        if not k.any():continue
        if K:
            co,si=math.cos(th),math.sin(th);p=X[k]*co+Z[k]*si;q=-X[k]*si+Z[k]*co;M=np.full(k.sum(),np.nan)
            for r in K:
                s=(p>=r[0]-.1)&(p<=r[1]+.1)&(q>=r[2]-.1)&(q<=r[3]+.1);M=np.fmax(M,np.where(s,r[6]+r[7]*SL.shp(tuple(r[:4]),(r[4],r[5]),p,q),np.nan))
            y[k]=np.where(np.isnan(M),h,M)
        else:y[k]=h
    return y
cena=lambda d:float(np.minimum(abs(d),4).mean())
def dum(a):
    i,rings,cur=a[:3];P=Polygon(np.array(rings[0]).reshape(-1,2),[np.array(r).reshape(-1,2) for r in rings[1:]])
    if not P.is_valid:P=P.buffer(0)
    if P.geom_type!='Polygon' or P.area<18:return i,'půdorys',None
    # „dvůr“, který je ve skutečnosti zastřešený
    H=[];F=[]
    for r in P.interiors:
        h=Polygon(r);Q=h.buffer(-1.)
        if Q.is_empty:F.append(h);continue
        X,Z=body(Q,1.);v=np.asarray(dsm(X,Z),float)-gr(X,Z)
        if len(v)>5 and (v>2.6).mean()>.9 and np.percentile(v,75)-np.percentile(v,25)<1.5:F.append(h)
        else:H.append(r)
    zast=sum(h.area for h in F)
    if F:P=Polygon(P.exterior,H)
    Xc,Zc=cur[:,0]+.5,cur[:,1]+.5;Yc=cur[:,2]/10
    Pi=P.buffer(-.8);Pi=P if Pi.is_empty else Pi
    k=contains_xy(Pi,Xc,Zc);v=np.asarray(dsm(Xc,Zc),float);k&=np.isfinite(v)
    if k.sum()<8:return i,'málo bodů',None
    g=float(np.median(gr(Xc,Zc)));gm=float(gr(Xc,Zc).min())
    if (v[k]-gr(Xc[k],Zc[k])>1.7).mean()<.75:return i,'v laseru nestojí',None
    d0=(Yc-v)[k];c0=cena(d0);w0=float((abs(d0)>1).mean())
    s=float(np.median(d0));c1=cena(d0-s);w1=float((abs(d0-s)>1).mean())
    st=1. if P.area>90 else .5;X,Z=body(P.buffer(-.5) if P.area>60 else P,st)
    if len(X)<12:return i,'málo bodů',None
    V=np.asarray(dsm(X,Z),float);n=np.isfinite(V);X,Z,V=X[n],Z[n],V[n];lo,hi=np.percentile(V,[1,97]);V=np.clip(V,lo,hi+.5)
    # hrubost: strom nad střechou se pozná podle neklidného povrchu
    R0=np.array(P.simplify(.3).exterior.coords);ed=np.diff(R0,axis=0);le=np.hypot(*ed.T);an=np.arctan2(ed[:,1],ed[:,0]);TH=[np.angle((np.exp(4j*an)*le).sum())/4]
    for t in an[np.argsort(-le)[:3]]:
        t=(t+math.pi/4)%(math.pi/2)-math.pi/4
        if all(abs((t-u+math.pi/4)%(math.pi/2)-math.pi/4)>.12 for u in TH):TH.append(t)
    minA=max(8,.025*P.area)/st**2;B=None
    for th in TH[:3]:
        G=[]
        for q,_ in deleni(P,X,Z,V,th,minA):
            m=med(q);G.append([q,m[0] if m else None,[],0])
        # úzké zbytky a stejně vysoké sousední díly spojit
        ch=True
        while ch and len(G)>1:
            ch=False;G.sort(key=lambda q:q[0].area)
            for a_ in range(len(G)):
                q=G[a_];tn=q[0].buffer(-1.35 if P.area>120 else -1.).is_empty or q[0].area<7;c=[]
                for b_ in range(len(G)):
                    if a_==b_:continue
                    r=G[b_];L=q[0].buffer(.05).intersection(r[0].buffer(.05)).area/.1
                    if L>1.2:c.append((abs((q[1] if q[1] is not None else 1e3)-(r[1] or 0)),-L,b_))
                if not c:continue
                c.sort();dh,_,b_=c[0]
                uz=q[0].buffer(-1.8).is_empty and dh<1.3 and P.area>120   # úzký schůdek
                if dh<.7 or tn or uz:
                    if tn and dh>=.7:b_=min(c,key=lambda t:t[1])[2]
                    r=G[b_];u=uni(q[0],r[0],P);h=med(u) if not tn else None;G[b_]=[u,h[0] if h else r[1],[],0];G.pop(a_);ch=True;break
        for q in G:
            if q[1] is None:q[1]=float(np.median(V))
            if q[0].area>16 and not q[0].interiors:
                f=fit2(q[0])
                if f and min(k_[6] for k_ in f[5])-gm>1.6:q[2]=f[5];q[3]=f[4];q[1]=min(k_[6] for k_ in f[5])
        for q in G:q.append(0)
        for q in G:
            if not q[2] and q[0].area>12:
                m=med(q[0]);q[4]=max(m[1],.43 if len(a)>3 and a[3] in(2,3,4,5,6) and P.area<500 and rozp(q[0])>1.2 else 0) if m else 0
        y=vysky(G,Xc[k],Zc[k]);d=y-v[k];d=d[np.isfinite(d)];c=cena(d)*(1+.015*len(G))
        if len(d)>5 and (B is None or c<B[0]):B=(c,float((abs(d)>1).mean()),G)
    md_=med(P);info=[round(c0,2),round(w0,2),round(s,2),round(c1,2),round(w1,2),round(B[0],2),round(B[1],2),len(B[2]),round(P.area),round(zast),round(md_[0],2) if md_ else None]
    if min(q[1] for q in B[2])-g<1.3:return i,'díl u země',info
    if abs(s)>.45 and c1<.5 and w1<.12 and c1<.62*c0 and c1<B[0]*1.25 and not F:return i,'posun',info
    kriv=sum(q[0].area for q in B[2] if q[4]>.42)/P.area   # podíl ploch, které ve skutečnosti rovné nejsou
    velka=P.area>100 and c0-B[0]>.6 and B[0]<.66*c0 and len(B[2])<=14   # jedna výška je tu jistě horší
    if not velka and kriv>.3 and (len(a)>3 and a[3] in(2,3,4,5,6) or kriv>.7):
        if c1<.72*c0 and w1<.2 and abs(s)>.45 and not F:return i,'posun',info
        return i,'šikmá, nejisté',info
    if velka or B[0]<.62*c0 and (B[1]<.6*w0 or B[1]<.1) and B[0]<(.9 if P.area>400 else .7) and c0-B[0]>.22 and len(B[2])<=12:
        L=[]
        for q,y,K,th,_ in sorted(B[2],key=lambda q:-q[0].area):
            rg=[np.array(Polygon(r).simplify(.06).exterior.coords)[:-1] for r in [q.exterior,*q.interiors]];L.append([[[round(t*10) for t in r.ravel()] for r in rg],round(y*10),[round(th,5)]+[[round(t*100) for t in k_[:4]]+[k_[4],k_[5],round(k_[6]*100),round(k_[7]*1000)] for k_ in K] if K else 0])
        return i,'díly',info+[L]
    return i,'nejisté',info
if __name__=='__main__':
    M=pickle.load(open(S+sys.argv[1],'rb'));Dm={q[0]:q for q in json.loads(json.loads(open(S+sys.argv[2]).read()[5:]))};A={o[0]:o for o in json.load(open(S+'vys55.json'))}
    T=[(i,Dm[i][1],M[i][1],Dm[i][4]['t'] if Dm[i][4] else 0) for i,o in A.items() if i in Dm and o[2]>=18 and (o[5]>.2 or abs(o[3])>.6)]
    print('zkoumaných',len(T),flush=True)
    with Pool(4) as pl:R=list(pl.imap_unordered(dum,T,chunksize=6))
    json.dump(R,open(S+'cleny.json','w'));print(collections.Counter(r[1] for r in R));print(collections.Counter((Dm[r[0]][2],r[1]) for r in R if r[1] in('díly','posun')).most_common(50))
    V='\n'.join(l for l in open(S+'r55.html').read().split('\n') if len(l)<20000);_r=set();[_r.update(int(x) for x in g if x) for g in re.findall(r"i===(\d+)\b|\[(\d+),(?=['\[])|(?<![\d.])(\d+):(?= ?[\d.'\"\[{])|D\.b\[(\d+)\]|\"[a-z]\",(\d+)\]",V)]
    print('z toho s ruční úpravou',sum(r[0] in _r for r in R if r[1] in('díly','posun')))
