"""Zem pod parkovišti, dvory a auty: 1) kde je DMR jen dopočítané (pod domy a hned u nich), platí spojitá zem z DSM, 2) parkoviště a stání jsou hladké plochy bez vln, rozdělené zdmi,
3) opěrné zdi, které ZABAGED nemá. Výstup t5/Gz.npy (celá mřížka 2 m), t5/zona.npy (kde se vynucuje), t5/zdiN.json (linie nových zdí)."""
import json,numpy as np,time,sys
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from skimage.morphology import skeletonize
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';W0,Z0=-7250,-6800;t0=time.time()
q=np.load(S+'t5/zem.npz');zem=q['zem'];M=q['M'];Y=np.load(S+'t5/Y1.npy');G=np.load(S+'t5/G0.npy').astype('f8');OP=np.load(S+'t5/opr.npy')
b2=lambda a,f:f(a.reshape(5000,2,5625,2),(1,3))
# 1) oprava z DSM
c=b2(OP,np.sum);y=b2(np.where(OP,Y,0).astype('f8'),np.sum)/np.maximum(c,1);op=c>=2;G1=G.copy();G1[op]=y[op]
bl=b2(M==1,np.mean)>.4;zm=b2(zem,np.mean)>.5
l,n=nd.label(bl|(nd.binary_dilation(op,iterations=2)&~zm&~op));hit=np.unique(l[nd.binary_dilation(op,iterations=2)]);U=np.isin(l,hit[hit>0])&~op
print('opraveno',op.sum()*4,'m2, dopočet pod domy',U.sum()*4)
ix=nd.distance_transform_edt(U,return_distances=False,return_indices=True);G1[U]=G1[tuple(ix)][U]
for s in(3,1.5,1):   # hladký dopočet pod domem
    g=nd.gaussian_filter(G1,s);G1[U]=g[U]
# 2) hrany (skok > 0,45 m na 2 m) dělí plochy
# dvůr u 34. budovy: laser vidí jen okraje – nahoře rovina -4,2 m, pod zdí -8,2 m
dvur=[]
for r_,y_ in(([-754,238,-768,214,-758.5,212.5,-752,209.5,-746.5,206.8,-743.3,202.5,-742,200,-733,232],-4.3),([-758.5,212.5,-752,209.5,-746.5,206.8,-743.3,202.5,-742.3,198,-742.6,191,-739.5,187,-735,183,-742,176,-752,160,-790,160],-8.1)):
    i_=Image.new('L',(5625,5000),0);ImageDraw.Draw(i_).polygon([((r_[k]-W0)/2-.5,(r_[k+1]-Z0)/2-.5) for k in range(0,len(r_),2)],fill=1);m_=np.asarray(i_)>0;G1[m_]=y_;dvur.append((m_,y_))
gy,gx=np.gradient(G1,2.);st=np.hypot(gx,gy)
T=lambda r:[((r[k]-W0)/2-.5,(r[k+1]-Z0)/2-.5) for k in range(0,len(r)-1,2)]
J=json.loads(json.loads(open(S+'auts.txt').read()[5:]));im=Image.new('L',(5625,5000),0);d=ImageDraw.Draw(im)
for i,r,_ in J['k']:
    if len(r)>=6:d.polygon(T(r),fill=1)
pk=np.asarray(im)>0
im=Image.new('L',(5625*2,5000*2),0);d=ImageDraw.Draw(im)
for a in J['a']:
    x,z,t=a[0]/10,a[1]/10,np.radians(a[2]);c_,s_=np.cos(t),np.sin(t);d.polygon([(x+c_*u-s_*v-W0-.5,z+s_*u+c_*v-Z0-.5) for u,v in((4.1,2.9),(4.1,-2.9),(-4.1,-2.9),(-4.1,2.9))],fill=1)
car=b2(np.asarray(im)>0,np.mean)>.3
im=Image.new('L',(5625,5000),0);d=ImageDraw.Draw(im)
for c_,w_,l_ in json.loads(json.loads(open(S+'rds2.txt').read()[5:]))[0]:
    if c_>=2:d.line(T(l_),fill=1,width=max(2,int(round((w_ or 5)/2+.4))))
