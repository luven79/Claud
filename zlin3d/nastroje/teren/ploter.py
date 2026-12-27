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
zo=np.load(S+'t5/zona.npy');# kde je dvůr nebo stání šikmé víc než 3 %, vede se cesta skrz vodorovně napříč a okolí se k ní plynule přizpůsobí
# každé parkoviště = jedna hladká plocha (rovina, u velkých s mírným prohnutím), odchylky laseru do 8 m vyhlazené; skok (rampa, dvě úrovně) zůstává
from PIL import Image as _I,ImageDraw as _ID
_K0=np.zeros(zo.shape);_M0=np.zeros(zo.shape,bool);_ST=np.zeros(zo.shape,bool);_np=[0,0,0]
for _q in json.loads(json.loads(open(S+'auts60.txt').read()[5:]))['k']:
    r=np.array(_q[1],float)
    if len(r)<6:continue
    r=r.reshape(-1,2);i0,j0=((r.min(0)+[7250,6800])/2).astype(int)-1;i1,j1=((r.max(0)+[7250,6800])/2).astype(int)+2
    if i0<0 or j0<0 or i1>5624 or j1>4999 or (i1-i0)*(j1-j0)>30000:continue
    im=_I.new('L',(i1-i0,j1-j0));_ID.Draw(im).polygon([((x+7250)/2-i0,(z+6800)/2-j0) for x,z in r],fill=1);m=(np.asarray(im)>0)&zo[j0:j1,i0:i1]
    if m.sum()<8:continue
    g=G[j0:j1,i0:i1];jj,ii=np.nonzero(m);y=g[m];u=(ii-ii.mean())*2.;v=(jj-jj.mean())*2.;M=np.c_[u*0+1,u,v];M=np.c_[M,u*u/200,v*v/200,u*v/200] if m.sum()>120 else M;w=np.ones(len(y))
    for _ in range(8):k=np.linalg.lstsq(M*w[:,None],y*w,rcond=None)[0];e=y-M@k;w=1/np.sqrt(1+(e/.1)**2)
    a90=np.percentile(abs(e),90)
    if a90>.9:_np[2]+=1;continue
    if a90<.15:f=M@k;_np[0]+=1
    else:   # větší odchylky: rovina + jen dlouhé vlny
        E=np.zeros(m.shape);E[m]=e;sg=5.;f=M@k+(nd.gaussian_filter(E,sg)/np.maximum(nd.gaussian_filter(m.astype(float),sg),1e-3))[m];_np[1]+=1
    d=f-y;d[abs(d)>.6]*=.0;K=_K0[j0:j1,i0:i1];K[m]=d;_M0[j0:j1,i0:i1][m]=1;_ST[j0:j1,i0:i1][m]=np.hypot(k[1],k[2])>.035
_r=nd.distance_transform_edt(~_M0,return_distances=True,return_indices=True);_u2=np.ones(zo.shape,bool);_m2=p['K']==2;_u2[np.clip(((Z[_m2]+6800)/2).astype(int),0,4999),np.clip(((X[_m2]+7250)/2).astype(int),0,5624)]=0;_du=nd.distance_transform_edt(_u2)*2.;_K0*=np.clip((_du-2.)/5.,0,1)   # u ulice platí laser, který na ni navazuje
G=np.where(zo,G+_K0[tuple(_r[1])]*np.exp(-(_r[0]*2/4.)**2)*np.clip((_du-2.)/5.,0,1),G);
# body cest uvnitř parkoviště, které se od jeho plochy liší o víc než 18 cm (zbytek schodů, zdi, mostku), do parkoviště nepatří
_dv=nd.distance_transform_edt(np.pad(_M0,1))[1:-1,1:-1]*2.;_jj=np.clip(((Z+6800)/2).astype(int),0,4999);_ii=np.clip(((X+7250)/2).astype(int),0,5624)
_o=(_dv[_jj,_ii]>2.5)&(p['K']<=1)&(abs(nd.map_coordinates(G,[(Z+6800)/2-.5,(X+7250)/2-.5],order=1,mode='nearest')-Y)>.18);zr|=_o;print('body cest vyřazené z parkovišť',_o.sum())
print('parkoviště hladké: rovina',_np[0],'dlouhé vlny',_np[1],'dvě úrovně (beze změny)',_np[2])
_gy,_gx=np.gradient(nd.gaussian_filter(G,1.),2.);_s=np.hypot(_gx,_gy);_c=zo&~np.isnan(T)&(abs(np.nan_to_num(T)-G)<.8);_w=_c*1.   # cesta přes dvůr drží svůj hladký profil vždy (dřív jen ve sklonu nad 3 %, jinde ji zvlnil laser dvora)
# parkoviště a stání (auta z ortofota) zůstávají hladkou rovinou, cesta jimi jde v jejich spádu
from PIL import Image as _I,ImageDraw as _ID
_im=_I.new('L',(5625,5000));_dr=_ID.Draw(_im);_J=json.loads(json.loads(open(S+'auts60.txt').read()[5:]))
for _q in _J['k']:
    _p=_q[1]
    if len(_p)>5:_dr.polygon([((_p[k]+7250)/2,(_p[k+1]+6800)/2) for k in range(0,len(_p),2)],fill=1)
