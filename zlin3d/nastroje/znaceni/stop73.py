"""stop73.py [zapis] – chybějící příčné čáry u přechodů a krátké čárky, které jsou ve skutečnosti šipky (ortofoto 8 bodů/m)."""
import json,sys,numpy as np,cv2,math
from car73u import smp,body   # čtení snímku (spustí i jeho výpočet bez zápisu)
F='/home/user/Claud/zlin3d/zlin_znaceni.json';N=json.load(open(F));z=np.array(N['z'],float).reshape(-1,5);R=np.array(N['r'],float).reshape(-1,5);S=.125
def pruh(cx,cz,a,u,v):c,s=math.cos(a),math.sin(a);U,V=np.meshgrid(u,v,indexing='ij');return smp(cx+c*U-s*V,cz+s*U+c*V)
def je(x,z_):   # už tam čára je
    m=np.hypot(R[:,0]/20-x,R[:,1]/20-z_)<6
    for r in R[m]:
        c,s=math.cos(r[4]/1000),math.sin(r[4]/1000);dx,dz=x-r[0]/20,z_-r[1]/20
        if abs(dx*c+dz*s)<r[2]/40+.3 and abs(-dx*s+dz*c)<r[3]/400+.4:return True
    for l in LK.get((int(x//10),int(z_//10)),[]):
        p,q=l;d=q-p;L=np.hypot(*d) or 1;w=np.array([x,z_])-p;t=np.clip(w@d/L**2,0,1)
        if np.hypot(*(w-t*d))<.5:return True
    return False
LK={}
for l in N['l']:
    b=np.array(body(l))
    for p,q in zip(b,b[1:]):
        for c in {(int(v[0]//10)+i,int(v[1]//10)+j) for v in(p,q,(p+q)/2) for i in(-1,0,1) for j in(-1,0,1)}:LK.setdefault(c,[]).append((p,q))
nal=[]
for k,(X,Z,a,E,L) in enumerate(z):
    X/=20;Z/=20;a/=1000;E/=20;L/=20;v=np.arange(-E/2-1.5,E/2+1.5,S)
    for s in(-1,1):
        u=s*np.arange(L/2+.3,L/2+9,S);bst=None
        for da in(-.1,-.05,0,.05,.1):
            I=pruh(X,Z,a+da,u,v);I=cv2.blur(I,(1,3));pas=cv2.blur(I,(1,3));n=len(u);B=np.full(I.shape,-99,'f4')
            for i in range(9,n-9):B[i]=np.minimum(I[i-1:i+2].min(0) if 0 else I[i-1:i+2].mean(0)-I[i-8:i-4].mean(0),I[i-1:i+2].mean(0)-I[i+5:i+9].mean(0))
            for i in range(9,n-9):
                g=B[i]>20;j=0
                while j<len(g):
                    if not g[j]:j+=1;continue
                    e=j;mz=0
                    while e<len(g) and mz<=2:
                        mz=0 if g[e] else mz+1;e+=1
                    e-=mz;l=(e-j)*S
                    if l>=2.3:
                        q=float(B[i,j:e].mean())*l
                        if q/l>26 and (bst is None or q>bst[0]):bst=(q,u[i],v[j],v[e-1],a+da,q/l)
                    j=e+1
        if bst:
            q,uu,v0,v1,aa,c=bst;C,Sn=math.cos(aa),math.sin(aa);f=lambda u,v:(X+C*u-Sn*v,Z+Sn*u+C*v)
            P=[f(uu,t) for t in np.arange(v0+.4,v1-.3,.8)];no=[not je(*p) for p in P]
            if np.mean(no)>.6:nal.append((k,f(uu,v0),f(uu,v1),round(c,1),v1-v0))
print('přechodů',len(z),'nových příčných čar',len(nal),'délka p50',np.median([n[4] for n in nal]).round(1))
# šipky: osamocená čárka 2,6–5,4 m, na jednom konci hrot (širší než dřík)
sip=[]
for i,l in enumerate(N['l']):
    b=np.array(body(l));
    if len(b)>3:continue
    p,q=b[0],b[-1];L=np.hypot(*(q-p))
    if not 2.4<L<5.6:continue
    d=(q-p)/L;a=math.atan2(d[1],d[0]);u=np.arange(-L/2-1.8,L/2+1.8,S);v=np.arange(-1.5,1.51,S);I=pruh(*((p+q)/2),a,u,v);c=len(v)//2;bg=np.median(I,axis=1);T=I-bg[:,None];w=(T[:,c-5:c+6]>22).sum(1)*S;m=np.abs(u)<L/2
    # hrot = nejširší místo; k jedné straně se zužuje do špičky
    ws=np.convolve(w,np.ones(3)/3,'same');j=int(ws.argmax());dr=np.median(w[m])
    if ws[j]<.52 or dr>.38 or dr<.1:continue
    side=1 if u[j]>0 else -1
    if abs(u[j])<L/2-2.0:continue
    tip=u[j]+side*1.2;za=[ws[min(max(j+side*o,0),len(ws)-1)] for o in(4,8,11)]
    if not(za[0]<=ws[j] and za[2]<.2 and ws[max(0,min(len(ws)-1,j-side*5))]<.4):continue
    ko=np.flatnonzero(w>.1);x0,x1=u[ko[0]],u[ko[-1]];sip.append((i,side,(p+q)/2,a,x0,x1,ws[j]))
print('čárek, které jsou šipky',len(sip))
if 'zapis' in sys.argv:
    for k,A,B,c,l in nal:
        q=np.round(np.array([A,B])*20).astype(int);N['l'].append([50,int(q[0,0]),int(q[0,1]),int(q[1,0]-q[0,0]),int(q[1,1]-q[0,1])])
    for i,side,C,a,x0,x1,w in sip:
        L=min(max(x1-x0,3.6),6);m=(x0+x1)/2;c,s=math.cos(a)*side,math.sin(a)*side;o=C+np.array([math.cos(a),math.sin(a)])*m;q=np.array([(-L/2,-.08),(L/2-1.5,-.08),(L/2-1.5,-.3),(L/2,0),(L/2-1.5,.3),(L/2-1.5,.08),(-L/2,.08)]);q=np.round(np.c_[o[0]+q[:,0]*c-q[:,1]*s,o[1]+q[:,0]*s+q[:,1]*c]*20).astype(int);N['p'].append([int(q[0,0]),int(q[0,1]),*np.diff(q,axis=0).ravel().tolist()])
    ven={s[0] for s in sip};N['l']=[l for i,l in enumerate(N['l']) if i not in ven];json.dump(N,open(F,'w'),separators=(',',':'));print('zapsáno',len(N['l']),len(N['p']))
json.dump([[n[1],n[2],n[3]] for n in nal]+[[list(s[2]),[s[6]],0] for s in sip],open('stop73.json','w'),default=float)
