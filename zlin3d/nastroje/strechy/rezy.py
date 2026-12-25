"""rezy.py: budova s různě vysokými částmi → řezy rovnoběžné s jejími osami (strom; až tři směry podle stěn), každý díl plochý / sedlový / pultový podle laseru → rezy.json"""
import json,pickle,sys,math,numpy as np,warnings
from multiprocessing import Pool
from shapely.geometry import Polygon,box
from shapely import contains_xy
from shapely.affinity import affine_transform
from nost import mrect
warnings.filterwarnings('ignore')
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];gr=None
D={q[0]:q for q in json.loads(json.loads(open(S+'dum59.txt').read()[5:]))};MO=pickle.load(open(S+'strv4_60.pkl','rb'))
DK={q[0]:q[1] for q in json.loads(json.loads(open(S+'dumk.txt').read()[5:])) if q}
for i,d in D.items():   # půdorys před srovnáním cihlových domků na obdélník
    if i in DK and d[2]=='brick':d[1]=DK[i]
CL=2.5;JENF=False   # JENF: baťovské domky mají jen ploché části
def fit(F,v):
    """F=[(p,q) v každém směru]; nejlepší povrch: cena a popis ('f',výška) / ('s'|'p',směr,osa,od,do,výška,sklon)"""
    m=float(np.median(v));b=(float(np.minimum(abs(v-m),CL).sum()),('f',m))
    if len(v)<40 or JENF:return b
    for f,pq in enumerate(F):
        for ax,t in enumerate(pq):
            a0,a1=t.min()-.25,t.max()+.25;w=a1-a0
            if w<3 or w>40:continue
            d=np.minimum(t-a0,a1-t)
            for nm,x in(('s',d),('p',t-a0)):
                if nm=='p' and w<4:continue
                k=np.ones(len(v),bool)
                for _ in range(3):
                    X=x[k];Y=v[k];s=((X-X.mean())*(Y-Y.mean())).mean()/max(X.var(),1e-6);e=Y.mean()-s*X.mean();r=abs(v-e-s*x);k=r<=max(.4,np.quantile(r,.9))
                if nm=='s' and not .12<s<1.4 or nm=='p' and not .05<abs(s)<.6:continue
                c=float(np.minimum(r,CL).sum())+3
                if c<b[0]*(.8 if b[1][0]=='f' else .97):b=(c,(nm,f,ax,float(a0),float(a1),float(e),float(s)))
    return b
def strom(F,v,R,lam,hl=0):
    """R = seznam řezů [(směr,osa,strana,poloha)]"""
    c0,m=fit(F,v)
    if hl>7 or len(v)<60 or c0<lam*4:return c0+lam,[(R,m,c0,len(v))]
    best=[]
    for f,pq in enumerate(F):
        for ax,t in enumerate(pq):
            o=np.argsort(t);T=t[o];V=v[o];g=np.arange(math.ceil((T[0]+1.4)*2)/2,T[-1]-1.4,max(.5,(T[-1]-T[0])/60))
            for c in g:
                k=np.searchsorted(T,c)
                if min(k,len(T)-k)<14:continue
                a,b=V[:k],V[k:];ca=np.minimum(abs(a-np.median(a)),CL).sum()+np.minimum(abs(b-np.median(b)),CL).sum();best.append((ca,f,ax,float(c)))
    best.sort();O=None;seen=[]
    # u sedlových křídel konstanta řez nenajde – přidat i pravidelné kandidáty
    if len(F)>1 and hl<4:
        for f,pq in enumerate(F):
            for ax,t in enumerate(pq):
                a,b=t.min(),t.max();best[len(best):]=[(1e18,f,ax,float(c)) for c in np.arange(a+4,b-3.9,max(2,(b-a)/14))]
    n0=0
    for ca,f,ax,c in best:
        if any(a==(f,ax) and abs(c-d)<1.6 for a,d in seen):continue
        if ca<1e17:
            n0+=1
            if n0>(6 if hl<2 else 3):continue
        seen.append(((f,ax),c));k=F[f][ax]<c
        if min(k.sum(),(~k).sum())<14:continue
        s=fit([(p[k],q[k]) for p,q in F],v[k])[0]+fit([(p[~k],q[~k]) for p,q in F],v[~k])[0]
        if O is None or s<O[0]:O=(s,f,ax,c)
    if O is None:return c0+lam,[(R,m,c0,len(v))]
    _,f,ax,c=O;k=F[f][ax]<c
    A=strom([(p[k],q[k]) for p,q in F],v[k],R+[(f,ax,0,c)],lam,hl+1);B=strom([(p[~k],q[~k]) for p,q in F],v[~k],R+[(f,ax,1,c)],lam,hl+1)
    if A[0]+B[0]<c0+lam:return A[0]+B[0],A[1]+B[1]
    return c0+lam,[(R,m,c0,len(v))]