_ch=np.zeros(zo.shape,bool);_m=p['K']==0;_ch[np.clip(((Z[_m]+6800)/2).astype(int),0,4999),np.clip(((X[_m]+7250)/2).astype(int),0,5624)]=1;_car=np.load(S+'t5/car.npy')>0
_st=nd.binary_dilation((np.asarray(_im)>0)|_car,iterations=1)&~(_ch&~_car);_w=_w*(1-np.clip(nd.gaussian_filter(_st.astype(float),1.6)*2-.35,0,1));print('stání',_st.sum(),'chodník',_ch.sum())
_d=np.where(_c,np.nan_to_num(T)-G,0)*_w
_r=nd.distance_transform_edt(~(_w>0),return_distances=True,return_indices=True);_e=_d[tuple(_r[1])]*np.exp(-(_r[0]*2/4.)**2)*(~_st);G=np.where(zo,G+np.where(_w>0,_d,_e),G);print('dvory srovnané podle cest: buněk',(_w>0).sum())
_k=_w>0;j_,i_=np.nonzero(zo&~_k);A.append(np.c_[i_*2-7249.,j_*2-6799.,G[j_,i_],np.full(len(j_),30.)]);zr|=(zo&~_k)[np.clip(((Z+6800)/2).astype(int),0,4999),np.clip(((X+7250)/2).astype(int),0,5624)]&(p['K']<=1)
# okraj srovnaného pruhu, kam body cesty nesahají
_n=_k.copy();_j=np.clip(((Z[~zr]+6800)/2).astype(int),0,4999);_i=np.clip(((X[~zr]+7250)/2).astype(int),0,5624);_n[_j,_i]=0;j_,i_=np.nonzero(_n);A.append(np.c_[i_*2-7249.,j_*2-6799.,G[j_,i_],np.full(len(j_),30.)])
# auto na přechodu mezi chodníkem a stáním: pod ním rovná ploška (spád nejvýš 8 %)
if __import__('os').path.exists(S+'auts_nak.npy'):
    from scipy.spatial import cKDTree
    _q=np.load(S+'auts_nak.npy');_t=cKDTree(np.c_[X,Z]);_B=np.vstack(A)[:,:2];_BY=np.vstack(A)[:,2];_tb=cKDTree(_B);_bz=np.zeros(len(_B),bool);_nv=[]
    _u,_v=[k.ravel() for k in np.meshgrid(np.arange(-2.6,2.7,.65),np.arange(-1.3,1.4,.65))]
    _voz=np.load(S+'t5/voz1.npy',mmap_mode='r')   # vozovka po 1 m: ploška do ní nesmí
    _vv=lambda x,z:_voz[np.clip((np.asarray(z)+6800).astype(int),0,9999),np.clip((np.asarray(x)+7260).astype(int),0,11259)]>0
    for x_,z_,a_,*h_ in _q:
        c_,s_=np.cos(np.radians(a_)),np.sin(np.radians(a_));h_=np.array(h_);xx,zz=x_+c_*_u-s_*_v,z_+s_*_u+c_*_v;g_=smp(xx,zz);k=np.linalg.lstsq(np.c_[_u,_v,_u*0+1],g_,rcond=None)[0];n_=np.hypot(k[0],k[1]);k[:2]*=min(1,.08/(n_+1e-9))
        if n_>.35:k=np.array([0,0,float(np.median(g_))])   # auto přes hranu zdi: úroveň, na které stojí větší část
        _dv=[]   # výška podle zadaných bodů v okolí (okraj parkoviště by jinak spadl do svahu)
        for t_,P_,W_,Y_ in((_t,np.c_[X,Z],zr,Y),(_tb,_B,_bz,_BY)):
            j=np.array(t_.query_ball_point((x_,z_),4.),int)
            if len(j):j=j[~W_[j]];d_=P_[j]-(x_,z_);_dv+=(Y_[j]-(k[0]*(d_[:,0]*c_+d_[:,1]*s_)+k[1]*(-d_[:,0]*s_+d_[:,1]*c_)+k[2])).tolist()
        if len(_dv)>3:_m=float(np.median(_dv));k[2]+=_m if abs(_m)<1.2 else 0
        for t_,P_,mk in((_t,np.c_[X,Z],zr),(_tb,_B,_bz)):
            j=np.array(t_.query_ball_point((x_,z_),3.2),int)
            if len(j):d_=P_[j]-(x_,z_);mk[j[(abs(d_[:,0]*c_+d_[:,1]*s_)<2.9)&(abs(-d_[:,0]*s_+d_[:,1]*c_)<1.6)&~_vv(P_[j,0],P_[j,1])]]=1
        _o=~_vv(xx,zz);_nv.append(np.c_[xx,zz,k[0]*_u+k[1]*_v+k[2],np.full(len(_u),45.)][_o])
    A=[np.vstack(A)[~_bz]]+_nv;print('aut s rovnou ploškou',len(_q))
