"""Jedna hladká cílová plocha pro cesty, chodníky, dvory a parkoviště (rastr 1 m): překrývající se zadání z pas2.npz se váženě sloučí, mezery se doplní
a výsledek se vyhladí (ohybová energie, vlny kratší než asi 8 m zmizí). Skutečný skok (zeď ze zdi0/zdiN, rozdíl nad .7 m) zůstává. Přepíše Y v pas2.npz a plochu parkovišť."""
import json,numpy as np,scipy.sparse as sp,time,sys
from scipy import ndimage as nd
from scipy.sparse.linalg import cg
from multiprocessing import Pool
S='/tmp/claude-0/s/296628641854/scratchpad/';X0,Z0=-7260,-6800;NX,NZ=11270,10010;LA=2.6
q=np.load(S+'pas2.npz');p={k:q[k] for k in q.files};X,Z,Y,V=p['X'],p['Z'],p['Y'].astype('f8'),p['V'];n0=int(p['n0']);N=len(X)
KA,UA=p['KA'],p['UA'].astype(bool);w=np.empty(N,'f4');w[:n0]=np.where(UA,np.array([4,4,8,8,12.])[KA],.4)*np.clip(V[:n0]/np.array([80,45,30,20,30.])[KA],.15,1);c=V[n0:];w[n0:]=np.where(c==40,300.,np.where(c==45,2.,.8))
G0=np.load(S+'t5/G0.npy',mmap_mode='r')
ci=np.floor(X-X0).astype(int);cj=np.floor(Z-Z0).astype(int);ok=(ci>1)&(ci<NX-2)&(cj>1)&(cj<NZ-2)
D=json.load(open(S+'t5/zdi0.json'));WL=[(l[0],l[1]) for l in D['w']]+[(l[0],.7) for l in json.load(open(S+'t5/zdiN.json'))]
zed=np.zeros((NZ,NX),bool)
for l,f in WL:
    a=np.array(l,float).reshape(-1,2);t=np.diff(a,axis=0);L=np.hypot(*t.T)
    for k in range(len(t)):
        if L[k]<.05:continue
        u=t[k]/L[k];s=np.arange(0,L[k]+.3,.3)[:,None]
        for o in(f,):r=a[k]+u*s+np.array([-u[1],u[0]])*o;zed[np.clip((r[:,1]-Z0).astype(int),0,NZ-1),np.clip((r[:,0]-X0).astype(int),0,NX-1)]=1
# příčné řezy cest po metru: levý a pravý okraj ve stejné výšce (nejvýš 1,2 %), kromě míst, kde cesta leží uvnitř širší ulice
KT=float(__import__('os').environ.get('KT','25'))
from PIL import Image,ImageDraw
def rezy():
    R=json.loads(json.loads(open(S+'rds2.txt').read()[5:]))[0];ms=[]
    for q in(1,2):
        I=Image.new('1',(NX,NZ));d=ImageDraw.Draw(I)
        for c,wd,l in R:
            if c!=3 and c>=q and len(l)>3:d.line([(l[k]-X0,l[k+1]-Z0) for k in range(0,len(l),2)],fill=1,width=max(1,int(round((wd or 4)))))
        ms.append(np.asarray(I))
    out=[]
    for c,wd,l in R:
        if c in(3,4) or len(l)<4:continue
        a=np.array(l,float).reshape(-1,2);t=np.diff(a,axis=0);L=np.hypot(*t.T);e=max(.85,(wd or 2)/2-.15)
        for k in range(len(t)):
            if L[k]<.4:continue
            u=t[k]/L[k];s=np.arange(.5,L[k],1.)[:,None];p=a[k]+u*s;n=np.array([-u[1],u[0]])
            j=np.clip((p[:,1]-Z0).astype(int),0,NZ-1);i=np.clip((p[:,0]-X0).astype(int),0,NX-1);ok_=~ms[min(c,1)][j,i] if c<2 else np.ones(len(p),bool);p=p[ok_]
            if len(p):out.append(np.c_[p+n*e,p-n*e,np.full(len(p),2*e)])
    q=np.vstack(out);return q[(q[:,:4:2].min(1)>X0+3)&(q[:,:4:2].max(1)<X0+NX-3)&(q[:,1:4:2].min(1)>Z0+3)&(q[:,1:4:2].max(1)<Z0+NZ-3)]
