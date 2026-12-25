"""Krajnice: tráva a zpevněno hned vedle silnic a chodníků z ortofota 0,5 m, kde se vozovka a chodník do průměru nepočítají.
Pod cestami se povrch protáhne z nejbližší krajnice, aby u obrubníku nebyly fleky. python3 -I verge.py mesto|zapad [zapis]"""
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';R='/home/user/Claud/zlin3d/';zap=sys.argv[1]=='zapad'
M=S+'mal/' if zap else S;I=(-3,-2,-1) if zap else range(6);X0=-7250 if zap else -3500;nx=len(I)*625
D=json.load(open(R+'zlin.json'));rg=lambda f:[[v/10 for v in o[0]] for o in json.load(open(R+f+'.json'))['n']]
NS={};exec(open(S+'chst0.py').read(),NS);dsm=NS['dsm'];GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,NS['G']])
B=[b[4][0] for b in D['b']]+rg('zlin_domy')+rg('zlin_doplnky')+rg('zlin_zapad')
C=[a for a in json.loads(json.loads(open(S+'cst.txt').read()[5:])) if a[1]!='rail' and not a[6]]
C=[(a[1],(a[2] or 2),a[4]) for a in C]
F0=Image.open(S+('zaloha61/zpovrch_verge0.png' if zap else 'zaloha61/povrch_verge0.png'));F=np.array(F0)
G=np.zeros((5000,nx),'f4');W=G.copy();RD=G.copy();BL=G.copy();LT=G.copy()
MU,SD,WT=(np.array(v,'f4') for v in json.load(open(S+'stmu.json')))
for n,i in enumerate(I):
    for j in range(8):
        O=np.asarray(Image.open(M+f'ort/{i}_{j}.jpg').convert('RGB')).astype('f4');O0=O;O5=nd.uniform_filter(O,(5,5,1));x0,z0=X0+n*1250,-6800+j*1250
        im=Image.new('L',(5000,5000));d=ImageDraw.Draw(im)
        for c,w,r in C:
            x=r[::2];z=r[1::2]
            if max(x)<x0-9 or min(x)>x0+1259 or max(z)<z0-9 or min(z)>z0+1259:continue
            d.line([((a-x0)*4,(b-z0)*4) for a,b in zip(x,z)],fill=1,width=max(2,round((w+.5)*4)),joint='curve')
        rd=np.asarray(im).reshape(2500,2,2500,2).mean((1,3))
        im=Image.new('L',(2500,2500));d=ImageDraw.Draw(im)
        for r in B:
            x=r[::2];z=r[1::2]
            if max(x)<x0-9 or min(x)>x0+1259 or max(z)<z0-9 or min(z)>z0+1259:continue
            d.polygon([((a-x0)*2,(b-z0)*2) for a,b in zip(x,z)],fill=1)
        b=np.asarray(im)>0;bb=nd.binary_dilation(b,iterations=2)|np.roll(nd.binary_dilation(b,iterations=1),(1,2),(0,1))
        r,g,bl=O[...,0],O[...,1],O[...,2];s=r+g+bl;e=(2*g-r-bl)/(s+12);dark=s<170
        gr=(e>.024).astype('f4');q=np.maximum(O5.sum(2),1);v=np.sqrt(np.maximum(nd.uniform_filter(O0.sum(2)**2,5)-nd.uniform_filter(O0.sum(2),5)**2,0))
        Q=(np.stack([(O5[...,1]-O5[...,2])/q,(O5[...,1]-O5[...,0])/q,(O5[...,0]-O5[...,2])/q,q/170,v/q],-1)-MU)/SD;pr=1/(1+np.exp(-(Q@WT[:5]+(Q*Q)@WT[5:10]+WT[10])))
        gr=np.where(dark,pr,gr).astype('f4');u=np.arange(1250)+.5;ax,az=np.meshgrid(x0+u,z0+u);vy=np.nan_to_num(np.asarray(dsm(ax.ravel(),az.ravel()),float).reshape(1250,1250)-GW[np.clip(((az+6800)/2).astype(int),0,4999),np.clip(((ax+7250)/2).astype(int),0,GW.shape[1]-1)]);kor=np.repeat(np.repeat(vy>1.6,2,0),2,1)   # koruny stromů: co je pod nimi, na ortofotu vidět není
        ok=((~bb)&(rd<.3)&~kor)*np.where(dark,.8*abs(2*pr-1),1.).astype('f4')
        c=lambda a:a.astype('f4').reshape(625,4,625,4).mean((1,3))
        t=(slice(j*625,(j+1)*625),slice(n*625,(n+1)*625));G[t]=c(gr*ok);W[t]=c(ok);RD[t]=c(rd);BL[t]=c(b);LT[t]=c(ok*(s>250))