np.savez(S+'t5/plocha.npz',G=G.astype('f4'),M=_M0)
A=np.vstack(A);l=~zr;print('parkovišť',n[0],'hřišť',n[1],'stupňovité nebo ve svahu',n[2],'bodů',len(A),'nahrazeno bodů cest',zr.sum())
if __import__('os').path.exists(S+'t5/jemP.npy'):   # dvory v jemných buňkách: body po 1 m (jinak uzly mezi nimi kmitají)
    _P=np.load(S+'t5/jemP.npy');_a=A[(A[:,3]==30)&(A[:,0]%2==1)&(A[:,1]%2==1)] if len(A) else A;_a=_a[_P[np.clip((_a[:,1]+6800)//10,0,_P.shape[0]-1).astype(int),np.clip((_a[:,0]+7260)//10,0,_P.shape[1]-1).astype(int)]];_z=np.zeros(zo.shape,bool);_z[np.clip(((A[:,1]+6800)/2).astype(int),0,4999),np.clip(((A[:,0]+7250)/2).astype(int),0,5624)]=1;_N=[]
    for dx_,dz_ in((1,0),(0,1),(1,1)):
        x_,z_=_a[:,0]+dx_,_a[:,1]+dz_;j_=((_a[:,1]+6800)/2).astype(int);i_=((_a[:,0]+7250)/2).astype(int);m_=_z[np.clip(j_+(dz_>0),0,4999),np.clip(i_+(dx_>0),0,5624)];y_=smp(x_,z_);m_&=abs(y_-_a[:,2])<.4;_N.append(np.c_[x_,z_,y_,np.full(len(x_),30.)][m_])
    A=np.vstack([A]+_N);print('dvory: bodů navíc',sum(map(len,_N)))
np.savez(S+'pas2.npz',n0=np.array(l.sum()),K2=(p['K'][l]==2)&(V[l]<40),KA=p['K'][l],UA=p['U'][l],X=np.r_[X[l],A[:,0]],Z=np.r_[Z[l],A[:,1]],Y=np.r_[Y[l],A[:,2]],V=np.r_[V[l],A[:,3]])

np.save(S+'t5/vyn.npy',np.array(sorted(VY)));print('hrany hřišť: buněk po 2 m',len(VY))
np.savez(S+'t5/rov.npz',R=np.array([(j,x_,z_,a_,b_,c_) for j,(i_,r_,a_,b_,c_) in enumerate(ROV) for x_,z_ in r_]))