SK={i for i,d in D.items() if d[2]=='brick' and d[4] and d[4]['t']!=1}   # cihlové domky, které mají podle laseru sklon
def smery(P,u):
    """směry stěn (mod 90°), nejdelší první; hlavní osa vždy"""
    o=np.array(P.exterior.coords);e=np.diff(o,axis=0);L=np.hypot(*e.T);a=np.degrees(np.arctan2(e[:,1],e[:,0]))%90;U=[math.degrees(math.atan2(u[1],u[0]))%90];df=lambda x,y:abs((x-y+45)%90-45)
    for _ in range(2):
        k=np.array([L[i]>4 and all(df(a[i],b)>9 for b in U) for i in range(len(a))])
        if not k.any():break
        W=[sum(L[j] for j in range(len(a)) if k[j] and df(a[j],a[i])<5) if k[i] else 0 for i in range(len(a))];i=int(np.argmax(W))
        if W[i]<.16*L.sum():break
        U.append(float(a[i]))
    return [np.array([math.cos(math.radians(b)),math.sin(math.radians(b))]) for b in U]
def one(i):
    d=D[i];P=Polygon(np.array(d[1][0]).reshape(-1,2),[np.array(h).reshape(-1,2) for h in d[1][1:]]).buffer(0)
    if P.geom_type!='Polygon':P=max(P.geoms,key=lambda g:g.area)
    U=smery(P,mrect(d[1][0])[1]);x0,z0,x1,z1=P.bounds;st=.5 if P.area<6000 else 1.
    u=U[0];w=np.array([-u[1],u[0]]);r=np.array(P.exterior.coords);a,b=r@u,r@w
    p,q=np.meshgrid(np.arange(a.min()+st/2,a.max(),st),np.arange(b.min()+st/2,b.max(),st));p,q=p.ravel(),q.ravel();x=p*u[0]+q*w[0];z=p*u[1]+q*w[1];k=contains_xy(P.buffer(-.7),x,z);x,z=x[k],z[k]
    v=np.asarray(dsm(x,z),float);k=np.isfinite(v);x,z,v=x[k],z[k],v[k]
    if len(v)<60:return None
    a=np.array(MO[i][1],float).reshape(-1,3) if i in MO else None;e0=None
    if a is not None:h=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);n=np.isfinite(h);e0=float(np.minimum(abs(a[n,2]/10-h[n]),CL).mean());dv=float(np.median(a[n,2]/10-h[n]))
    if e0 is not None and e0<.5:return None
    global JENF;JENF=d[2]=='brick' and i not in SK;lam=max(14 if d[2]=='brick' else 20,P.area*.012)/st**2*.6;F=[(x*u[0]+z*u[1],-x*u[1]+z*u[0]) for u in U];c,L=strom(F,v,[],lam);e1=sum(l[2] for l in L)/len(v)
    return [i,e0,e1,len(L),P.area,[[float(u[0]),float(u[1])] for u in U],[[l[0],list(l[1]),l[3]] for l in L],dv]
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]]
    with Pool(4) as pool:R=pool.map(one,ids,1)
    for r in R:
        if r:print(r[0],D[r[0]][2],round(r[4]),'chyba',r[1] and round(r[1],2),'→',round(r[2],2),'dílů',r[3],'směrů',len(r[5]),''.join(l[1][0] for l in r[6]))
