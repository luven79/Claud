"""maska72.py – z hr/*.npz (0,5 m) složí masku zeleně celého města, očistí proužky u silnic a upraví mapu povrchů po 2 m.
Mimo zástavbu, na polích a u stavby D49 zůstává všechno, jak bylo. → hrM.npy (0,5 m), hrPn.npy (2 m), hrOb.npy (kde platí)"""
import numpy as np,cv2,json,glob,sys
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/'
P=np.load('hrP.npy');B2=np.load('hrB.npy');C=np.load('hrC.npy');F=np.load('hrF.npy');T=np.load('sv/u/trida3.npy',mmap_mode='r')
NY,NX=20000,22500                                            # 0,5 m; x od -7250, z od -6800
M=np.repeat(np.repeat(((P>=4)&(P<=10)).astype('u1'),4,0),4,1)[:NY,:NX]
DL=np.load('dl4.npy',mmap_mode='r');DI={tuple(q):k for k,q in enumerate(np.load('dl4_i.npy').tolist())};PAR=np.load('parr.npy',mmap_mode='r')
def spoj(g,i,j):
    """nová dlažba tam, kde dřív byla tráva, jen s důkazem na osluněném snímku; voda a pole beze změny"""
    o=np.unpackbits(np.load(f'hr/{i}_{j}.npz')['g'])[:250000].reshape(500,500);c=cv2.GaussianBlur(cv2.resize(np.array(DL[DI[i,j]]),(500,500),interpolation=cv2.INTER_AREA).astype('f4'),(0,0),1);s=c.sum(2)+1
    du=((2*c[...,1]-c[...,0]-c[...,2])/s<.04)&(s/3>74)&((c[...,0]-c[...,2])/s<.125);z=(o>0)&(g==0);q,l=cv2.connectedComponents(z.astype('u1'));n=np.maximum(np.bincount(l.ravel()),1);p=np.bincount(l.ravel(),du.ravel())/n;b=p<.5;b[0]=0;g=g.copy();g[b[l]]=1
    pa=PAR[np.ix_(np.clip(np.arange(500)//2+j*250+6800,0,9999),np.clip(np.arange(500)//2+i*250+7250,0,11249))];m=(pa==6)|(pa==7);g[m]=o[m];return g
for f in glob.glob('hr78/*.npz'):
    i,j=map(int,f[5:-4].split('_'));g=np.unpackbits(np.load(f)['g'])[:250000].reshape(500,500);g=spoj(g,i,j);a,b=j*500+13600,i*500+14500
    ya,yb,xa,xb=max(0,a),min(NY,a+500),max(0,b),min(NX,b+500)
    if ya<yb and xa<xb:M[ya:yb,xa:xb]=g[ya-a:yb-a,xa-b:xb-b]
iz=np.clip(((np.arange(NY)*.5+.25)/.4).astype(int),0,T.shape[0]-1);ix=np.clip(((np.arange(NX)*.5+10.25)/.4).astype(int),0,T.shape[1]-1)
R=np.zeros((NY,NX),'u1')
for a in range(0,NY,2000):R[a:a+2000]=T[iz[a:a+2000]][:,ix]>0
B=np.repeat(np.repeat(B2,4,0),4,1)[:NY,:NX]
# kde nová hranice platí: do 40 m od domu nebo 12 m od auta, ne u D49, ne kde už není ortofoto
near=nd.distance_transform_edt(B2==0)*2<40
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4)[:,:2]/10;q=np.ones_like(B2);q[np.clip(((A[:,1]+6800)/2).astype(int),0,4999),np.clip(((A[:,0]+7250)/2).astype(int),0,5624)]=0
near|=nd.distance_transform_edt(q)*2<12
D=np.ones_like(B2)
for r in json.loads(json.loads(open('cst.txt').read()[5:])):
    if r[3]=='D49' or r[1]=='motorway':cv2.polylines(D,[np.round((np.array(r[4]).reshape(-1,2)+[7250,6800])/2).astype(np.int32)],False,0,3)
near&=nd.distance_transform_edt(D)*2>75;near&=np.isfinite(F)
near[:4]=near[-4:]=0;near[:,:4]=near[:,-4:]=0
z0=((P>=4)&(P<=10))
# velké plochy holé hlíny a suché trávy (pole) nejsou dlažba
nf=near&z0&(F>=.5)&(B2==0);rb=C[...,0].astype('f4')-C[...,2];V=C.astype('f4').mean(2)
lb,k=nd.label(nf);s=nd.sum(nf,lb,range(k+1));wb=nd.mean(rb,lb,range(k+1));zle=np.flatnonzero((s>60)&(wb>34)|(s>1500));zle=zle[zle>0]
print('vyřazeno velkých hliněných skvrn',len(zle),int(s[zle].sum()*4),'m²');near&=~nd.binary_dilation(np.isin(lb,zle),iterations=2)
OB=np.repeat(np.repeat(near.astype('u1'),4,0),4,1)[:NY,:NX];del T
Z=np.repeat(np.repeat(z0.astype('u1'),4,0),4,1)[:NY,:NX];M=np.where(OB>0,M,Z);n0=int((M!=Z).sum())
RU=[[(-796,500),(-790.6,498),(-789,505),(-787.9,510),(-785.9,520),(-783.4,529.5),(-780.2,540),(-777.8,548.5),(-775.5,556.5),(-775.3,558.7),(-784,558.7),(-795,506)],[(-781,502.8),(-779.7,512),(-777.8,518.3),(-775.6,520.3),(-773.4,520.2),(-774.2,516.5),(-776.4,510),(-778.6,503.6)]]   # ručně: trávník v odrazu budovy, který rozpoznání minulo
for q in RU:
    w=[np.round((np.array(q)+[7250,6800])*2*16).astype(np.int32)];cv2.fillPoly(M,w,1,shift=4);cv2.fillPoly(OB,w,1,shift=4)
k7=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5));k3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
ch=[0,0]
for a in range(0,NY,2500):                                   # proužky užší než 1,25 m do 2 m od cesty: připojit k druhé straně
    y0,y1=max(0,a-20),min(NY,a+2520);m,r,o,b=M[y0:y1].copy(),R[y0:y1],OB[y0:y1],B[y0:y1];u=cv2.dilate(r,k3)&(1-r)
    t=(1-m)&(1-r)&(1-b);t2=cv2.morphologyEx(t,cv2.MORPH_OPEN,k7);d=(t&(1-t2)&u&o)>0
    e=m&(1-r)&(1-b);e2=cv2.morphologyEx(e,cv2.MORPH_OPEN,k7);f=(e&(1-e2)&(u|(cv2.dilate(b,k3)&cv2.dilate(r,np.ones((13,13),'u1'))))&o)>0
    m[d]=1;m[f]=0;ch[0]+=d.sum();ch[1]+=f.sum();y=a-y0;M[a:a+2500]=m[y:y+2500]
