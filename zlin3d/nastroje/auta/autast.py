"""autast.py [zapis] : z autst.npy (stíny; x,z,úhel,p,stín) doplní chybějící zaparkovaná auta do zlin_auta.json."""
import json,sys,math,numpy as np,cv2
from scipy.spatial import cKDTree as K
import arch
PTH=float(next((a[2:] for a in sys.argv if a.startswith('p=')),.45));F='/home/user/Claud/zlin3d/zlin_auta.json'
J=json.load(open('st_zakl.json'));A=np.array(J['a'],float).reshape(-1,4);R=np.load('autst.npy')[:,:4]
B=np.c_[A[:,:2]/10,A[:,2]];tA=K(B[:,:2]);R=R[np.argsort(-R[:,3])];d,j=tA.query(R[:,:2]);N=R[(d>2.1)&(R[:,3]>.24)];_z=np.load('stzam.npy');N=N[K(_z).query(N[:,:2])[0]>1.5];st={'nálezů':len(N)}
# opakovaně potvrzená stará auta
tR=K(R[:,:2]);dR,jR=tR.query(B[:,:2]);
M=np.load('dlm.npy',mmap_mode='r');I=np.load('dl4_i.npy');IX={tuple(q):k for k,q in enumerate(I.tolist())}
def tr(x,z):
    k=np.array([IX.get((int(a//250),int(b//250)),-1) for a,b in zip(x,z)]);return np.where(k>=0,M[k,(z%250).astype(int),(x%250).astype(int)],0)
def otisk(q,Lp=1.7,W=.7):
    c,s=np.cos(np.radians(q[:,2])),np.sin(np.radians(q[:,2]));return np.stack([tr(q[:,0]+c*u-s*v,q[:,1]+s*u+c*v) for u in(-Lp,0,Lp) for v in(-W,W)],1)
o=otisk(N);bud=(o==6).mean(1);N=N[bud<=.34];o=o[bud<=.34];st['na střeše']=st['nálezů']-len(N)
# prahy podle místa: v řadě aut stačí nižší jistota, na zeleni a na dvorcích musí být vyšší
zel=(o==5).mean(1)>.5;_v=np.vstack([B[:,:3],R[R[:,3]>.33][:,:3]]);_t=K(_v[:,:2]);rad_=np.array([sum(1 for i in _t.query_ball_point(q[:2],4.6) if math.hypot(_v[i,0]-q[0],_v[i,1]-q[1])>1.7 and abs((_v[i,2]-q[2]+90)%180-90)<20) for q in N])
pr=np.where(rad_>=2,.27,np.where(rad_==1,.38,.52))+np.where(zel,.06,0);m=N[:,3]>pr;st['pod prahem']=int((~m).sum());N=N[m];o=o[m];zel=zel[m]
# jedoucí auta: v jízdním pruhu ulice
S=[]
for p in json.loads(json.loads(open('cst.txt').read()[5:])):
    if p[1] not in('primary','secondary','tertiary','residential','unclassified','living_street','trunk','motorway','primary_link','trunk_link'):continue
    l=np.array(p[4],float).reshape(-1,2)
    for a,b in zip(l,l[1:]):
        L=np.hypot(*(b-a))
        for t in np.arange(0,L,2.):S.append((*(a+(b-a)*t/max(L,.1)),*(a),*(b),(p[2] or 6)/2,{'p':2,'s':2,'t':1,'m':2}.get(p[1][0],0)))
S=np.array(S);tS=K(S[:,:2]);
def jede(q):
    r=np.zeros(len(q),bool)
    for k,(x,z,a,_) in enumerate(q):
        for i in tS.query_ball_point((x,z),7):
            _,_,ax,az,bx,bz,hw,cl=S[i];ux,uz=bx-ax,bz-az;L=math.hypot(ux,uz)
            if L<.5:continue
            ux/=L;uz/=L;t=(x-ax)*ux+(z-az)*uz
            if t<-1 or t>L+1:continue
            e=abs((x-ax)*uz-(z-az)*ux);da=abs((a-math.degrees(math.atan2(uz,ux))+90)%180-90)
            half=.95 if da<30 else 2.2
            # zaparkované: vnější bok nejvýš .55 m od okraje vozovky (hlavní ulice .2 m) a rovnoběžně; jinak jede
            if e<hw+(.3 if da<30 else 0) and e+half<hw-(.2 if cl else .55):r[k]=True;break
            if da>=30 and e<hw-.6 and e+half<hw+1.:r[k]=True;break
    return r
def vpruhu(q):   # rozšířená vozovka (odbočovací pruhy): rovnoběžně s hlavní ulicí a asfalt ulice na obou bocích
    c,s=np.cos(np.radians(q[:,2])),np.sin(np.radians(q[:,2]));bok=np.stack([tr(q[:,0]+c*u-s*v,q[:,1]+s*u+c*v)==1 for u in(-1.5,1.5) for v in(-1.6,1.6)],1).all(1);r=np.zeros(len(q),bool)
    for k in np.flatnonzero(bok):
        for i in tS.query_ball_point(q[k,:2],13):
            _,_,ax,az,bx,bz,hw,cl=S[i];da=abs((q[k,2]-math.degrees(math.atan2(bz-az,bx-ax))+90)%180-90)
            if cl>=1 and da<22:r[k]=True;break
    return r
# úhel podle řady: medián sousedů do 7 m s podobným natočením
_al=np.vstack([B[:,:3],N[:,:3]]);_t=K(_al[:,:2])
for k in range(len(N)):
    v=[((_al[i,2]-N[k,2]+90)%180-90) for i in _t.query_ball_point(N[k,:2],7)];v=[w for w in v if abs(w)<18]
    if len(v)>=3:N[k,2]=(N[k,2]+np.median(v))%180
m=jede(N)|vpruhu(N);N=N[~m];st['jede']=int(m.sum())
# překryv s jiným autem: obdélníky 4,3 × 1,75 m
def ob(q,L=2.15,W=.88):
    c,s=math.cos(math.radians(q[2])),math.sin(math.radians(q[2]));return np.array([(q[0]+c*u-s*v,q[1]+s*u+c*v) for u,v in((L,W),(L,-W),(-L,-W),(-L,W))],'f4')
G={};put=lambda q:G.setdefault((int(q[0]//6),int(q[1]//6)),[]).append(q)
for q in B:put(q)
ok=[];mv=0
def kol(q):
    g=[r for a in(-1,0,1) for b in(-1,0,1) for r in G.get((int(q[0]//6)+a,int(q[1]//6)+b),()) if math.hypot(r[0]-q[0],r[1]-q[1])<5];r_=0.;P=ob(q)
    for r in g:r_=max(r_,cv2.intersectConvexConvex(P,ob(r))[0]/7.6)
    return r_
for q in N:
    best=kol(q)
    if best>.10:   # srovnat úhel se sousedy, zkusit malý posun
        g=[r for a in(-1,0,1) for b in(-1,0,1) for r in G.get((int(q[0]//6)+a,int(q[1]//6)+b),()) if math.hypot(r[0]-q[0],r[1]-q[1])<6]
        for r in sorted(g,key=lambda r:math.hypot(r[0]-q[0],r[1]-q[1]))[:2]:
            if abs((r[2]-q[2]+90)%180-90)<25:
                w=q.copy();w[2]=r[2];v=kol(w)
                if v<best:best=v;q=w
    if best<=.14:put(q);ok.append(q);mv+=1
st['překryv']=len(N)-len(ok);N=np.array(ok);st['přidáno']=len(N)
# barva z ortofota: jas a odstín střechy/kapoty proti okolnímu asfaltu
T=arch.T
def pix(x,z):
    k=np.array([arch.IX.get((int(a//250),int(b//250)),0) for a,b in zip(x,z)]);return T[k,((z%250)*4).astype(int).clip(0,999),((x%250)*4).astype(int).clip(0,999)].astype('f4')
U=np.array([(u,v) for u in(-1.5,-1,-.5,0,.5,1,1.5) for v in(-.5,0,.5)]);O=np.array([(u,v) for u in(-3.2,-2.7,2.7,3.2) for v in(-.8,0,.8)]+[(u,v) for u in(-1.5,0,1.5) for v in(-1.6,1.6)])
def odst(q):
    c,s=np.cos(np.radians(q[:,2])),np.sin(np.radians(q[:,2]));g=lambda W:np.stack([pix(q[:,0]+c*u-s*v,q[:,1]+s*u+c*v) for u,v in W],1)
    a=g(U);l=a.mean(2);h=np.argsort(l,1);car=np.take_along_axis(a,h[:,8:18,None],1).mean(1);b=np.median(g(O),1);return car,b,np.percentile(l,85,1)
X=np.vstack([B,N[:,:3]]);car,ok_,hi=odst(X);_g=108/np.maximum(ok_,[3,8,14]);_n=np.arange(len(X))>=len(B);car=np.where(_n[:,None],car*_g,car);hi=np.where(_n,hi*_g.mean(1),hi);ok_=np.where(_n[:,None],108.,ok_);f=np.c_[np.log(car+8),np.log(ok_+8),np.log(hi+8)]
t=A[:,3].astype(int);from numpy.linalg import norm
# k nejbližších v prostoru barev podle dřív určených aut
def rys(car,b,hi):
    m=car.mean(1);r=(car-m[:,None])/(m[:,None]+10);rb=(b-b.mean(1)[:,None])/(b.mean(1)[:,None]+10);return np.c_[np.log((m+8)/(b.mean(1)+8)),np.log(m+8)*.6,(r-rb)*5,np.log((hi+8)/(b.mean(1)+8))*.5]
Y=rys(car,ok_,hi);n=len(B);tY=K(Y[:n]);dd,ii=tY.query(Y,k=16);H=np.zeros((len(Y),8))
for k in range(1,16):np.add.at(H,(np.arange(len(Y)),t[ii[:,k]]),1/(dd[:,k]+.1))
w=np.bincount(t,minlength=8)**.35;ty=(H/np.maximum(w,1)).argmax(1);print('shoda barvy se starými',(ty[:n]==t).mean().round(3));tn=ty[n:]
print(st,'barvy',np.bincount(tn,minlength=8));o=otisk(N);print('povrch pod novými',np.bincount(np.median(o,1).astype(int),minlength=7))
np.save('astn.npy',np.c_[N,tn])
if 'zapis' in sys.argv:
    J['a']=J['a']+np.c_[np.round(N[:,:2]*10),np.round(N[:,2]%180),tn].astype(int).ravel().tolist();json.dump(J,open(F,'w'),separators=(',',':'));print('zapsáno',len(J['a'])//4)
