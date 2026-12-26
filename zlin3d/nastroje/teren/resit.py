"""Uzly terénu pro celé město najednou (nejmenší čtverce): cesty podle hladkých profilů (pas.npz), jinde laser DMR 5G. Zapíše výškové PNG."""
import json,numpy as np,scipy.sparse as sp,time
from scipy import ndimage as nd
from scipy.sparse.linalg import cg
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';W0=-7250;exec(open(S+'teren5z.py').read());t0=time.time()
q=np.load(S+'t5/stav.npz');H,C,ce,ri,bo=[q[k].copy() for k in('H1','C','ce','ri','bo')];GM,GN=H.shape
_,ZB,PP=json.loads(json.loads(open(S+'rds2.txt').read()[5:]));D=json.load(open(S+'t5/zdi0.json'));ZC=GN-751
P=np.zeros((GM,GN),'i1')   # 0 síť 10 m, 2 buňka 5 m, 5/10 jemná, 9 vlastní plocha (beze změny)
for a,b,c,d in PP:P[int((b+6800)//10):int(np.ceil((d+6800)/10)),int((a+7260)//10):int(np.ceil((c+7260)/10))]=9
soub={(D[k][2*n]+ZC,D[k][2*n+1]) for k in('c','d') for n in range(len(D[k])//2)}
MX=20000;key=lambda x,z:np.int64(z)*MX+np.int64(x)
fk,fv,fz=[],[],[]
for e in ZB:
    j,i=divmod(e[0],GN);m=e[1];P[j,i]=m;s=10//m;v=np.array(e[2:])/100.;g=np.arange((m+1)**2);fk.append(key(i*10+g%(m+1)*s,j*10+g//(m+1)*s));fv.append(v);fz.append(np.ones(len(g),bool))
# jemné buňky: původní hodnoty z PNG (v modelu jsou jejich okraje srovnané na hrubší sousedy)
_Pz=np.array(Image.open(S+'t5/zdi0.png').convert('RGB')).astype(int);_V1=-(-len(D['c'])//128)*11;_ix={(e[0]%GN-ZC,e[0]//GN):n for n,e in enumerate(ZB)}
for cl,nn,per,y0 in((D['c'],11,64,0),(D['d'],6,117,_V1)):
    for k in range(len(cl)//2):
        n=_ix.get((cl[2*k],cl[2*k+1]))
        if n is None or ZB[n][1]!=nn-1:continue
        ox=k%per*nn;oy=y0+k//per*nn;b=_Pz[oy:oy+nn,ox:ox+nn];fv[n]=((b[...,0]*256+b[...,1]-32768)/100.).ravel()
# plošina se zdí, kterou ZABAGED nemá (červené hřiště nad oválem na Jižních Svazích): nahoře rovina 48,9 m, pod zdí výška z laseru 3 m od líce
VOL=(-(-len(D['c'])//128)+2)*64
def vr(r,x,z):
    r=np.array(r,float).reshape(-1,2);c=np.zeros(np.shape(x),bool)
    for (a,b),(d,e) in zip(r,np.roll(r,-1,0)):
        if b!=e:c^=((b>z)!=(e>z))&(x<(d-a)*(z-b)/(e-b)+a)
    return c
def plosina(ro,f,yh,otevr,od,ring=None):
    # ro = rohy líce zdi (nahoře je kladná strana -dz,dx), otevr = o kolik se na koncích pokračuje dovnitř
    ro=np.array(ro,float);Gg=np.load(S+'t5/G0.npy');sm_=lambda x,z:nd.map_coordinates(Gg,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
    se=list(zip(ro[:-1],ro[1:]));bu=set()
    for a,b in se:
        L=np.hypot(*(b-a))
        for t in np.arange(0,L+.5,.5):
            p=a+(b-a)*min(t/L,1)
            for ex in(-3.2,0,3.2):
                for ez in(-3.2,0,3.2):bu.add((int((p[0]+ex+7260)//10),int((p[1]+ez+6800)//10)))
    # i vnitřek plošiny
    for e in ZB:
        j,i=divmod(e[0],GN);gx,gz=np.meshgrid(np.arange(i*10-7260,i*10-7249.),np.arange(j*10-6800,j*10-6789.));m_=np.ones(gx.shape,bool)
        for p,q in se+[(ro[-1],ro[0])]:
            u=(q-p)/np.hypot(*(q-p));m_&=(gx-p[0])*-u[1]+(gz-p[1])*u[0]>0
        if ring is not None:m_=vr(ring,gx,gz)
        if e[1]==10 and m_.any():bu.add((i,j))
    LO=[]   # výška pod zdí podél každého úseku, vyhlazená
    for (p,q),o_ in zip(se,od):
        L=np.hypot(*(q-p));u=(q-p)/L;t=np.arange(0,L+.5,.5);LO.append(nd.gaussian_filter1d(sm_(p[0]+u[0]*t+u[1]*o_,p[1]+u[1]*t-u[0]*o_),5,mode='nearest'))
    vol=VOL-len(D['c'])//2;nc=0
    for i,j in sorted(bu):
        a_=j*GN+i;n=next((n for n,e in enumerate(ZB) if e[0]==a_),None);k=np.arange(121);x=i*10+k%11-7260.;z=j*10+k//11-6800.
        if n is not None and ZB[n][1]==10:v=fv[n].copy()
        else:v=sm_(x,z)
        # znaménková vzdálenost od líce (uvnitř kladná)
        dn=np.full(121,9e9);pr=np.zeros(121);vn=np.ones(121,bool)
        for (p,q),lo_ in zip(se,LO):
            L=np.hypot(*(q-p));u=(q-p)/L;no=np.array([-u[1],u[0]]);t=np.clip((x-p[0])*u[0]+(z-p[1])*u[1],0,L);cx,cz=p[0]+u[0]*t,p[1]+u[1]*t;d=np.hypot(x-cx,z-cz);l=d<dn;dn[l]=d[l];pr[l]=np.interp(t[l]*2,np.arange(len(lo_)),lo_);vn&=(x-p[0])*no[0]+(z-p[1])*no[1]>0
        sd=np.where(vn,dn,-dn);u0=(ro[1]-ro[0]);u0/=np.hypot(*u0);hl=(x-ro[0,0])*u0[0]+(z-ro[0,1])*u0[1]   # hloubka od otevřené strany
        ins=(sd>=f)&(hl>=-1);out=(sd<f)&(sd>-3.2)&(hl>=0)
        lo=pr;ins=vn&(sd>=f)&(hl>=-otevr);out=(sd<f)&(sd>-2.15)&(hl>=0)&(v>lo-1)|(~vn&(dn>2.1)&(dn<4.2)&(hl>=0)&(v>lo+.08))
        if ring is not None:
            hl2=(x-ro[-1,0])*(ro[-2]-ro[-1])[0]+(z-ro[-1,1])*(ro[-2]-ro[-1])[1];nad=vr(ring,x,z);ins=nad&(sd>=f)|nad&(dn>9e8);out=~vn&(dn<4)&(hl>=0)&(hl2>=-1)&(v>lo+.08)|vn&(sd<f)&nad;hl=np.full(121,9.)
        t=np.clip(hl/3,0,1);v=np.where(ins,yh,np.where(out,lo*t+np.minimum(v,lo)*(1-t),v))
        if n is not None and ZB[n][1]==10 and (i,j) in soub:fv[n]=v;continue
        if nc>=vol:print('plošina: není místo',i,j);continue
        nc+=1
        if n is not None:fk[n]=key(i*10+k%11,j*10+k//11);fv[n]=v;fz[n]=np.ones(121,bool);ZB[n]=[a_,10]
        else:ZB.append([a_,10]);fk.append(key(i*10+k%11,j*10+k//11));fv.append(v);fz.append(np.ones(121,bool))
        P[j,i]=10;C[j,i]=0;D['c']+=[i-ZC,j]
    D['w'].append([[round(float(q),1) for p in ro for q in p],f,1,0]);print('plošina: buněk',len(bu),'nových',nc)
_a=np.array([-393.8,-955.]);_v=np.array([.41380,-.91037]);_u=np.array([-.91037,-.41380]);_q=lambda s_,t_:_a+_u*s_+_v*t_
PLOS=[([_q(1,-7.5),_q(16.7,-7.5),_q(16.7,32.8),_q(1,32.8)],1.4,48.9,2.2,(3.4,1.6,3.4)),
 ([(383,-1232.7),(352,-1232.7)],1.4,87.42,2.2,(3,),[351.6,-1246.9,383.2,-1246.9,383.2,-1230,351.6,-1230])]
for q_ in PLOS:plosina(*q_)
# opěrné zdi navíc (zemni.py): líc zdi p (nahoře kladná strana), skok terénu o f dál; na každé straně výška 3 m od skoku
def zed(p,f,HI=None,LO=None,nova=True):
    Gg=np.load(S+'t5/G.npy');sm_=lambda x,z:nd.map_coordinates(Gg,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
    p=np.array(p,float).reshape(-1,2);t=np.diff(p,axis=0);t/=np.hypot(*t.T)[:,None];n=np.r_[t[:1],t[:-1]+t[1:],t[-1:]];n/=np.hypot(*n.T)[:,None]+1e-9;J=p+np.c_[-n[:,1],n[:,0]]*f;bu=set();se=list(zip(J[:-1],J[1:]));LL=[np.hypot(*(b-a)) for a,b in se]
    for (a,b),L in zip(se,LL):
        for s in np.arange(0,L+.5,.5):
            q=a+(b-a)*min(s/L,1)
            for ex in(-3,0,3):
                for ez in(-3,0,3):bu.add((int((q[0]+ex+7260)//10),int((q[1]+ez+6800)//10)))
    if HI=='auto':   # hladký vršek i spodek: medián a vyhlazení podél zdi
        se=[(a,b) for (a,b),L in zip(se,LL) if L>.05];LL=[L for L in LL if L>.05];q=[(a+(b-a)/L*s,(b-a)/L,s+sum(LL[:k])) for k,((a,b),L) in enumerate(zip(se,LL)) for s in np.arange(.5,L,1.)]
        if len(q)<5:return 0
        Q=np.array([v[0] for v in q]);U=np.array([v[1] for v in q]);PS=np.array([v[2] for v in q]);PR=[]
        for sd in(1,-1):
            v=np.median([sm_(Q[:,0]-U[:,1]*o*sd,Q[:,1]+U[:,0]*o*sd) for o in(2.4,3.,3.6)],0);n_=min(11,len(v)//2*2-1);v=nd.median_filter(v,n_,mode='nearest');PR.append(nd.gaussian_filter1d(v,4.,mode='nearest'))
        PA,PB=PR
        if np.median(abs(PA-PB))<.4:return 0
    nc=0
    for i,j in sorted(bu):
        a_=j*GN+i;n=next((n for n,e in enumerate(ZB) if e[0]==a_),None);k=np.arange(121);x=i*10+k%11-7260.;z=j*10+k//11-6800.
        if P[j,i]==9:continue
        v=fv[n].copy() if n is not None and ZB[n][1]==10 else sm_(x,z)
        dn=np.full(121,9e9);cx=np.zeros(121);cz=np.zeros(121);nx=np.zeros(121);nz=np.zeros(121);en_=np.zeros(121)
        for q_,((a,b),L) in enumerate(zip(se,LL)):
            u=(b-a)/L;h_=(x-a[0])*u[0]+(z-a[1])*u[1];t_=np.clip(h_,0,L);X_=a[0]+u[0]*t_;Z_=a[1]+u[1]*t_;d=np.hypot(x-X_,z-Z_);l=d<dn-1e-6;sd=np.where((x-a[0])*-u[1]+(z-a[1])*u[0]>=0,1,-1);dn[l]=d[l];cx[l]=X_[l];cz[l]=Z_[l];nx[l]=(-u[1]*sd)[l];nz[l]=(u[0]*sd)[l]
            en_[l]=np.where(((q_==0)&(h_<0))|((q_==len(se)-1)&(h_>L)),1,0)[l]
        tg=sm_(cx+nx*3.2,cz+nz*3.2)
        if HI=='auto':
            best=np.full(121,9e9);sg=np.zeros(121);sa=np.zeros(121);s0=0
            for (a,b),L in zip(se,LL):
                u=(b-a)/L;h_=np.clip((x-a[0])*u[0]+(z-a[1])*u[1],0,L);d=np.hypot(x-a[0]-u[0]*h_,z-a[1]-u[1]*h_);l=d<best-1e-6;best[l]=d[l];sa[l]=(s0+h_)[l];sg[l]=((x-a[0])*-u[1]+(z-a[1])*u[0])[l];s0+=L
            tg=np.where(sg>=0,np.interp(sa,PS,PA),np.interp(sa,PS,PB))
        elif HI is None:pass
        elif HI:   # výšky horní a dolní hrany zadané po vrcholech linie
            dl=[np.hypot(cx-q[0],cz-q[1]) for q in J];w_=1/np.maximum(np.array(dl),.05)**3;sv=w_/w_.sum(0);hi=np.tensordot(HI,sv,1);lo=np.tensordot(LO,sv,1);sg=np.zeros(121)
            best=np.full(121,9e9)
            for (a,b),L in zip(se,LL):
                u=(b-a)/L;h_=np.clip((x-a[0])*u[0]+(z-a[1])*u[1],0,L);d=np.hypot(x-a[0]-u[0]*h_,z-a[1]-u[1]*h_);l=d<best-1e-6;best[l]=d[l];sg[l]=((x-a[0])*-u[1]+(z-a[1])*u[0])[l]
            tg=np.where(sg>=0,hi,lo)
        w=np.where(en_>0,np.clip(1-dn/2.5,0,1),np.clip((4.2-dn)/1.2,0,1));v=v+(tg-v)*w
        if n is not None and ZB[n][1]==10:fv[n]=v;continue
        nc+=1
        if n is not None:fk[n]=key(i*10+k%11,j*10+k//11);fv[n]=v;fz[n]=np.ones(121,bool);ZB[n]=[a_,10]
        else:ZB.append([a_,10]);fk.append(key(i*10+k%11,j*10+k//11));fv.append(v);fz.append(np.ones(121,bool))
        P[j,i]=10;C[j,i]=0;D['c']+=[i-ZC,j]
    if nova:D['w'].append([[round(float(q),1) for q in p.ravel()],f,1,0])
    return nc
print('hladké vršky zdí, buněk',sum(zed(w[0],w[1],'auto',nova=False) for w in list(D['w'])))
print('nové zdi, buněk',sum(zed(w[0],.7,*(w[3:5] if len(w)>3 else ['auto'])) for w in json.load(open(S+'t5/zdiN.json'))))
# buňky po 1 m tam, kde ani 2 m nestačí (dvě cesty těsně vedle sebe v různé výšce, úzký chodník ve svahu)
import os
if os.path.exists(S+'sik10.npy'):
    _G=np.load(S+'t5/G.npy').astype('f8');_ix={e[0]:n for n,e in enumerate(ZB)};_k=np.arange(121);_n=0
    for i,j in np.load(S+'sik10.npy'):
        a_=int(j*GN+i);n=_ix.get(a_)
        if P[j,i]in(9,10) or i<2 or j<2 or i>GN-4 or j>GM-4:continue
        v=nd.map_coordinates(_G,[(j*10+_k//11)/2-.5,(i*10+_k%11-10)/2-.5],order=1,mode='nearest');q_=key(i*10+_k%11,j*10+_k//11);_n+=1
        if n is not None:fk[n]=q_;fv[n]=v;fz[n]=np.zeros(121,bool);ZB[n]=[a_,10]
        else:ZB.append([a_,10]);fk.append(q_);fv.append(v);fz.append(np.zeros(121,bool))
        P[j,i]=10;C[j,i]=0;D['c']+=[int(i-ZC),int(j)]
    print('buněk po 1 m',_n)
def pl(M,j,i):return M[np.clip(j,0,GM-1),np.clip(i,0,GN-1)]
pas=np.load(S+'pas2.npz');X,ZZ,Y,V=pas['X']+7260,pas['Z']+6800,pas['Y'],pas['V'].astype('f8')
G=np.load(S+'t5/G.npy').astype('f8');smp=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
T=np.load(S+'pasT.npy');pt=np.array(json.loads(json.loads(open(S+'ter55.txt').read()[5:]))).reshape(-1,4)[:,1:3]/10.
k=np.isnan(T[np.clip(((pt[:,1]+6800)/2).astype(int),0,4999),np.clip(((pt[:,0]-W0)/2).astype(int),0,5624)]);pt=pt[k]
X=np.r_[X,pt[:,0]+7260];ZZ=np.r_[ZZ,pt[:,1]+6800];Y=np.r_[Y,smp(pt[:,0],pt[:,1])];V=np.r_[V,np.full(len(pt),5.)];cesta=np.arange(len(X))<len(X)-len(pt)
LAM=.6;DZ=2.6;RIV=np.load(S+'t5/riv.npy')
# body dvorů a parkovišť, které se přetahují s cestou hned vedle: platí cesta
from scipy.spatial import cKDTree
ulc=np.arange(len(X))<int(pas['n0']);nac=~np.isnan(T[np.clip((ZZ/2).astype(int),0,4999),np.clip(((X-10)/2).astype(int),0,5624)]);_ka=np.r_[pas['KA'],np.full(len(X)-len(pas['KA']),9)]<=1;kul=np.r_[pas['K2'],np.zeros(len(X)-len(pas['K2']),bool)];_c=np.flatnonzero(ulc|cesta&(V>=40));_n=np.flatnonzero(cesta&~ulc&(V<40)&(V>5));_t=cKDTree(np.c_[X[_c],ZZ[_c]]);_d,_i=_t.query(np.c_[X[_n],ZZ[_n]],distance_upper_bound=1.6);_i[_i>=len(_c)]=0
_v4=(V[_c][_i]>=40)|_ka[_c][_i];_z=_n[(_d<np.where(_v4,1.1,1.6))&(abs(Y[_n]-Y[_c][_i])>.05)&(_v4|kul[_c][_i])];_m=np.ones(len(X),bool);_m[_z]=0;print('body dvora ustoupily cestě',len(_z));X,ZZ,Y,V,cesta,ulc,kul,nac=X[_m],ZZ[_m],Y[_m],V[_m],cesta[_m],ulc[_m],kul[_m],nac[_m]
# jemné buňky z dřívějška nejsou pevné: drží se jen pás u zdi
_w=[]
for _l,*_r in D['w']:
    _p=np.array(_l,float).reshape(-1,2)
    for q_,r_ in zip(_p,_p[1:]):_w.append(q_+(r_-q_)*np.linspace(0,1,max(2,int(np.hypot(*(r_-q_))/.5)+1))[:,None])
_w=cKDTree(np.vstack(_w));_u=0;PEV0=np.full((GM,GN),9.);_s10=set(map(tuple,np.load(S+'sik10.npy').tolist())) if os.path.exists(S+'sik10.npy') else set()
for n,e in enumerate(ZB):
    j,i=divmod(e[0],GN);d_=_w.query(np.c_[fk[n]%MX-7260.,fk[n]//MX-6800.])[0];PEV0[j,i]=.8 if d_.min()<3 else 9. if (i,j) in _s10 else 2.2;fz[n]=d_<DZ;_u+=(d_>=DZ).sum()
print('uvolněných uzlů',_u)
NOVE=[];RV_=np.load(S+'t5/rov.npz')['R'];NMAX=int(__import__("os").environ.get("NMAX","14000"));VYN=np.load(S+'t5/vyn.npy')
CR=1+2.5*nd.binary_dilation(np.load(S+'t5/car.npy'),iterations=1)   # buňky pod zaparkovanými auty mají přednost
for kolo in(0,1,2):
    P[(P==2)&(P!=2)]=0;P[:-1,:-1][C&(P[:-1,:-1]==0)]=2;C[:]=P[:-1,:-1]==2
    i=np.clip(X//10,0,GN-2).astype(int);j=np.clip(ZZ//10,0,GM-2).astype(int);t=P[j,i];ok=(t!=9)&(X>20)&(X<GN*10-30)&(ZZ>20)&(ZZ<GM*10-30);x,z,y,v,ii,jj,t=X[ok],ZZ[ok],Y[ok],V[ok],i[ok],j[ok],t[ok]
    s=np.choose(np.searchsorted([0,2,5,10],t),[10,5,2,1]);a=(x//s).astype(int);b=(z//s).astype(int);u=x/s-a;w=z/s-b;lo=u+w<=1;a*=s;b*=s
    K=[np.where(lo,key(a,b),key(a+s,b+s)),key(a+s,b),key(a,b+s)];WW=[np.where(lo,1-u-w,u+w-1),np.where(lo,u,1-w),np.where(lo,w,1-u)]
    # vázané uzly: hrana mezi buňkami různé jemnosti leží na úsečce hrubší buňky
    dk,d1,d2,dw=[],[],[],[]
    def vaz(k,a,b,f):
        for l,q_ in((dk,k),(d1,a),(d2,b),(dw,np.broadcast_to(f,np.shape(k)))):l.append(np.ravel(q_))
    J,I=np.nonzero(P==2)
    for dj,di,mx,mz,ax,az,bx,bz in((-1,0,5,0,0,0,10,0),(1,0,5,10,0,10,10,10),(0,-1,0,5,0,0,0,10),(0,1,10,5,10,0,10,10)):
        n=pl(P,J+dj,I+di);l=(n!=2)&(n!=10);vaz(key(I*10+mx,J*10+mz)[l],key(I*10+ax,J*10+az)[l],key(I*10+bx,J*10+bz)[l],.5)
    for m in(5,10):
        J,I=np.nonzero(P==m);st=10//m
        for dj,di,ox,oz,ux,uz in((-1,0,0,0,1,0),(1,0,0,10,1,0),(0,-1,0,0,0,1),(0,1,10,0,0,1)):
            n=pl(P,J+dj,I+di);E=lambda q,l:key((I*10+ox+ux*q)[l],(J*10+oz+uz*q)[l])
            l=(n==0)|((n==2)&(m==5))
            for q_ in range(st,10,st):vaz(E(q_,l),E(0,l),E(10,l),q_/10)
            if m==10:
                l=n==2
                for q_ in(1,2,3,4,6,7,8,9):e=0 if q_<5 else 5;vaz(E(q_,l),E(e,l),E(e+5,l),(q_-e)/5)
                l=n==5
                for q_ in range(1,10,2):vaz(E(q_,l),E(q_-1,l),E(q_+1,l),.5)
    dk,d1,d2,dw=map(np.concatenate,(dk,d1,d2,dw));dk,o=np.unique(dk,return_index=True);d1,d2,dw=d1[o],d2[o],dw[o]
    # hodnoty všech uzlů
    NJ,NI=np.mgrid[:GM,:GN];cj,ci=np.nonzero(C);hk=np.r_[tuple(fk)+(key(NI*10,NJ*10).ravel(),key(ci*10+5,cj*10+5),key(ci*10+10,cj*10+5),key(ci*10+5,cj*10+10),dk)];hv=np.r_[tuple(fv)+(H.ravel(),ce[cj,ci],ri[cj,ci],bo[cj,ci],np.zeros(len(dk)))]
    U,o=np.unique(hk,return_index=True);h0=hv[o];N=len(U);ix=lambda k:np.searchsorted(U,k);assert (U[np.clip(ix(np.r_[tuple(K)]),0,N-1)]==np.r_[tuple(K)]).all()
    pev=np.zeros(N,bool);f=np.concatenate(fz);pev[ix(np.concatenate(fk)[f])]=1
    J,I=np.nonzero(P==9)
    if len(J):
        l=np.arange(0,11);
        for q_ in l:
            for A_ in(key(I*10+q_,J*10),key(I*10+q_,J*10+10),key(I*10,J*10+q_),key(I*10+10,J*10+q_)):n=np.clip(ix(A_),0,N-1);g=U[n]==A_;pev[n[g]]=1
    ux,uz=U%MX,U//MX;pev|=(ux<=20)|(uz<=10)|(ux>=(GN-2)*10)|(uz>=(GM-2)*10)
    # uzly na hřišti a do 0,8 m za okrajem přesně v rovině
    wx,wz=ux-7260.,uz-6800.;hr=0
    for j_ in np.unique(RV_[:,0]):
        q_=RV_[RV_[:,0]==j_];r_=q_[:,1:3];l=np.flatnonzero((wx>r_[:,0].min()-1)&(wx<r_[:,0].max()+1)&(wz>r_[:,1].min()-1)&(wz<r_[:,1].max()+1))
        if not len(l):continue
        px,pz=wx[l],wz[l];c_=np.zeros(len(l),bool);dm=np.full(len(l),9e9)
        for (a_,b_),(d_,e_) in zip(r_,np.roll(r_,-1,0)):
            if b_!=e_:c_^=((b_>pz)!=(e_>pz))&(px<(d_-a_)*(pz-b_)/(e_-b_)+a_)
            L2=(d_-a_)**2+(e_-b_)**2
            if L2>0:t_=np.clip(((px-a_)*(d_-a_)+(pz-b_)*(e_-b_))/L2,0,1);dm=np.minimum(dm,np.hypot(px-a_-(d_-a_)*t_,pz-b_-(e_-b_)*t_))
        Lr=q_[0,3]+q_[0,4]*wx[l]+q_[0,5]*wz[l];l=l[(c_|(dm<.8))&(abs(h0[l]-Lr)<np.where(pev[l]&~c_,.8,2.5))];h0[l]=q_[0,3]+q_[0,4]*wx[l]+q_[0,5]*wz[l];pev[l]=1;hr+=len(l)
    print('uzlů hřišť',hr)
    vz=np.zeros(N,bool);vi=ix(dk);vz[vi]=1;free=~vz&~pev;fi=np.full(N,-1);fi[free]=np.arange(free.sum())
    # E: uzel = kombinace volných uzlů + stálá část (vazby mohou být dvoustupňové)
    B=sp.csr_matrix((np.r_[np.ones((~vz).sum()),1-dw,dw],(np.r_[np.flatnonzero(~vz),vi,vi],np.r_[np.flatnonzero(~vz),ix(d1),ix(d2)])),(N,N));B=B@B@B
    F=sp.csr_matrix((np.ones(free.sum()),(np.flatnonzero(free),np.arange(free.sum()))),(N,free.sum()));E_=B@F;h0=B@h0
    m=len(x);A=sp.csr_matrix((np.concatenate(WW),(np.tile(np.arange(m),3),ix(np.concatenate(K)))),(m,N));r0=y-A@h0;Q=A@E_
    # vyrovnání k laseru: jemné uzly slabší, uzly u řeky silnější (břehy)
    s1=np.where((ux%5==0)&(uz%5==0),.5,.1);s1[(ux%10==0)&(uz%10==0)]=1.;nf=np.isin(U,np.concatenate(fk));s1[nf&(ux%10==0)&(uz%10==0)]=.4;
    # posun uzlů se rozplývá do okolí (hrany sítě)
    ea,eb=[],[]
    for tp,st,nn_ in((0,10,2),(2,5,3),(5,2,6),(10,1,11)):
        J,I=np.nonzero(P[:-1,:-1]==tp)
        for a1 in range(nn_):
            for b1 in range(nn_-1):ea+=[key(I*10+b1*st,J*10+a1*st),key(I*10+a1*st,J*10+b1*st)];eb+=[key(I*10+(b1+1)*st,J*10+a1*st),key(I*10+a1*st,J*10+(b1+1)*st)]
    ea=np.concatenate(ea);eb=np.concatenate(eb);_,o=np.unique(ea*400000007+eb,return_index=True);ea,eb=ea[o],eb[o];gw=np.where(np.hypot(ea%MX-eb%MX,ea//MX-eb//MX)<1.5,1.8,1.);ea,eb=ix(ea),ix(eb);ng=len(ea);GR=sp.csr_matrix((np.r_[gw,-gw],(np.r_[np.arange(ng)]*1 if False else np.r_[np.arange(ng),np.arange(ng)],np.r_[ea,eb])),(ng,N))@E_;GG=(GR.T@GR)*LAM;
    ry=RIV[np.clip(uz//10,0,GM-2),np.clip(ux//10,0,GN-2)]|RIV[np.clip(uz//10-1,0,GM-2),np.clip(ux//10,0,GN-2)]|RIV[np.clip(uz//10,0,GM-2),np.clip(ux//10-1,0,GN-2)]|RIV[np.clip(uz//10-1,0,GM-2),np.clip(ux//10-1,0,GN-2)];s1[ry]=4
    c0=cesta[ok]&(v!=40);v=np.where(abs(r0)>PEV0[jj,ii],0.,v)
    for it in range(3):   # odlehlé body (zeď, most) postupně ztrácejí váhu
        if it:v2=np.where((v==40)&~c0,v,v/(1+(r/.35)**2))
        else:v2=v
        M=(Q.T@sp.diags(v2)@Q+sp.diags(s1[free])+GG).tocsr();rhs=Q.T@(v2*r0);dg=M.diagonal();d,inf=cg(M,rhs,rtol=1e-5,maxiter=500,M=sp.diags(1/dg));r=r0-Q@d;rp=r if it==0 else rp;print('   cg konec',inf,'zbytek',np.linalg.norm(rhs-M@d)/np.linalg.norm(rhs))
    if os.environ.get('LADIT') and kolo==2:np.savez(S+'lad.npz',x=x-7260,z=z-6800,y=y,v0=V[ok],v=v,v2=v2,r0=r0,rp=rp,r=r,s=s,u=ulc[ok],c=cesta[ok],pv=np.stack([pev[ix(k)]*w_ for k,w_ in zip(K,WW)]).sum(0),vz=np.stack([vz[ix(k)]*w_ for k,w_ in zip(K,WW)]).sum(0),k0=K[0],k1=K[1],k2=K[2])
    hn=h0+E_@d;c=cesta[ok];cj_=c|nac[ok];print('kolo',kolo,'uzlů',free.sum(),'bodů',m,'zbytek na cestách p50/p90/p99',np.percentile(abs(r[c]),[50,90,99]).round(3),'posun uzlů p99',np.percentile(abs(d),99).round(2),'max',abs(d).max().round(2),round(time.time()-t0),'s')
    if kolo==0:
        bad=np.zeros((GM,GN),int);l=cj_&(t==0)&(abs(r)>.07);np.add.at(bad,(jj[l],ii[l]),1);n=(bad>=2)[:-1,:-1]&~RIV;C|=n;print('přidat buněk',n.sum())
    if kolo==1:   # kde nestačí ani 5 m (úzký chodník napříč svahem, dům u meze), buňka po 2 m
        sk=np.zeros((GM,GN));e=np.where(cj_,np.clip((abs(r)-.035)*8,0,2),np.clip(abs(r)-.45,0,2)*1.5);l=(t==2)|(t==0);e=e*CR[np.clip(z//2,0,4999).astype(int),np.clip((x-10)//2,0,5624).astype(int)];np.add.at(sk,(jj[l],ii[l]),e[l]);vj,vi_=np.divmod(VYN,GN);l=(P[vj,vi_]==2)|(P[vj,vi_]==0);sk[vj[l],vi_[l]]=99;
        import glob;B_=[np.load(f) for f in sorted(glob.glob(S+'sikme*.npy'))]
        if B_:B_=np.vstack(B_);bj,bi=((B_[:,1]+6800)//10).astype(int),((B_[:,0]+7260)//10).astype(int);l=(P[bj,bi]==2)|(P[bj,bi]==0);np.add.at(sk,(bj[l],bi[l]),50.)
        rs=np.zeros((GM,GN));l=cj_&(t==0)&(abs(r)>.05);np.add.at(rs,(jj[l],ii[l]),1.);rs=(rs[:-1,:-1]>=3)&~np.load(S+'t5/mblizko.npy')[:GM-1,:GN-1];sk[:-1,:-1][RIV&~rs]=0;sk[-1]=0;print('buněk u řeky s cestou',(rs&RIV).sum());sk[:,-1]=0
        n=np.argsort(-sk.ravel())[:NMAX];n=n[sk.ravel()[n]>.45];print('buněk po 2 m',len(n),'vybráno z',(sk>.45).sum())
        for a_ in n:
            j_,i_=divmod(int(a_),GN);k5=np.arange(36);X5=i_*10+k5%6*2;Z5=j_*10+k5//6*2;C[j_,i_]=0;P[j_,i_]=5;v5=smp(X5-7260.,Z5-6800.)
            if RIV[min(j_,RIV.shape[0]-1),min(i_,RIV.shape[1]-1)]:   # břeh beze změny, jen pás cesty se srovná
                _u=k5%6/5;_v=k5//6/5;_h=[hn[ix(key(i_*10+a1,j_*10+b1))] for a1,b1 in((0,0),(10,0),(0,10),(10,10))];v5=np.where(_u+_v<=1,_h[0]*(1-_u-_v)+_h[1]*_u+_h[2]*_v,_h[3]*(_u+_v-1)+_h[1]*(1-_v)+_h[2]*(1-_u))
            NOVE.append((a_,len(fk)));fk.append(key(X5,Z5));fv.append(v5);fz.append(np.zeros(36,bool))
# uzly uvnitř parkovišť přesně na hladké ploše (skok u silnice jinak rozvlní i okolí); k cestě plynulý přechod podle velikosti buňky
_q=np.load(S+'t5/plocha.npz');_G2=_q['G'].astype('f8');_M=_q['M'];_x,_z=ux-7260.,uz-6800.
_st=np.full(N,10.);_st[ix(np.r_[key(ci*10+5,cj*10+5),key(ci*10+10,cj*10+5),key(ci*10+5,cj*10+10)])]=5
for _k,_e in zip(fk,ZB):_n=ix(_k);_st[_n]=np.minimum(_st[_n],10/_e[1])
for _k in fk[len(ZB):]:_n=ix(_k);_st[_n]=np.minimum(_st[_n],2.)
_l=np.flatnonzero(free&_M[np.clip((uz/2).astype(int),0,4999),np.clip(((_x-W0)/2).astype(int),0,5624)]);_cq=np.flatnonzero(kul|cesta&(V>=40))
_g2=lambda a,b:nd.map_coordinates(_G2,[(b+6800)/2-.5,(a-W0)/2-.5],order=1,mode='nearest');_F=np.load(S+'t5/F.npy',mmap_mode='r')
def _s2(a,b):   # sloučená hladká plocha (slouc.py), mimo ni plocha parkoviště
    x_=a+7260-.5;z_=b+6800-.5;i_=np.clip(np.floor(x_).astype(int),0,_F.shape[1]-2);j_=np.clip(np.floor(z_).astype(int),0,_F.shape[0]-2);u_,v_=x_-i_,z_-j_;s_=0.;t_=0.
    for dj,di,k_ in((0,0,(1-u_)*(1-v_)),(0,1,u_*(1-v_)),(1,0,(1-u_)*v_),(1,1,u_*v_)):f_=_F[j_+dj,i_+di];g_=~np.isnan(f_);s_=s_+np.where(g_,f_,0)*k_;t_=t_+g_*k_
    return np.where(t_>.2,s_/np.maximum(t_,1e-6),_g2(a,b))
_dy=abs(Y[_cq]-_s2(X[_cq]-7260.,ZZ[_cq]-6800.))>.04;_cq=_cq[_dy]   # jen cesty, které na ploše parkoviště neleží
_cq=_cq if len(_cq)>6 else np.arange(6);_t4=cKDTree(np.c_[X[_cq],ZZ[_cq]]);_dd,_iq=_t4.query(np.c_[ux[_l],uz[_l]].astype(float),k=6);_yr=(Y[_cq]-_s2(X[_cq]-7260.,ZZ[_cq]-6800.))[_iq];_w6=np.exp(-((_dd-_dd[:,:1])/2.)**2);_yr=(_yr*_w6).sum(1)/_w6.sum(1);_dm=_dd[:,0];_d=_dm/_st[_l];_cil=_s2(_x[_l],_z[_l])
# silnice jen o málo výš nebo níž: plocha se k ní zvedne plynule přes několik metrů; velký rozdíl (obrubník, svah, zídka) nechá plochu rovnou
_mal=abs(_yr)<.4;_cil=_cil+np.where(_mal,_yr*np.exp(-(np.maximum(_dm-1.,0)/4.5)**2),0);_vh=np.clip((_d-1.)/.5,0,1);_ro=_cil-hn[_l];_vh[abs(_ro)>1.2]=0
print('uzlů parkovišť na rovinu',(_vh>0).sum(),'z',len(_l),'oprava p50/90/99',np.percentile(abs(_ro*_vh),[50,90,99]).round(3));hn=hn.copy();hn[_l]+=_ro*_vh
for _ in range(3):hn[vi]=(1-dw)*hn[ix(d1)]+dw*hn[ix(d2)]
np.savez(S+'t5/ladeni.npz',ux=_x[_l],uz=_z[_l],vh=_vh,st=_st[_l],d=_d,hn=hn[_l],c=_cil,ro=_ro);g=lambda x,z:hn[ix(key(x,z))]
H=g(NI*10,NJ*10);cj,ci=np.nonzero(C);ce[cj,ci]=g(ci*10+5,cj*10+5);ri[cj,ci]=g(ci*10+10,cj*10+5);bo[cj,ci]=g(ci*10+5,cj*10+10);zapis(H,C,ce,ri,bo);np.save(S+'t5/C.npy',C)
Pz=np.array(Image.open(S+'t5/zdi0.png').convert('RGB')).astype(int);V1=-(-len(D['c'])//128)*11;Pz=np.vstack([Pz[:_V1],np.zeros((V1-_V1,Pz.shape[1],3),int),Pz[_V1:]]) if V1>_V1 else Pz;FD={(e[0]%GN-ZC,e[0]//GN):(e[1],n) for n,e in enumerate(ZB)};n=0;n0=len(D['d'])//2
for a_,q_ in NOVE:D['d']+=[int(a_%GN-ZC),int(a_//GN)];FD[(D['d'][-2],D['d'][-1])]=(5,q_)
vy=V1+-(-(len(D['d'])//2)//117)*6;PN=np.zeros((vy,Pz.shape[1],3),int);h_=min(vy,len(Pz));PN[:h_]=Pz[:h_];Pz=PN
for cl,nn,per,y0 in((D['c'],11,64,0),(D['d'],6,117,V1)):
    for k in range(len(cl)//2):
        e=FD.get((cl[2*k],cl[2*k+1]))
        if not e or e[0]!=nn-1:continue
        ox=k%per*nn;oy=y0+k//per*nn;b=Pz[oy:oy+nn,ox:ox+nn];hv_=g(fk[e[1]]%MX,fk[e[1]]//MX)
        w=np.round(hv_*100).astype(int).reshape(nn,nn)+32768;b[...,0]=w>>8;b[...,1]=w&255;n+=1
Image.fromarray(Pz.astype('u1')).save(Z+'zlin_zdi.png',optimize=True);json.dump(D,open(Z+'zlin_zdi.json','w'),separators=(',',':'));print('jemných buněk',n,'z toho nových',len(NOVE),round(time.time()-t0),'s')
# kontrola: výška řešení v zadaných bodech (srovnání s hotovým modelem)
if os.path.exists(S+'tst.npy'):
    q=np.load(S+'tst.npy');x=q[:,0]+7260;z=q[:,1]+6800;t=P[(z//10).astype(int),(x//10).astype(int)];s=np.choose(np.searchsorted([0,2,5,10],np.where(t==9,0,t)),[10,5,2,1]);a=(x//s).astype(int);b=(z//s).astype(int);u=x/s-a;w=z/s-b;lo=u+w<=1;a*=s;b*=s
    kk=[np.where(lo,key(a,b),key(a+s,b+s)),key(a+s,b),key(a,b+s)];ww=[np.where(lo,1-u-w,u+w-1),np.where(lo,u,1-w),np.where(lo,w,1-u)]
    np.save(S+'tstv.npy',np.c_[q,sum(hn[ix(k)]*v for k,v in zip(kk,ww)),t])
np.savez(S+'t5/hn.npz',U=U,hn=hn,P=P);np.save(S+'t5/jemP.npy',(P==5)|(P==10));np.save(S+'t5/jem1.npy',P==10)
