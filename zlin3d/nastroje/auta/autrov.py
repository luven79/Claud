# úhly podle ulice/sousedů, malé přesahy přes obrubník přisunout na nejbližší volnou vozovku
import json,sys,math,numpy as np
from scipy.spatial import cKDTree
from svrl import *
M=Mapa('sv/m');P='/home/user/Claud/zlin3d/zlin_auta.json';D=json.load(open('zaloha67/auta_9895.json'));A=np.array(D['a'],float).reshape(-1,4);n=len(A)
x,z=A[:,0]/10,A[:,1]/10;an=A[:,2]%180
RD=json.loads(json.loads(open('cst.txt').read()[5:]));mp=[];ma=[]
for r in RD:
    if r[1] in('footway','path','steps','cycleway') :continue
    l=np.array(r[4],float).reshape(-1,2)
    for a,b in zip(l,l[1:]):
        L=np.hypot(*(b-a))
        if L<.3:continue
        for t in np.arange(0,L+1,2):mp.append(a+(b-a)*min(t/L,1));ma.append(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%180)
T=cKDTree(mp);ma=np.array(ma);C=cKDTree(np.c_[x,z]);df=lambda a,b:(a-b+90)%180-90
nw=an.copy();zm=0
for i in range(n):
    q=[j for j in C.query_ball_point((x[i],z[i]),9) if abs(df(an[j],an[i]))<20]
    s=[df(an[j],an[i]) for j in q];d,j=T.query((x[i],z[i]));v=None
    if len(q)>=3:v=np.median(s)
    if d<9:
        for o in(0,90):
            e=df(ma[j]+o,an[i]+(v or 0))
            if abs(e)<(17 if o==0 else 7) and (v is None or abs(e)<9):v=(v or 0)+e;break
    if v is not None and abs(v)>1:nw[i]=(an[i]+v)%180;zm+=1
an=nw;print('srovnáno úhlů',zm)
def mat(col,po):return [k+1 for k,l in enumerate(M.L) if l[3]==po and l[6] and l[6][2] and all(abs(a-b)<400 for a,b in zip(l[6][2],col))]
SW=mat([41310,39780,37230],-4)+mat([162,156,146],-2)+mat([48195,46410,43350],-4);CU=mat([179,176,168],0);TE=[k+1 for k,l in enumerate(M.L) if l[4]=='TERÉN'];BAD=np.array(SW+CU+TE)
G=[(u,v) for u in(-2.1,-1,0,1,2.1) for v in(-.85,-.4,0,.4,.85)]
def cov(I,X,Q):
    t=np.radians(an[I]);c,s=np.cos(t),np.sin(t);x_=np.concatenate([X+c*u-s*v for u,v in G]);z_=np.concatenate([Q+s*u+c*v for u,v in G]);o=np.lexsort(((x_+7260)//400,(z_+6800)//400));r=np.zeros(len(o),bool)
    for k in range(0,len(o),4000):r[o[k:k+4000]]=np.isin(M.body(x_[o[k:k+4000]],z_[o[k:k+4000]]),BAD)
    return r.reshape(len(G),-1).mean(0)
K=np.flatnonzero((x>-7230)&(x<3980)&(z>-6780)&(z<3180));c0=np.zeros(n);c0[K]=cov(K,x[K],z[K]);H=np.flatnonzero((c0>.03)&(c0<.75));print('přesah',len(H),(c0>.2).sum())
S=[(0,0)]+[(u,v) for r in(.2,.4,.6,.8,1.0,1.2) for u,v in((0,r),(0,-r),(r,0),(-r,0))]
best=np.zeros((len(H),2));bc=c0[H].copy();done=bc<.03
t=np.radians(an[H]);c,s=np.cos(t),np.sin(t)
II=np.concatenate([H]*len(S));XX=np.concatenate([x[H]+c*u-s*v for u,v in S]);ZZ=np.concatenate([z[H]+s*u+c*v for u,v in S]);W=cov(II,XX,ZZ).reshape(len(S),-1)
for q,(u,v) in enumerate(S):
    r=math.hypot(u,v);g=~done&(W[q]<.035);best[g]=(u,v);done|=g
    
mv=0
for h,i in enumerate(H):
    if not done[h]:
        # aspoň výrazné zlepšení do 0,6 m
        q=min(range(17),key=lambda q:W[q,h]+.05*math.hypot(*S[q]))
        if W[q,h]<c0[i]-.12:best[h]=S[q]
    u,v=best[h]
    if u==v==0:continue
    X=x[i]+c[h]*u-s[h]*v;Z=z[i]+s[h]*u+c[h]*v;ok=True
    for j in C.query_ball_point((X,Z),6):
        if j==i:continue
        dx,dz=x[j]-X,z[j]-Z;pa=abs(df(an[j],an[i]))<30
        if (abs(dx*c[h]+dz*s[h])<4.3 and abs(-dx*s[h]+dz*c[h])<1.75) if pa else math.hypot(dx,dz)<2.7:ok=False
    if ok:x[i],z[i]=X,Z;mv+=1
c1=np.zeros(n);c1[K]=cov(K,x[K],z[K]);print('přisunuto',mv,'zbývá >.03/.2/.5:',(c1>.03).sum(),(c1>.2).sum(),(c1>.5).sum())
A[:,0]=np.round(x*10);A[:,1]=np.round(z*10);f=abs(df(an,A[:,2]))>1;A[f,2]=np.round(an[f])
D['a']=[int(v) for v in A.ravel()];json.dump(D,open(P,'w'),separators=(',',':'))
