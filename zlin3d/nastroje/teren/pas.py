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
T=np.full((hh,ww),np.nan,'f4');To=T.copy();L=[]   # To = jen skutečná šířka cesty (kdo leží výš v pořadí, má přednost)
for c,w,l in R:
    p=np.array(l).reshape(-1,2);d=np.hypot(*np.diff(p,axis=0).T);k=np.r_[True,d>.05];p=p[k];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if len(p)>1 and s[-1]>1:L.append((c,w or 5,p,s))
L.sort(key=lambda q:(-q[0],-q[3][-1]));X,Z,Y,V,KL,II,NN,SS=[],[],[],[],[],[],[],[];kr=0
for ci_,(c,w,p,s) in enumerate(L):
    n=max(3,int(np.ceil(s[-1]/2))+1);t=np.linspace(0,s[-1],n);ds=t[1];x=np.interp(t,s,p[:,0]);z=np.interp(t,s,p[:,1])
    a=np.gradient(nd.gaussian_filter1d(x,1,mode='nearest'));b=np.gradient(nd.gaussian_filter1d(z,1,mode='nearest'));e=np.hypot(a,b)+1e-9;nx,nz=-b/e,a/e
    e=1.7 if c==3 else w/2+(1.5 if c in(2,4) else .3);e=max(e,1.2)
    y=np.median([smp(x+nx*q,z+nz*q) for q in(-1.2,0,1.2)],0)
    i=np.clip(((z+6800)/2).astype(int),0,hh-1);j=np.clip(((x-W0)/2).astype(int),0,ww-1);an=T[i,j];m=~np.isnan(an)&(abs(an-y)<(.8 if c else .6))
    wt=np.where(m,60.,1.);tg=np.where(m,an,y);out=(x<W0)|(x>3995)|(z<-6795)|(z>3195)
    lam=(({4:55,3:80,2:45,1:35,0:28}[c]/6.283)/ds)**4
    # odlehlé hodnoty (most, podjezd, zeď) se po prvním proložení vynechají
    for it in range(3):
        A=np.zeros((3,n));A[2]=wt;q=np.zeros(n);q[:-2]+=1;q[1:-1]+=4;q[2:]+=1;A[2]+=lam*q;o=np.zeros(n-1);o[:-1]-=2;o[1:]-=2;A[1,1:]=lam*o;A[0,2:]=lam;A[2]+=1e-6
        h=solveh_banded(A,wt*tg);r=abs(h-y);wt=np.where(m,60.,1/np.maximum(1,(r/.25)**2))
    # příčný spád: skutečný směr, nejvýš 1,8 % (ulice a příjezd 1,2 %, chodník 0,6 %)
    sl=(np.median([smp(x+nx*q,z+nz*q) for q in(e*.6,e*.9,e*1.2)],0)-np.median([smp(x-nx*q,z-nz*q) for q in(e*.6,e*.9,e*1.2)],0))/(1.8*e);sl=np.where(abs(sl)<.35,sl,0);mx={4:.018,3:0,2:.012,1:.012,0:.006}[c]
    sl=np.clip(nd.gaussian_filter1d(np.clip(sl,-.06,.06),5,mode='nearest'),-mx,mx)
    kr+=m.sum();k=np.arange(-int(np.ceil((e+2)/1.4)),int(np.ceil((e+2)/1.4))+1)*1.4
    for q in k:
        i=np.clip(((z+nz*q+6800)/2).astype(int),0,hh-1);j=np.clip(((x+nx*q-W0)/2).astype(int),0,ww-1);u=np.isnan(T[i,j]);T[i[u],j[u]]=(h+q*sl)[u]
        if abs(q)<=e+.2:u=np.isnan(To[i,j]);To[i[u],j[u]]=(h+q*sl)[u]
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
        r=abs(smp(xx,zz)-H_);u=o2[1:] if hu==2 else o2 if hu else out;t=np.nan_to_num(abs(To[i,j]-H_));vn=(RC<.5)&(abs(q)<=w/2+.25)&(c!=3);g=~u&((r<np.where(jb,1.2,2.2))|vn&(r<4))&(t<.1+1.7*K_)&(jb==bool(hu))
        X.append(xx[g]);Z.append(zz[g]);Y.append(H_[g]);V.append(W*np.where(vn[g],np.maximum(.5,1/(1+(r[g]/1.3)**4)),1/(1+(r[g]/(1.3 if c in(2,4) else 1.1))**4)));KL.append(np.full(g.sum(),c));II.append(np.full(g.sum(),ci_));NN.append(np.full(g.sum(),q));SS.append((((np.arange(len(H_))+(.5 if hu==2 else 0))*ds*(.5 if hu else 1))[g]))
X,Z,Y,V=map(np.concatenate,(X,Z,Y,V));print('cest',len(L),'bodů',len(X),'napojených',kr,'odchylka profilu od laseru: medián',np.median(abs(smp(X,Z)-Y)).round(3),'p95',np.percentile(abs(smp(X,Z)-Y),95).round(2))
np.savez(S+'pas.npz',X=X,Z=Z,Y=Y,V=V,K=np.concatenate(KL),I=np.concatenate(II),N=np.concatenate(NN),A=np.concatenate(SS));np.save(S+'pasT.npy',T)

import json as _j;_j.dump([[int(c),float(w),np.round(p,2).ravel().tolist()] for c,w,p,s in L],open(S+'pasL.json','w'))