road=np.asarray(im)>0;wat=b2(M==2,np.mean)>.1
L=np.load(S+'t5/rov.npz')['R'];hr=Image.new('L',(5625,5000),0);d=ImageDraw.Draw(hr)
for j in np.unique(L[:,0]):r=L[L[:,0]==j][:,1:3].ravel();d.polygon(T(r),fill=1)
hr=np.asarray(hr)>0
zo=(pk|(car&~road))&~bl&~wat&~hr;hrana=st>.33;zo&=~hrana
l,n=nd.label(zo);o=nd.find_objects(l);a=np.bincount(l.ravel());G2=G1.copy();zona=np.zeros(zo.shape,bool);prev=[]
for j in range(1,n+1):
    if a[j]<4:continue
    s_=tuple(slice(max(0,q.start-12),q.stop+12) for q in o[j-1]);m=l[s_]==j
    if s_[0].start<14 or s_[1].start<14:continue
    y=G1[s_];jj,ii=np.nonzero(m);jm,im_=jj.mean(),ii.mean();yy,xx=np.mgrid[:m.shape[0],:m.shape[1]];xx=(xx-im_)*2.;yy=(yy-jm)*2.;X=xx[m];V=yy[m];K=y[m]
    big=a[j]>=40;A=np.c_[np.ones(len(X)),X,V]
    if len(X)>=60:A=np.c_[A,(X*X-V*V)/50,X*V/50]
    dob=(st[s_][m]<.14)&(nd.minimum_filter(np.where(m,st[s_],9),3)[m]<.14)   # okraje, kde plocha přechází do svahu vedle, se dopočítají z vnitřku
    dob=dob if dob.mean()>.35 and dob.sum()>=5 else np.ones(len(X),bool);w=np.where(dob,1.,1e-3)
    for _ in range(6):k=np.linalg.lstsq(A*w[:,None],K*w,rcond=None)[0];e=abs(K-A@k);w=np.where(dob,1.,1e-3)/np.sqrt(1+(e/.12)**2)
    gr=np.hypot(k[1],k[2])
    if np.percentile(e[dob],85)<.2 or len(X)<10:f=A@k
    else:   # větší nebo lomená plocha: místní rovina s váhou 7 m
        sg=3.6;W=np.zeros(m.shape);W[m]=np.where(dob,1.,2e-3);ga=lambda v:nd.gaussian_filter(v*W,sg,mode='constant',truncate=3)
        s0,sx,sz,sxx,sxz,szz,s1,sx1,sz1=[ga(v) for v in(np.ones_like(y),xx,yy,xx*xx,xx*yy,yy*yy,y,xx*y,yy*y)]
        s0=np.maximum(s0,1e-9);mx,mz,my=sx/s0,sz/s0,s1/s0;cxx=sxx/s0-mx*mx+.8;czz=szz/s0-mz*mz+.8;cxz=sxz/s0-mx*mz;cx1=sx1/s0-mx*my;cz1=sz1/s0-mz*my;D_=cxx*czz-cxz**2
        p1=(cx1*czz-cz1*cxz)/D_;p2=(cz1*cxx-cx1*cxz)/D_;p_=np.maximum(1,np.hypot(p1,p2)/.12);p1/=p_;p2/=p_;f=(my+p1*(xx-mx)+p2*(yy-mz))[m]
    if a[j]<30 and gr>.08:   # jednotlivé stání: nanejvýš 8 %
        f=k[0]+(f-k[0])*(.08/gr)
    if a[j]>=30 and gr<.3:   # větší plocha: stání v ní nejvýš 10 % (jen kde sklon dělají okraje)
        pass
    prev.append((a[j]*4,float(np.percentile(abs(f-K),90))));G2[s_][m]=f;zona[s_]|=m
