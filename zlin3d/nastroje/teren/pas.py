"""Hladké podélné profily všech cest z DMR 5G (cesty nižší třídy se na křížení napojí na vyšší) -> pas.npz: body x,z,cíl,váha"""
import json,numpy as np
from scipy import ndimage as nd
from scipy.linalg import solveh_banded
S='/tmp/claude-0/s/296628641854/scratchpad/';W0=-7250
R,ZB,PP=json.loads(json.loads(open(S+'rds2.txt').read()[5:]));G=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,np.load(S+'dmr2.npy')-224.4413]).astype('f8');hh,ww=G.shape;_o=np.load(S+'t5/oprm.npy');G=np.where(_o,np.load(S+'t5/Gz.npy'),G)
smp=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
JB=np.zeros((1002,1128),bool);o=np.array([(q[0]//1127,q[0]%1127) for q in ZB]);JB[o[:,0],o[:,1]]=1
import os
if os.path.exists(S+'sik10.npy'):_s=np.load(S+'sik10.npy');JB[_s[:,1],_s[:,0]]=1   # buňky po 1 m potřebují husté body
if os.path.exists(S+'t5/jemP.npy'):_s=np.load(S+'t5/jemP.npy');JB[:_s.shape[0],:_s.shape[1]]|=_s   # všechny jemné buňky z minulého výpočtu: body musí být hustší než síť
J1=np.zeros_like(JB)
if os.path.exists(S+'t5/jem1.npy'):_s=np.load(S+'t5/jem1.npy');J1[:_s.shape[0],:_s.shape[1]]|=_s   # buňky po 1 m: ještě hustší
T=np.full((hh,ww),np.nan,'f4');To=T.copy();QT=np.zeros((4,hh,ww),'f4');QO=QT.copy()   # QT,QO: poloha bodu a spád, ze kterého je výška (jinak by cesta vedle šla po schůdcích 2 m)
kor=lambda M,Q,i,j,x,z:M[i,j]+Q[2][i,j]*(x-Q[0][i,j])+Q[3][i,j]*(z-Q[1][i,j])
L=[]   # To = jen skutečná šířka cesty (kdo leží výš v pořadí, má přednost)
for c,w,l in R:
    p=np.array(l).reshape(-1,2);d=np.hypot(*np.diff(p,axis=0).T);k=np.r_[True,d>.05];p=p[k];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if len(p)>1 and s[-1]>1:L.append((c,w or 5,p,s))
from scipy.spatial import cKDTree as _T
_b=[]
for _q in [b[4] for b in json.load(open('/home/user/Claud/zlin3d/zlin_mosty.json'))['b']]+[w[0] for w in json.load(open('/home/user/Claud/zlin3d/zlin_zdi.json'))['w']]+json.load(open(S+'mostyC.json')):
    _p=np.array(_q,float).reshape(-1,2)
    for _u,_v in zip(_p[:-1],_p[1:]):_b.append(_u+(_v-_u)*np.linspace(0,1,int(np.hypot(*(_v-_u))/3)+2)[:,None])
TMO=_T(np.vstack(_b));PRV=[];DBG=[]
# příjezd a pěšina uvnitř parkoviště míří na jeho hladkou rovinu (z minulého výpočtu), aby na jeho kraji nevznikl schod
_pl=np.load(S+'t5/plocha.npz');PG,PM=_pl['G'].astype('f8'),nd.binary_erosion(_pl['M'],iterations=1);PMO=_pl['M']
smq=lambda x,z:nd.map_coordinates(PG,[(z+6800)/2-.5,(x-W0)/2-.5],order=1,mode='nearest')
L.sort(key=lambda q:(-q[0],-q[3][-1]));X,Z,Y,V,KL,II,NN,SS=[],[],[],[],[],[],[],[];kr=0
for ci_,(c,w,p,s) in enumerate(L):
    n=max(3,int(np.ceil(s[-1]/2))+1);t=np.linspace(0,s[-1],n);ds=t[1];x=np.interp(t,s,p[:,0]);z=np.interp(t,s,p[:,1])
    a=np.gradient(nd.gaussian_filter1d(x,1,mode='nearest'));b=np.gradient(nd.gaussian_filter1d(z,1,mode='nearest'));e=np.hypot(a,b)+1e-9;e_u=e;nx,nz=-b/e,a/e
    e=1.7 if c==3 else w/2+(1.5 if c in(2,4) else .3);e=max(e,1.2)
    y=np.median([smp(x+nx*q,z+nz*q) for q in(-1.2,0,1.2)],0)
    i=np.clip(((z+6800)/2).astype(int),0,hh-1);j=np.clip(((x-W0)/2).astype(int),0,ww-1);pk=PMO[i,j]&(c<2)&(abs(smq(x,z)-y)<1.) if c<2 else np.zeros(n,bool);y=np.where(pk,smq(x,z),y);an=kor(T,QT,i,j,x,z);mz_=.8 if c else .6;m=~np.isnan(an)&(abs(an-y)<mz_)
    mw=np.where(m,np.clip((mz_-abs(np.nan_to_num(an)-y))/.25,.02,1)*np.where(np.isnan(To[i,j])&(c<2),6.,60.),0)   # napojení bez skoku: mimo skutečnou šířku druhé cesty a u velkého rozdílu jen slabě
    wt=np.where(m,mw,np.where(pk,5.,1.));tg=np.where(m,an,y);out=(x<W0)|(x>3995)|(z<-6795)|(z>3195)
    lam=(({4:55,3:80,2:45,1:39,0:34}[c]/6.283)/ds)**4
    # odlehlé hodnoty (most, podjezd, zeď) se po prvním proložení vynechají
    for it in range(3):
        A=np.zeros((3,n));A[2]=wt;q=np.zeros(n);q[:-2]+=1;q[1:-1]+=4;q[2:]+=1;A[2]+=lam*q;o=np.zeros(n-1);o[:-1]-=2;o[1:]-=2;A[1,1:]=lam*o;A[0,2:]=lam;A[2]+=1e-6
        h=solveh_banded(A,wt*tg);r=abs(h-y);wt=np.where(m,mw,np.where(pk,5.,1/np.maximum(1,(r/.25)**2)))
    # dlouhý úsek, který prokládání zahodilo jako odlehlý, ale most ani zeď tam není: cesta opravdu vede jinak -> držet se laseru a dovolit ostřejší lom
    if abs(x[0]+395.3)<.1 and abs(z[0]-57)<.1 or abs(x[-1]+395.3)<.1 and abs(z[-1]-57)<.1:   # vyšlapaná pěšina za autobusovým nádražím kopíruje terén
        print('pěšina',(h-y).round(2)[:16].tolist(),m[:16].astype(int).tolist());h=nd.gaussian_filter1d(y,1.2,mode='nearest')
    od=(abs(h-y)>.45)&~m
    if od.any() and c not in(3,4):
        lab,nl=nd.label(nd.binary_closing(np.pad(od,3),iterations=2)[3:-3]);bl=(TMO.query(np.c_[x,z])[0]<14)|((x>-620)&(x<-350)&(z>-270)&(z<120));R_=np.zeros(n,bool)
        for k_ in range(1,nl+1):
            q_=lab==k_
            if q_.sum()*ds>=9 and abs(h-y)[q_].max()<2.4 and not bl[q_].any():R_|=q_
        if R_.any():
            PRV.append((R_.sum()*ds,c,x[R_].mean(),z[R_].mean(),abs(h-y)[R_].max()));R2=nd.binary_dilation(R_,iterations=int(8/ds)+1);lv=np.where(R2,lam/4.,lam);lv=np.exp(nd.gaussian_filter1d(np.log(lv),max(1.,4/ds),mode='nearest'))
            ys=np.where(R2,nd.gaussian_filter1d(nd.median_filter(y,5,mode='nearest'),2.,mode='nearest'),y);w2=np.where(m,mw,np.where(R2,1.,wt))
            A=np.zeros((3,n));q=np.zeros(n);k_=lv[1:-1];q[:-2]+=k_;q[1:-1]+=4*k_;q[2:]+=k_;A[2]=w2+q+1e-6;o=np.zeros(n-1);o[:-1]-=2*k_;o[1:]-=2*k_;A[1,1:]=o;A[0,2:]=k_;h=solveh_banded(A,w2*np.where(m,an,ys))
    DBG.append(np.c_[np.full(n,ci_),np.full(n,c),x,z,y,h,m,(R2 if od.any() and c not in(3,4) and R_.any() else np.zeros(n)),np.full(n,ds)])
    # příčný spád: skutečný směr, nejvýš 1,8 % (ulice a příjezd 1,2 %, chodník 0,6 %)
    sl=(np.median([smp(x+nx*q,z+nz*q) for q in(e*.6,e*.9,e*1.2)],0)-np.median([smp(x-nx*q,z-nz*q) for q in(e*.6,e*.9,e*1.2)],0))/(1.8*e);sl=np.where(abs(sl)<.35,sl,0);mx={4:.018,3:0,2:.012,1:.012,0:.006}[c]
    sl=np.clip(nd.gaussian_filter1d(np.clip(sl,-.06,.06),5,mode='nearest'),-mx,mx)
    gh=np.gradient(nd.gaussian_filter1d(h,1.,mode='nearest'),ds);ux_,uz_=a/e_u,b/e_u;gx_,gz_=gh*ux_+sl*nx,gh*uz_+sl*nz
    kr+=m.sum();k=np.arange(-int(np.ceil((e+2)/1.4)),int(np.ceil((e+2)/1.4))+1)*1.4
    for q in k:
        i=np.clip(((z+nz*q+6800)/2).astype(int),0,hh-1);j=np.clip(((x+nx*q-W0)/2).astype(int),0,ww-1);PQ=(x+nx*q,z+nz*q,gx_,gz_);u=np.isnan(T[i,j]);T[i[u],j[u]]=(h+q*sl)[u]
        for w_ in range(4):QT[w_][i[u],j[u]]=PQ[w_][u]
        if abs(q)<=e+.2:
            u=np.isnan(To[i,j]);To[i[u],j[u]]=(h+q*sl)[u]
            for w_ in range(4):QO[w_][i[u],j[u]]=PQ[w_][u]
    eo=e if c in(2,3,4) else e+.6   # vodorovný pás o kousek širší než cesta, aby se okraj nenaklonil k sousednímu uzlu
    W={4:30,3:20,2:30,1:45,0:80}[c]
    tt=np.linspace(0,n-1,2*n-1);sk=abs(np.gradient(h,ds));rc=nd.maximum_filter1d(abs(smp(x,z)-h),3,mode='nearest');D2=[np.interp(tt,np.arange(n),v) for v in(x,z,nx,nz,h,sk,sl,rc)];D3=[(v[1:]+v[:-1])/2 for v in D2];o2=np.interp(tt,np.arange(n),out*1.)>0
    for q,hu in[(q,0) for q in np.linspace(-eo,eo,max(3,int(2*eo/(1. if c==0 else 1.5))+1))]+[(q,1) for q in np.linspace(-eo,eo,max(3,int(2*eo/.7)+1))]+[(q,2) for q in np.linspace(-eo+.25,eo-.25,max(3,int(2*eo/.5)))]:
        if hu==2:X_,Z_,NX_,NZ_,H_,K_,SL,RC=D3
        elif hu:X_,Z_,NX_,NZ_,H_,K_,SL,RC=D2
        else:X_,Z_,NX_,NZ_,H_,K_,SL,RC=x,z,nx,nz,h,sk,sl,rc
        H_=H_+q*SL;xx,zz=X_+NX_*q,Z_+NZ_*q;jb=(J1 if hu==2 else JB)[np.clip(((zz+6800)//10).astype(int),0,1001),np.clip(((xx+7260)//10).astype(int),0,1127)]
        if hu and not jb.any():continue
        i=np.clip(((zz+6800)/2).astype(int),0,hh-1);j=np.clip(((xx-W0)/2).astype(int),0,ww-1)
        r=abs(smp(xx,zz)-H_);u=o2[1:] if hu==2 else o2 if hu else out;t=np.nan_to_num(abs(kor(To,QO,i,j,xx,zz)-H_));vn=(RC<.5)&(abs(q)<=w/2+.25)&(c!=3);g=~u&((r<np.where(jb,1.2,2.2))|vn&(r<4))&(t<.1+.6*K_)&(jb==bool(hu))
        X.append(xx[g]);Z.append(zz[g]);Y.append(H_[g]);V.append(W*np.where(vn[g],np.maximum(.5,1/(1+(r[g]/1.3)**4)),1/(1+(r[g]/(1.3 if c in(2,4) else 1.1))**4)));KL.append(np.full(g.sum(),c));II.append(np.full(g.sum(),ci_));NN.append(np.full(g.sum(),q));SS.append((((np.arange(len(H_))+(.5 if hu==2 else 0))*ds*(.5 if hu else 1))[g]))
X,Z,Y,V=map(np.concatenate,(X,Z,Y,V));print('cest',len(L),'bodů',len(X),'napojených',kr,'odchylka profilu od laseru: medián',np.median(abs(smp(X,Z)-Y)).round(3),'p95',np.percentile(abs(smp(X,Z)-Y),95).round(2))
_J,_I=np.nonzero(~np.isnan(T));T[_J,_I]=kor(T,QT,_J,_I,_I*2+W0+1.,_J*2-6799.)   # rastr = výška ve středu buňky, ne v bodě, ze kterého přišla
np.savez(S+'pas.npz',X=X,Z=Z,Y=Y,V=V,K=np.concatenate(KL),I=np.concatenate(II),N=np.concatenate(NN),A=np.concatenate(SS));np.save(S+'pasT.npy',T)

np.save(S+'pasD.npy',np.vstack(DBG))
import json as _j;_j.dump([[int(c),float(w),np.round(p,2).ravel().tolist()] for c,w,p,s in L],open(S+'pasL.json','w'))
PRV.sort(key=lambda q:-q[0]*q[4]);print('úseků vrácených k laseru',len(PRV),'délka',round(sum(q[0] for q in PRV)),[(int(q[1]),int(q[2]),int(q[3]),int(q[0]),round(float(q[4]),1)) for q in PRV[:25]])