RZ=rezy() if KT else np.zeros((0,5))
if len(RZ):
    _g=np.array(G0);G1_=lambda q:nd.map_coordinates(_g,[(q[:,1]+6800)/2-.5,(q[:,0]+7250)/2-.5],order=1,mode='nearest').astype('f8');RT=np.clip((G1_(RZ[:,:2])-G1_(RZ[:,2:4]))/RZ[:,4],-.012,.012)*RZ[:,4]
    # stojící auta: pod koly rovina, napříč nejvýš 3 %, podélně 8 %
    AU=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);AU=AU[(AU[:,0]>-72000)&(AU[:,0]<39800)&(AU[:,1]>-67700)&(AU[:,1]<31700)];_c,_s=np.cos(AU[:,2]*np.pi/180),np.sin(AU[:,2]*np.pi/180);W4=[np.c_[AU[:,0]/10+_c*u-_s*v,AU[:,1]/10+_s*u+_c*v] for u,v in((1.6,.8),(1.6,-.8),(-1.6,-.8),(-1.6,.8))]
    for a_,b_,m_ in((0,1,.03),(3,2,.03),(0,3,.08),(1,2,.08)):
        d_=float(np.hypot(*(W4[a_][0]-W4[b_][0])));RZ=np.vstack([RZ,np.c_[W4[a_],W4[b_],np.full(len(AU),d_)]]);RT=np.r_[RT,np.clip((G1_(W4[a_])-G1_(W4[b_]))/d_,-m_,m_)*d_]
    del _g