print('proužky u cest: dlažba→zeleň',ch[0]/4,'m², zeleň→dlažba',ch[1]/4,'m²')
# ostrůvek trávy mezi stojícími auty (pod 45 m², auto do 3 m) je jen stín nebo zakrytý asfalt
CB=np.ones((NY//2,NX//2),'u1');CB[np.clip((A[:,1]+6800).astype(int),0,NY//2-1),np.clip((A[:,0]+7250).astype(int),0,NX//2-1)]=0;dc_=cv2.distanceTransform(CB,cv2.DIST_L2,3)
ze_=((M>0)&(R==0)&(B==0)).astype('u1');q,lb,st,_=cv2.connectedComponentsWithStats(ze_,connectivity=4);mi=np.full(q,1e9);y,x=np.nonzero(ze_[::2,::2]);np.minimum.at(mi,lb[::2,::2][y,x],dc_[y,x]);bad=np.flatnonzero((st[:,4]<180)&(mi<4.2));bad=bad[bad>0]
f=np.zeros(q,bool);f[bad]=1;t=f[lb]&(OB>0);M[t]=0;print('ostrůvky mezi auty',len(bad),t.sum()/4,'m²');del lb,ze_,CB,dc_
# osamocená zpevněná skvrna v zeleni (záhon, vyschlá tráva): pod 120 m², nedotýká se cesty, domu ani auta a stará mapa ji neměla z většiny zpevněnou → zeleň
ze_=((M==0)&(R==0)&(B==0)).astype('u1');q,lb,st,_=cv2.connectedComponentsWithStats(ze_,connectivity=4);k3=np.ones((3,3),'u1')
RB=cv2.dilate(((R>0)|(B>0)).astype('u1'),k3,iterations=3)>0;f=np.zeros(q,bool);f[np.unique(lb[RB])]=1;del RB
ci=np.clip(((A[:,1]+6800)*2).astype(int),0,NY-1),np.clip(((A[:,0]+7250)*2).astype(int),0,NX-1);f[lb[ci]]=1;f[0]=1
oh=np.isin(P,(1,3,11));y,x=np.nonzero(ze_[::2,::2]);l2=lb[::2,::2][y,x];po=np.bincount(l2,oh[np.minimum(y//2,P.shape[0]-1),np.minimum(x//2,P.shape[1]-1)],q)/np.maximum(np.bincount(l2,minlength=q),1)
bad=(~f)&(st[:,4]<480)&(po<.6);t=bad[lb]&(OB>0);M[t]=1;print('osamocené skvrny',bad.sum(),t.sum()/4,'m²');del lb,ze_
# nově zpevněné flíčky hnědé barvy (sytost nad 0,165) jsou záhony a hlína, ne dlažba → zeleň; auto do 4 m je nechá
sy_=cv2.GaussianBlur(np.where(np.isfinite(rb),rb,0).astype('f4'),(3,3),0)/np.maximum(cv2.GaussianBlur(C[...,0].astype('f4'),(3,3),0),30)
hh=M[:NY//4*4,:NX//4*4].reshape(NY//4,4,NX//4,4).mean((1,3))<.5;ny_,nx_=hh.shape
ca=np.zeros((ny_,nx_),'u1');ca[np.clip(((A[:,1]+6800)/2).astype(int),0,ny_-1),np.clip(((A[:,0]+7250)/2).astype(int),0,nx_-1)]=1;ca=cv2.dilate(ca,np.ones((5,5),'u1'))>0
t=(hh&~np.isin(P[:ny_,:nx_],(1,3,11))&(sy_[:ny_,:nx_]>.165)&~ca).astype('u1');q,lb,st,_=cv2.connectedComponentsWithStats(t,connectivity=4);bad=st[:,4]<60;bad[0]=0;t=np.repeat(np.repeat(bad[lb].astype('u1'),4,0),4,1)
t=(cv2.GaussianBlur(cv2.dilate(t,np.ones((3,3),'u1')).astype('f4'),(5,5),0)>.5)&(OB[:t.shape[0],:t.shape[1]]>0)&(M[:t.shape[0],:t.shape[1]]==0);M[:t.shape[0],:t.shape[1]][t]=1;print('záhony',t.sum()/4,'m²');del t,sy_
# tenké proužky zeleně (do 3 m) přiléhající k cestě, které na ortofotu nejsou zelené → dlažba
ze_=((M>0)&(R==0)&(B==0)).astype('u1');dt=cv2.distanceTransform(ze_,cv2.DIST_L2,3);core=cv2.dilate((dt>3.2).astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));del dt
q,lb,st,_=cv2.connectedComponentsWithStats(ze_&(1-core),connectivity=4);eg=C[...,1].astype('f4')-(C[...,0].astype('f4')+C[...,2])/2
RB=cv2.dilate((R>0).astype('u1'),np.ones((3,3),'u1'),iterations=2)>0;f=np.zeros(q,bool);f[np.unique(lb[RB&(lb>0)])]=1;del RB,core
y,x=np.nonzero(lb);l2=lb[y,x];n_=np.maximum(np.bincount(l2,minlength=q),1);ev=np.nan_to_num(eg[np.minimum(y//4,eg.shape[0]-1),np.minimum(x//4,eg.shape[1]-1)]);em=np.bincount(l2,ev,q)/n_
bad=f&(em<5)&(st[:,4]<800);bad[0]=0;t=bad[lb]&(OB>0);M[t]=0;print('proužky bez zeleně',bad.sum(),t.sum()/4,'m²; ponecháno',(f&~bad).sum());del lb,ze_,y,x,l2,ev
# asfalt v hlubokém stínu domů u stojících aut: tráva má i ve stínu zelený přebytek (medián 4), asfalt ne (-0,5); vyhlazeno na 4 m
C4=np.nan_to_num(C.astype('f4'));sh=(C4.mean(2)>3)&(C4.mean(2)<48)&(C4[...,2]-C4[...,0]>18);g3=lambda q:cv2.GaussianBlur(q.astype('f4'),(0,0),2.);SH_=sh.astype('f4')
es=g3((C4[...,1]-(C4[...,0]+C4[...,2])/2)*sh)/np.maximum(g3(sh),1e-3);nc=np.zeros(sh.shape,'f4')
np.add.at(nc,(np.clip(((A[:,1]+6800)/2).astype(int),0,sh.shape[0]-1),np.clip(((A[:,0]+7250)/2).astype(int),0,sh.shape[1]-1)),1);nc=cv2.filter2D(nc,-1,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)).astype('f4'))
t=(sh&(es<2.2)&(nc>1.5)&(B[2::4,2::4][:sh.shape[0],:sh.shape[1]]==0)).astype('u1');t=cv2.morphologyEx(cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((3,3),'u1')),cv2.MORPH_OPEN,np.ones((3,3),'u1'))
t=cv2.GaussianBlur(np.repeat(np.repeat(t,4,0),4,1).astype('f4'),(9,9),0)>.5;v_=M[:t.shape[0],:t.shape[1]];t=t[:v_.shape[0],:v_.shape[1]]&(v_>0)&(OB[:t.shape[0],:t.shape[1]]>0)
lg=np.log(cv2.GaussianBlur(C.astype('f4'),(3,3),0)+6);lz_=np.nan_to_num(1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35);lz_=cv2.GaussianBlur(lz_*SH_,(0,0),2.)/np.maximum(cv2.GaussianBlur(SH_,(0,0),2.),1e-3)
t&=np.repeat(np.repeat((lz_<-1.3).astype('u1'),4,0),4,1)[:t.shape[0],:t.shape[1]]>0      # tráva ve stínu má naučenou hodnotu nad -1, asfalt pod -1,8
v_[t]=0;print('asfalt ve stínu u aut',t.sum()/4,'m²');del t,es,sh,C4,nc
# ručně ověřené dvory v hlubokém stínu (zesvětlené ortofoto, svet.py)
for r_ in ([(-6837,282),(-6840,300),(-6847,340),(-6853,380),(-6858.6,420),(-6866,460),(-6868,470),(-6852,470),(-6850,460),(-6837,380),(-6823,300),(-6820,282)],[(2318,670),(2324,673),(2346,672),(2346,706),(2334,706),(2332,698),(2328,690),(2324,682),(2320,676)]):
    cv2.fillPoly(M,[np.round((np.array(r_)+[7250,6800])*2*16).astype(np.int32)],0,shift=4)
# zelené pásy podél třídy T. Bati odečtené z narovnaného ortofota (znaceni/tb7.py)
for r_ in json.load(open('zelen75.json'))+json.load(open('zelen76.json'))+json.load(open('zelen78.json')):
    q_=[np.round((np.array(r_)+[7250,6800])*2*16).astype(np.int32)];cv2.fillPoly(M,q_,1,shift=4);cv2.fillPoly(OB,q_,1,shift=4)
# zapuštěný dvůr u haly Novesta (dřív tam stál dům)
cv2.fillPoly(M,[np.round((np.array([[-512.8,842],[-503.4,840.5],[-502.8,846.4],[-501.6,846.6],[-500.6,857],[-499.6,858.2],[-498.1,866],[-498.1,878.5],[-506.2,879.5],[-507,870],[-508.6,861.5],[-510.3,861.5],[-511.2,857],[-512.4,850]])+[7250,6800])*2*16).astype(np.int32)],0,shift=4)
# odstavené vozy na točně u sportovní haly
for x_,z_,l_ in [(-599.3,682.8,6),(-596.7,699.1,6),(-591,675.8,8.6),(-587.7,693.1,6),(-577,667.5,6),(-574.9,681.4,6),(-572.5,699,6)]:
    s_,c_=np.sin(.17),np.cos(.17);cv2.fillPoly(M,[np.round(np.array([((x_+s_*p*l_+c_*q*1.5+7250)*2*16,(z_+c_*p*l_-s_*q*1.5+6800)*2*16) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))])).astype(np.int32)],0,shift=4)
# auto na kraji parkoviště nebo ulice: když se obrys auta aspoň z pětiny dotýká zpevněné plochy, je zpevněno i pod ním (řady aut se doplní postupně)
AK=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a']).reshape(-1,4)
def obd(q,hl,hw):
    a=np.radians(q[2]);best=None
    x,z=(q[0]/10+7250)*2,(q[1]/10+6800)*2
    return x,z,a,hl*2,hw*2
nk=0;hot=np.zeros(len(AK),bool)
for ko in range(3):
    for n,q in enumerate(AK):
        if hot[n]:continue
        x,z,a,hl,hw=obd(q,2.3,1.0);i,j=int(x),int(z)
        if not(12<i<NX-12 and 12<j<NY-12) or OB[j,i]==0 or R[j,i]:hot[n]=1;continue
        w=M[j-9:j+10,i-9:i+10]
        if ko==0 and M[j-2:j+3,i-2:i+3].mean()<.2 and w.mean()<.05:hot[n]=1;continue
        yy,xx=np.mgrid[-9:10,-9:10];ux,uz=np.cos(a),np.sin(a);l=np.abs(xx*ux+yy*uz);b=np.abs(-xx*uz+yy*ux);ins=(l<=hl)&(b<=hw);rim=(l<=hl+1.6)&(b<=hw+1.6)&~ins
        hd=(w==0)|(R[j-9:j+10,i-9:i+10]>0);
        if hd[rim].mean()>=.2:
            u=ins|(rim&(l<=hl+.8)&(b<=hw+.8));nk+=int((w[u]>0).any());w[u]=0;hot[n]=1
print('aut s doplněným povrchem',nk)
# před garážemi až k cestě je zpevněno, pokud tam snímek neukazuje trávu
J=json.loads(open('ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
GB=np.zeros_like(B2)
GI=json.loads(open('gar.txt').read()[5:]);GI=set(json.loads(GI) if isinstance(GI,str) else GI);print('garáží',len(GI))
for k9,q in enumerate(J):
    if q and k9 in GI:cv2.fillPoly(GB,[np.round((np.array(q[0][0]).reshape(-1,2)+[7250,6800])/2*16).astype(np.int32)],1,shift=4)
c_=C.astype('f4')+1;eg=(2*c_[...,1]-c_[...,0]-c_[...,2])/c_.sum(2);r2=R[::4,::4]
# ve stínu a na pozemku zahrady nebo zeleně jen pruh před skutečnými vraty, nebo kde i zesvětlený stín ukazuje asfalt (naučená barva, stinz.py)
VR=np.zeros_like(B2)
for q in json.load(open('/home/user/Claud/zlin3d/zlin_zahrady.json'))['g']:cv2.line(VR,tuple(int(v) for v in np.round(((np.array(q[:2])/10+[7250,6800])/2-.5)*16)),tuple(int(v) for v in np.round(((np.array(q[2:4])/10+[7250,6800])/2-.5)*16)),1,1,shift=4)
c5=cv2.GaussianBlur(c_,(3,3),0);lg=np.log(c5+5);ls_=1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35;v5=c5.mean(2)
zp_=np.isin(np.asarray(PAR)[::2,::2],(1,3))[:5000,:5625];as_=(ls_<-1.)&(v5<60);uv=nd.distance_transform_edt(VR==0)*2<4.2
kd=np.where(v5<60,np.where(zp_,uv&(ls_<1.5)|as_&uv,(ls_<.5)|uv),(eg<.05)&(~zp_|uv|(v5>88)))
t=near&(nd.distance_transform_edt(GB==0)*2<5)&(nd.distance_transform_edt(r2==0)*2<5)&kd;print('před garážemi',(t&(f_:=M[::4,::4]>0)&(B2==0)&(r2==0)).sum()*4,'m²',GB.sum()*4)
M[np.repeat(np.repeat(t,4,0),4,1)]=0
for q in RU:cv2.fillPoly(M,[np.round((np.array(q)+[7250,6800])*2*16).astype(np.int32)],1,shift=4)
# zahrada nebo zeleň podle katastru: šedá plocha ve stínu nebo hnědá, dál od vrat a aut, je záhon či hlína; dlažba musí být na snímku vidět jako světlá a neutrální
b_=(B2>0);C5=np.where(b_[...,None],0,C.astype('f4'));w_=cv2.GaussianBlur((~b_).astype('f4'),(0,0),1.);C5=cv2.GaussianBlur(np.nan_to_num(C5),(0,0),1.)/np.maximum(w_,.15)[...,None];v5=C5.mean(2);r5=(C5[...,0]-C5[...,2])/np.maximum(C5.sum(2),1);e5=(2*C5[...,1]-C5[...,0]-C5[...,2])/np.maximum(C5.sum(2),1)
ca_=np.ones_like(B2);ca_[np.clip(((A[:,1]+6800)/2).astype(int),0,4999),np.clip(((A[:,0]+7250)/2).astype(int),0,5624)]=0;dc_=cv2.distanceTransform(ca_,cv2.DIST_L2,3)*2
zp_=np.isin(np.asarray(PAR)[::2,::2],(1,3))[:5000,:5625]
t=zp_&~b_&(nd.distance_transform_edt(VR==0)*2>4.5)&(dc_>5)&((v5<74)|((r5>.10)&(v5<92))|(e5>.035))&(r2==0)&near
t=cv2.GaussianBlur(np.repeat(np.repeat(t.astype('u1'),4,0),4,1).astype('f4'),(9,9),0)>.5;t&=(M==0)&(R==0);M[t]=1;print('stinné dvory v zahradách',t.sum()/4,'m²');del t,ca_,dc_
# r79: zpevněné plochy v hlubokém stínu domů podle barvy zesvětleného stínu (stz79.py)
n9=0
import glob as gl_
for f9 in gl_.glob('stz/*.npz'):
    i9,j9=map(int,f9[4:-4].split('_'));d9=np.unpackbits(np.load(f9)['d'])[:250000].reshape(500,500)>0;y9,x9=(j9*250+6800)*2,(i9*250+7250)*2;ya,xa,yb,xb=max(0,y9),max(0,x9),min(NY,y9+500),min(NX,x9+500)
    if yb<=ya or xb<=xa:continue
    w9=M[ya:yb,xa:xb];t9=d9[ya-y9:yb-y9,xa-x9:xb-x9]&(w9>0);n9+=t9.sum()/4;w9[t9]=0
print('dlažba a asfalt ve stínu domů',n9,'m²')
RUCT=([(-1364,960),(-1353,958),(-1345,958),(-1352.5,966),(-1352.5,979),(-1363,979)],[(3659.5,439.5),(3664,438),(3669,439),(3673.5,441.3),(3677,445),(3678.7,450),(3679,458),(3678.5,466),(3677.3,476),(3672,483),(3667,481),(3661.5,476),(3657.7,469.5),(3655.4,462.5),(3654.7,455),(3655,447),(3656.3,442.5)],[(3634.5,430.7),(3637,431),(3640,433.5),(3640.4,436),(3640,448.8),(3635.3,448.8),(3634.3,440)],[(3674.4,424),(3675.2,418.5),(3679,427),(3684,443),(3681.5,438.5),(3677.5,432.3)],[(3658.8,407.6),(3661.2,406.2),(3667,403.2),(3667.9,404.2),(3663,407.8),(3659.5,408.9)],[(3654.5,404.3),(3655,402),(3660,400.6),(3667,399.6),(3666,401.2),(3660,404)],[(3643,461.5),(3645.5,470.8),(3650,476.5),(3660,486.5),(3664,490),(3658,498),(3655,496.5),(3657,488),(3650,475),(3641.5,460.5)])
RUCT=list(RUCT)+__import__('json').load(open('/tmp/claude-0/s/296628641854/scratchpad/ruct_trat.json'))   # zelený pás mezi Vizovickou a tratí
for r_ in RUCT:cv2.fillPoly(M,[np.round((np.array(r_)+[7250,6800])*2*16).astype(np.int32)],1,shift=4)   # trávník ve stínu
ze_=(M==0).astype('u1');q,lb,st,_=cv2.connectedComponentsWithStats(ze_,connectivity=4);f=st[:,4]<14;f[0]=0;t=f[lb]&(R==0)&(OB>0);M[t]=1;print('drobné tečky v trávě',f.sum(),t.sum()/4,'m²');del lb,ze_
np.save('hrM.npy',M);np.save('hrR5.npy',R)
f=1-M.reshape(5000,4,5625,4).mean((1,3));N=P.copy();ob=near
dl=ob&z0&(f>=.5);ze=ob&~z0&(P>0)&(f<.5)
# barva nové dlažby: sousední zpevněná buňka podobné barvy, jinak podle jasu a teploty snímku
h=np.isin(P,(1,3,11));_,(iy,ixx)=nd.distance_transform_edt(~h,return_indices=True);dd=np.hypot(iy-np.arange(5000)[:,None],ixx-np.arange(5625)[None])
c=C.astype('i2');dc=np.abs(c-c[iy,ixx]).max(2);sou=(dd<7)&(dc<26);N[dl]=np.where(sou[dl],P[iy,ixx][dl],np.where((V[dl]>168)&(rb[dl]>20),3,np.where(V[dl]<115,11,1)))
g=(P>=4)&(P<=9);_,(iy,ixx)=nd.distance_transform_edt(~g,return_indices=True);N[ze]=P[iy,ixx][ze]
print('zelené→dlažba',dl.sum()*4,'m²; dlažba→zeleň',ze.sum()*4,'m²',np.bincount(N[dl],minlength=12))
# béžové skvrny v asfaltu: malá plocha třídy 2/3 (nebo 1), kterou snímek od okolí nerozezná
n=0
for cl,mx in((2,400),(3,400),(1,250),(11,250)):
    w=(N==cl)&ob;lb,k=nd.label(w);sl=nd.find_objects(lb)
    for q,o in enumerate(sl):
        o2=tuple(slice(max(0,p.start-3),p.stop+3) for p in o);t=lb[o2]==q+1;A_=t.sum()
        if A_>mx or A_<2:continue
        e=nd.binary_dilation(t,iterations=3)&~t;nn=N[o2];hard=np.isin(nn,(1,2,3,11))&e
        if hard.sum()<.55*e.sum():continue
        v,ct=np.unique(nn[hard&(nn!=cl)],return_counts=True)
        if not len(v):continue
        t9=v[ct.argmax()];ef=hard&(nn==t9)&(B2[o2]==0);tf=t&(B2[o2]==0)
        if ef.sum()<4:continue
        cc=C[o2].astype('f4')
        if tf.sum()<2 or np.abs(np.median(cc[tf],0)-np.median(cc[ef],0)).max()<(38 if cl in(1,11) and t9 in(1,11) else 15):nn[t]=t9;n+=A_
# asfalt (11), nebo dlažba a beton (1): podle barvy na slunci, vyhlazeno v okolí 10 m uvnitř souvislé plochy
h=ob&np.isin(N,(1,11))&(B2==0);sl=np.clip((V-75)/25,0,1)
a9=np.clip((19-rb)/7,-1,1)*.6+np.clip((168-V)/22,-1,1)*.6+np.where(P==11,.45,np.where(P==1,-.45,0))
wt=(h*(.12+sl)).astype('f4');g1=lambda q:cv2.GaussianBlur(q.astype('f4'),(0,0),4.5);r_=g1(a9*wt)/np.maximum(g1(wt),1e-5);pr_=N.copy();N[h&(r_>0)]=11;N[h&(r_<=0)]=1;print('asfalt/beton změněno',(pr_!=N).sum()*4,'m²; asfalt',(h&(N==11)).sum()*4,'beton',(h&(N==1)).sum()*4)
print('skvrny sjednoceny',n*4,'m²')
tr_=np.zeros(N.shape,'u1')
for r_ in RUCT:cv2.fillPoly(tr_,[np.round((np.array(r_)+[7250,6800])/2*16).astype(np.int32)],1,shift=4)
N[(tr_>0)&~((N>=4)&(N<=9))]=8
np.save('hrPn.npy',N);near=near|(cv2.dilate(tr_,np.ones((3,3),'u1'))>0);np.save('hrOb.npy',near)