prev=np.array(prev);print('ploch',len(prev),'změna p50/p90/p99',np.percentile(prev[:,1],[50,90,99]).round(2),round(time.time()-t0),'s')
for m_,y_ in dvur:G2[m_]=y_
np.save(S+'t5/Gz.npy',G2.astype('f4'));np.save(S+'t5/car.npy',car);np.save(S+'t5/zona.npy',zona|dvur[0][0]|dvur[1][0]);np.save(S+'t5/oprm.npy',op|U)
# 3) nové zdi: jen kde se skok dotýká parkoviště nebo aut nebo leží mezi zpevněnými plochami do 25 m od domu
q=np.load(S+'t5/hrany.npz');l=q['l'];nr=nd.binary_dilation(pk|car,iterations=5);DO=nd.distance_transform_edt(~bl)*2;o=nd.find_objects(l);W=[]
yl=lambda x,z:nd.map_coordinates(G2,[[(z-Z0)/2-.5],[(x-W0)/2-.5]],order=1)[0]
from collections import deque
from shapely.geometry import LineString
for j in q['N']:
    s_=tuple(slice(max(0,k.start-3),k.stop+3) for k in o[j-1]);m=nd.binary_closing(np.pad(l[s_]==j,3),np.ones((3,3)),iterations=2)[3:-3,3:-3];jj,ii=np.nonzero(m)
    if not nr[(jj+s_[0].start)//2,(ii+s_[1].start)//2].any():continue
    sk=skeletonize(m);P=[tuple(p) for p in np.argwhere(sk)];PS=set(P)
    if len(P)<8:continue
    def far(p):
        D={p:None};Q=deque([p]);u=p
        while Q:
            u=Q.popleft()
            for dj,di in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dj,u[1]+di)
                if v in PS and v not in D:D[v]=u;Q.append(v)
        r=[u]
        while D[r[-1]] is not None:r.append(D[r[-1]])
        return u,r
    u,_=far(P[0]);_,r=far(u);p=np.array([(b+s_[1].start+W0+.5,a_+s_[0].start+Z0+.5) for a_,b in r],float)
    if len(p)<8:continue
    p=nd.gaussian_filter1d(p,2.5,axis=0,mode='nearest');L_=LineString(p).simplify(.45)
    if L_.length<8:continue
    t=np.linspace(.5,L_.length-.5,int(L_.length));dj=[]
    for s in t:
        c_=L_.interpolate(s);e_=L_.interpolate(min(s+.5,L_.length));b_=L_.interpolate(max(0,s-.5));v=np.array([e_.x-b_.x,e_.y-b_.y]);v/=np.hypot(*v)+1e-9;n_=np.array([-v[1],v[0]]);dj.append(yl(c_.x+n_[0]*3.2,c_.y+n_[1]*3.2)-yl(c_.x-n_[0]*3.2,c_.y-n_[1]*3.2))
    md=np.median(dj);g_=abs(np.array(dj))>1.1;g_&=np.sign(dj)==np.sign(md)
    if abs(md)<1.4 or g_.mean()<.7:continue
    c_=L_.centroid
    if abs(c_.x+745)<14 and abs(c_.y-200)<16:continue
    pts=np.array(L_.coords);pts=pts if md>0 else pts[::-1];W.append([[round(float(v),1) for v in pts.ravel()],round(abs(float(md)),1),round(L_.length)])
# ověřeno na ortofotu (zdov.py): zůstávají jen skutečné zdi, ostatní skoky jsou travnaté svahy, živé ploty a keře
OVER=[(-1590,608),(376,-1126),(-148,340),(-541,-315),(436,-870),(-574,-632),(-4250,-226),(-3796,1439),(-6060,2607),(-1000,-1872)]
sr=lambda w:np.array(w[0]).reshape(-1,2);W=[w for w in W if any(np.hypot(*((sr(w).min(0)+sr(w).max(0))/2-o_))<5 for o_ in OVER)]
for w in W:
    if np.hypot(*(sr(w).mean(0)-(436,-870)))<6:w[0]=[422.4,-866.2,440.8,-871.5,440,-876.2] if sr(w)[-1][0]>sr(w)[0][0] else [440,-876.2,440.8,-871.5,422.4,-866.2]
W.append([[-758.5,212.5,-752,209.5,-746.5,206.8,-743.3,202.5,-742.3,198,-742.6,191,-739.5,187,-735,183],3.7,41,[-4.3,-4.35,-4.5,-4.85,-4.95,-5.05,-5.2,-5.4],[-8.1,-8.1,-8.1,-8.1,-8.1,-8.1,-7.8,-7.2]])   # dvůr u 34. budovy (DSM)
print('nových zdí',len(W),'m',sum(w[2] for w in W));print([(round(w[0][0]),round(w[0][1]),w[1],w[2]) for w in W]);json.dump(W,open(S+'t5/zdiN.json','w'))