B=1000;PR=30
def kus(a):
    j0,i0=a;j1,i1=min(NZ,j0+B),min(NX,i0+B);J0,I0,J1,I1=max(0,j0-PR),max(0,i0-PR),min(NZ,j1+PR),min(NX,i1+PR);m=np.flatnonzero(ok&(ci>=I0)&(ci<I1)&(cj>=J0)&(cj<J1))
    if not len(m):return None
    h,b=J1-J0,I1-I0;n=(cj[m]-J0)*b+ci[m]-I0;y=Y[m];ww=w[m].astype('f8')
    g=nd.map_coordinates(np.asarray(G0[J0//2:(J1+3)//2,max(0,(I0-10)//2):(I1-6)//2],'f8'),[(Z[m]+6800)/2-.5-J0//2,(X[m]+7250)/2-.5-max(0,(I0-10)//2)],order=1,mode='nearest')
    mn=np.full(h*b,9e9);np.minimum.at(mn,n,y);mx=np.full(h*b,-9e9);np.maximum.at(mx,n,y);sp_=(mx-mn)[n]>.7
    if sp_.any():   # dvě úrovně v jedné buňce: platí ta blíž laseru
        e=np.where(sp_,abs(y-g),0);me=np.full(h*b,9e9);np.minimum.at(me,n[sp_],e[sp_]);o=np.flatnonzero(sp_);o=o[np.argsort(-e[o])];yb=np.zeros(h*b);yb[n[o]]=y[o];ww=np.where(sp_&(abs(y-yb[n])>.35),0,ww)
    W=np.bincount(n,ww,h*b).reshape(h,b);A=np.bincount(n,ww*y,h*b).reshape(h,b)/np.maximum(W,1e-9);M0=W>0
    M=nd.binary_closing(np.pad(M0,3),np.ones((3,3)),iterations=2)[3:-3,3:-3]|M0;zz=zed[J0:J1,I0:I1];M&=~(zz&~M0);id_=np.full(h*b,-1);f=np.flatnonzero(M.ravel());id_[f]=np.arange(len(f));Q=id_.reshape(h,b);nf=len(f)
    if nf<9:return None
    w0=np.minimum(W.ravel()[f],60.)**.5*1.;w0=np.minimum(W.ravel()[f]/3.,20.);d0=A.ravel()[f];vyp=w0==0
    if vyp.any():r=nd.distance_transform_edt(~M0,return_distances=False,return_indices=True);d0=np.where(vyp,A[r[0],r[1]].ravel()[f],d0)
    R=[];zf=zz.ravel()[f]
    for (dj,di),k in(((0,1),1.),((1,0),1.),((1,1),.35),((1,-1),.35)):
        s_=lambda k_:Q[max(0,k_*dj):h-(2-k_)*dj or None,(k_*di if di>=0 else (2-k_)):(b-(2-k_)*di if di>=0 else b-k_) or None]
        P0,P1,P2=s_(0),s_(1),s_(2);g_=(P0>=0)&(P1>=0)&(P2>=0);P0,P1,P2=P0[g_],P1[g_],P2[g_];g_=~(zf[P0]|zf[P1]|zf[P2]);R.append((P0[g_],P1[g_],P2[g_],np.full(g_.sum(),k*LA)))
    a0,a1,a2,k0=[np.concatenate(v) for v in zip(*R)];e=np.arange(len(a0));O=sp.csr_matrix((np.r_[np.ones(len(e)),-2*np.ones(len(e)),np.ones(len(e))],(np.r_[e,e,e],np.r_[a0,a1,a2])),(len(e),nf))
    y_=d0.copy();wd=w0.copy();Kt=None
    if len(RZ):
        q=RZ;s=np.flatnonzero((q[:,:4:2].min(1)>X0+I0+1)&(q[:,:4:2].max(1)<X0+I1-2)&(q[:,1:4:2].min(1)>Z0+J0+1)&(q[:,1:4:2].max(1)<Z0+J1-2))
        if len(s):
            q=RZ[s];rr,cc,vv=[],[],[];pl=np.ones(len(s),bool)
            for o_,sg in((0,1.),(2,-1.)):
                x_=q[:,o_]-X0-.5-I0;z_=q[:,o_+1]-Z0-.5-J0;i_=np.floor(x_).astype(int);j_=np.floor(z_).astype(int);u_,v_=x_-i_,z_-j_
                for a_,b_,k_ in((0,0,(1-u_)*(1-v_)),(0,1,u_*(1-v_)),(1,0,(1-u_)*v_),(1,1,u_*v_)):t_=Q[j_+a_,i_+b_];pl&=(t_>=0);pl&=~zz[j_+a_,i_+b_];rr.append(np.arange(len(s)));cc.append(t_);vv.append(sg*k_)
            rr,cc,vv=map(np.concatenate,(rr,cc,vv));g_=pl[rr]
            if g_.any():Kt=sp.csr_matrix((vv[g_],(rr[g_],cc[g_])),(len(s),nf));tt=np.where(pl,RT[s],0)
    for it in range(3):
        d2=abs(O@y_);k1=k0/(1+(d2/(.6 if it==0 else .3))**4);H=(O.T@sp.diags(k1)@O+sp.diags(wd+1e-4)).tocsr();rh=(wd+1e-4)*d0
        if Kt is not None:
            kv=KT/(1+(abs(Kt@y_-tt)/.35)**4);H=(H+Kt.T@sp.diags(kv)@Kt).tocsr();rh=rh+Kt.T@(kv*tt)
        dg=H.diagonal();y_,_=cg(H,rh,x0=y_,rtol=1e-6,maxiter=250,M=sp.diags(1/dg))
    F=np.full((h,b),np.nan,'f4');F.ravel()[f]=y_;return j0,i0,F[j0-J0:j0-J0+(j1-j0),i0-I0:i0-I0+(i1-i0)]
if __name__=='__main__':
    t0=time.time();F=np.full((NZ,NX),np.nan,'f4')
    with Pool(4) as po:
        for r in po.imap_unordered(kus,[(j,i) for j in range(0,NZ,B) for i in range(0,NX,B)]):
            if r:F[r[0]:r[0]+r[2].shape[0],r[1]:r[1]+r[2].shape[1]]=r[2]
    print('sloučená plocha: buněk',int((~np.isnan(F)).sum()),round(time.time()-t0),'s')
    M=~np.isnan(F);x,z=X-X0-.5,Z-Z0-.5;i=np.clip(np.floor(x).astype(int),0,NX-2);j=np.clip(np.floor(z).astype(int),0,NZ-2);u,v=x-i,z-j;s=np.zeros(N);t=np.zeros(N);lo=np.full(N,9e9);hi=-lo
    for dj,di,k in((0,0,(1-u)*(1-v)),(0,1,u*(1-v)),(1,0,(1-u)*v),(1,1,u*v)):f=F[j+dj,i+di];g=~np.isnan(f);s+=np.where(g,f,0)*k;t+=k*g;lo=np.where(g,np.minimum(lo,f),lo);hi=np.where(g,np.maximum(hi,f),hi)
    c_=F[np.clip(cj,0,NZ-1),np.clip(ci,0,NX-1)];Yn=np.where((t>.4)&(hi-lo<.45),s/np.maximum(t,1e-6),c_);g=ok&~np.isnan(Yn);d=np.where(g,Yn-Y,0);hr=np.r_[np.zeros(n0,bool),V[n0:]==40];zr=(abs(d)>.7)&~hr
    print('změna zadání: >3 cm %.3f, >10 cm %.3f, >30 cm %.3f, vyřazeno (druhá úroveň) %d'%(*((abs(d)>k).mean() for k in(.03,.1,.3)),zr.sum()))
    Y=np.where(hr|~g,Y,Yn);p['Y']=Y;k=~zr;p['n0']=np.array(k[:n0].sum());
    for c in('K2','KA','UA'):p[c]=p[c][k[:n0]]
    for c in'XZYV':p[c]=p[c][k]
    np.savez(S+'pas2.npz',**p);np.save(S+'t5/F.npy',F)
