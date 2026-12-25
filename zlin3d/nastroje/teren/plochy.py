"""Hřiště a parkoviště jako roviny z laseru (šikmé podle skutečnosti, ale bez vln). Přepíše body cest uvnitř, zapíše pas2.npz."""
import json,numpy as np
from scipy import ndimage as nd
class Path:
    def __init__(s,r):s.r=r
    def contains_points(s,q):
        c=np.zeros(len(q),bool);x,z=q[:,0],q[:,1]
        for (a,b),(d,e) in zip(s.r,np.roll(s.r,-1,0)):
            if b!=e:c^=((b>z)!=(e>z))&(x<(d-a)*(z-b)/(e-b)+a)
        return c
S='/tmp/claude-0/s/296628641854/scratchpad/';Q=json.loads(json.loads(open(S+'plo.txt').read()[5:]));G=np.load(S+'t5/G.npy').astype('f8');smp=lambda x,z:nd.map_coordinates(G,[(z+6800)/2-.5,(x+7250)/2-.5],order=1,mode='nearest')
p=np.load(S+'pas.npz');X,Z,Y,V=[p[k] for k in('X','Z','Y','V')];o=np.argsort(X);Xs=X[o];zr=np.zeros(len(X),bool);A=[];n=[0,0,0];VY=set();ROV=[];T=np.load(S+'pasT.npy')
for t,i,r in Q:
    if t==1 and i in(723,2277,330):continue   # výběh u stáje, dopravní hřiště ve svahu
    r=np.array(r).reshape(-1,2);a,b=r.min(0);c,d=r.max(0)
    if (c-a)*(d-b)<60 or (c-a)*(d-b)>6e4 or a<-7200 or None in r:continue
    P=Path(r);s=1.5;gx,gz=np.meshgrid(np.arange(a+.4,c,s),np.arange(b+.4,d,s));gx,gz=gx.ravel(),gz.ravel();m=P.contains_points(np.c_[gx,gz]);gx,gz=gx[m],gz[m]
    if len(gx)<12 or t==0:continue
    y=smp(gx,gz);u,v=gx-gx.mean(),gz-gz.mean();M=np.c_[u*0+1,u,v];
    if t==0:M=np.c_[M,(u*u-v*v)/50,u*v/50] if len(gx)>150 else M
    w=np.ones(len(u))
    for _ in range(8):k=np.linalg.lstsq(M*w[:,None],y*w,rcond=None)[0];e=abs(y-M@k);w=1/np.sqrt(1+(e/.12)**2)
    skl=np.hypot(k[1],k[2])
    if np.percentile(e,80)>(.7 if t==1 else .3 if t else .18) or skl>(.3 if t==1 else .05 if t else .13):n[2]+=1;print('vynecháno',t,i,gx.mean().round(),gz.mean().round(),len(gx),skl.round(3)) if t==1 else 0;continue
    if t==1:   # hřiště vodorovné; jen velká travnatá smí mít mírný spád
        if skl>.03:print('hřiště',i,gx.mean().round(),gz.mean().round(),len(gx),'sklon v laseru',skl.round(3))
        c_=.01/skl if skl>.01 and len(gx)>2200 else 0;k[1:]*=c_
    f=M@k;g=abs(y-f)<(2 if t==1 else .7);A.append(np.c_[gx,gz,f,np.full(len(gx),40. if t==1 else 18.)][g]);n[t>0]+=1
    if t==1:ROV.append((i,r,k[0]-k[1]*gx.mean()-k[2]*gz.mean(),k[1],k[2]))
    if t==1:   # rovina přesahuje o 2 m za okraj (nesmí sahat na cestu); kde za okrajem terén uskočí, jemné buňky
        for q_ in range(len(r)):
            A_,B_=r[q_],r[(q_+1)%len(r)];L_=np.hypot(*(B_-A_))
            if L_<.5:continue
            u_=(B_-A_)/L_;no=np.array([-u_[1],u_[0]]);no=-no if P.contains_points((A_+B_)[None]/2+no*.3)[0] else no;tt=np.arange(0,L_+1.2,1.2).clip(0,L_);ed=A_+tt[:,None]*u_
            yf=k[0]+k[1]*(ed[:,0]-gx.mean())+k[2]*(ed[:,1]-gz.mean())
            for d_ in(.1,1.1):
                q2=ed+no*d_;ok=np.isnan(T[np.clip(((q2[:,1]+6800)/2).astype(int),0,4999),np.clip(((q2[:,0]+7250)/2).astype(int),0,5624)])&(abs(smp(q2[:,0],q2[:,1])-yf)<3);A.append(np.c_[q2,yf,np.full(len(q2),40.)][ok])
            st=np.max([abs(smp(ed[:,0]+no[0]*d_,ed[:,1]+no[1]*d_)-yf) for d_ in(0,2.5,5)],0)
            for w_ in(-1.5,.1,1.5,2.5):q2=(ed+no*w_)[st>.35];VY.update((int((z_+6800)//10)*1127+int((x_+7260)//10)) for x_,z_ in q2)
    lo,hi=np.searchsorted(Xs,[a,c]);j=o[lo:hi];j=j[(Z[j]>b)&(Z[j]<d)&(p['K'][j]<=1)];j=j[P.contains_points(np.c_[X[j],Z[j]])] if len(j) else j;zr[j]=1
# parkoviště, dvory a stání (zemni.py): body po 2 m přímo z hladké plochy, profily pěšin a příjezdů uvnitř se nahradí
zo=np.load(S+'t5/zona.npy');j_,i_=np.nonzero(zo);A.append(np.c_[i_*2-7249.,j_*2-6799.,G[j_,i_],np.full(len(j_),30.)]);zr|=zo[np.clip(((Z+6800)/2).astype(int),0,4999),np.clip(((X+7250)/2).astype(int),0,5624)]&(p['K']<=1)
A=np.vstack(A);l=~zr;print('parkovišť',n[0],'hřišť',n[1],'stupňovité nebo ve svahu',n[2],'bodů',len(A),'nahrazeno bodů cest',zr.sum())
np.savez(S+'pas2.npz',X=np.r_[X[l],A[:,0]],Z=np.r_[Z[l],A[:,1]],Y=np.r_[Y[l],A[:,2]],V=np.r_[V[l],A[:,3]])

np.save(S+'t5/vyn.npy',np.array(sorted(VY)));print('hrany hřišť: buněk po 2 m',len(VY))
np.savez(S+'t5/rov.npz',R=np.array([(j,x_,z_,a_,b_,c_) for j,(i_,r_,a_,b_,c_) in enumerate(ROV) for x_,z_ in r_]))