f=np.full(G.shape,np.nan,'f4');dn=np.zeros(G.shape,bool)
for q in(.35,.6,.9):
    w=nd.gaussian_filter(W,q,truncate=3);m=~dn&(w>(.2 if q<.8 else .12));f[m]=(nd.gaussian_filter(G,q,truncate=3)/np.maximum(w,1e-6))[m];dn|=m
kr=nd.distance_transform_edt(RD<.15)*2<=7;krd=RD>.5     # krajnice do 7 m; buňky pod cestou
im=Image.new('L',(nx,5000));d=ImageDraw.Draw(im)
for cl,r,*_ in D['g']+(json.load(open(R+'zlin_zapad.json'))['g'] if zap else []):
    if cl in('pitch','playground','cemetery'):d.polygon([((r[0][q]-X0)/2,(r[0][q+1]+6800)/2) for q in range(0,len(r[0]),2)],fill=1,outline=1)
for a in json.loads(json.loads(open(S+'auts60.txt').read()[5:]))['k']:   # parkoviště nechat
    p=a[1]
    if len(p)>5:d.polygon([((p[k]-X0)/2,(p[k+1]+6800)/2) for k in range(0,len(p),2)],fill=1,outline=1)
nec=np.asarray(im)>0;z=kr&~nec&(BL<.3)&dn&~krd;N=F.copy()
near=nd.distance_transform_edt((F<4)|(F==10),return_distances=False,return_indices=True);zel=F[near[0],near[1]]   # nejbližší druh trávy (bez lesa)
a=z&(F<4)&(f>.5);N[a]=zel[a]
nz=nd.distance_transform_edt(F>=4,return_distances=False,return_indices=True)
b=z&(F>=4)&(f<.16)&(LT>.25)
l,n=nd.label(b,structure=np.ones((3,3)));s=np.bincount(l.ravel(),minlength=n+1);b&=(s>=4)[l];N[b]=np.where(F[nz[0],nz[1]]==2,1,F[nz[0],nz[1]])[b]
# zpevněné fleky v krajnici (do 160 m2) bez jasného dokladu na ortofotu jsou tráva
l,n=nd.label((N<4)&~krd&(BL<.3)&~nec);sz=np.bincount(l.ravel(),minlength=n+1);ff=np.where(dn,np.nan_to_num(f),.5);mf=nd.mean(ff,l,range(n+1));lt=nd.mean(LT,l,range(n+1));kk=nd.mean(kr.astype('f4'),l,range(n+1));dr=(sz<40)&((np.nan_to_num(mf)>.22)|((sz<14)&(np.nan_to_num(lt)<.3)))&(np.nan_to_num(kk)>.6);dr[0]=False;N[dr[l]]=zel[dr[l]];print('fleky pryč',int(dr.sum()),'m2',int(sz[dr].sum()*4))
# pod cestou: hodnota nejbližší buňky mimo cestu
u=(RD>.45)&~nec;q=nd.distance_transform_edt(u,return_distances=False,return_indices=True);P=N[q[0],q[1]];P=np.where(P==10,zel[q[0],q[1]],P);N[u]=P[u]
# drobné ostrůvky (do 3 buněk) v krajnici srovnat s okolím
for t in((N<4),(N>=4)):
    l,n=nd.label(t);s=np.bincount(l.ravel(),minlength=n+1);k=(s<4)[l]&t&kr&~nec;o=nd.distance_transform_edt(t,return_distances=False,return_indices=True);V=N[o[0],o[1]];N[k]=np.where(V==10,5,V)[k]
print('krajnice: na trávu m2',int(a.sum()*4),'na zpevněno m2',int(b.sum()*4),'pod cestou',int(u.sum()*4),'změněno ha',round((N!=F).sum()*4/1e4,1))
o=Image.fromarray(N,'P');o.putpalette(F0.getpalette());o.save(S+('verge_z.png' if zap else 'verge_m.png'),optimize=True,bits=4)
if 'zapis' in sys.argv:o.save(R+('zlin_zapad_povrch.png' if zap else 'zlin_povrch.png'),optimize=True,bits=4)
