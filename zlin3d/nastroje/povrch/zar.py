"""Zahrady a trávníky mezi domy: zeleň v 0,5 m z ortofota (i ve stínu) → místa vedená jako zpevněná, která jsou ve skutečnosti zelená.
python3 -I zar.py mesto|zapad [zapis]"""
import numpy as np,json,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';R='/home/user/Claud/zlin3d/';zap=sys.argv[1]=='zapad'
M=S+'mal/' if zap else S;I=(-3,-2,-1) if zap else range(6);X0=-7250 if zap else -3500;nx=len(I)*625
D=json.load(open(R+'zlin.json'));rg=lambda f:[[v/10 for v in o[0]] for o in json.load(open(R+f+'.json'))['n']]
B=[b[4][0] for b in D['b']]+rg('zlin_domy')+rg('zlin_doplnky')+rg('zlin_zapad')
C=json.load(open(S+'cesty.json'));FN=R+('zlin_zapad_povrch.png' if zap else 'zlin_povrch.png');F0=Image.open(S+('zz_povrch0.png' if zap else 'zm_povrch0.png'));F=np.array(F0)
G=np.zeros((5000,nx),'f4');P=np.zeros((5000,nx),'f4');W=np.zeros((5000,nx),'f4');RD=np.zeros((5000,nx),bool);BL=np.zeros((5000,nx),'f4');RB=np.zeros((5000,nx),'f4');SS=np.zeros((5000,nx),'f4')
MU,SD,WT=(np.array(v,'f4') for v in json.load(open(S+'stmu.json')))
for n,i in enumerate(I):
    for j in range(8):
        O=np.asarray(Image.open(M+f'ort/{i}_{j}.jpg').convert('RGB')).astype('f4');O0=O;O5=nd.uniform_filter(O,(5,5,1));O=nd.uniform_filter(O,(3,3,1));x0,z0=X0+n*1250,-6800+j*1250
        def ras(L,w=None):
            im=Image.new('L',(2500,2500));d=ImageDraw.Draw(im)
            for q in L:
                r=q[3] if w else q;x=r[::2];z=r[1::2]
                if max(x)<x0-9 or min(x)>x0+1259 or max(z)<z0-9 or min(z)>z0+1259:continue
                p=[((a-x0)*2,(b-z0)*2) for a,b in zip(x,z)]
                d.line(p,fill=1,width=max(2,round((q[1]+w)*2)),joint='curve') if w else d.polygon(p,fill=1)
            return np.asarray(im)>0
        b=ras(B);bb=nd.binary_dilation(b,iterations=2)|np.roll(nd.binary_dilation(b,iterations=1),(1,2),(0,1));rd=ras([c for c in C if c[0] not in('rail',)],.6)
        r,g,bl=O[...,0],O[...,1],O[...,2];s=r+g+bl;e=(2*g-r-bl)/(s+12);dark=s<170
        gr=(e>.024).astype('f4');q=O5.sum(2);v=np.sqrt(np.maximum(nd.uniform_filter(O0.sum(2)**2,5)-nd.uniform_filter(O0.sum(2),5)**2,0));q=np.maximum(q,1)
        Q=(np.stack([(O5[...,1]-O5[...,2])/q,(O5[...,1]-O5[...,0])/q,(O5[...,0]-O5[...,2])/q,q/170,v/q],-1)-MU)/SD;pr=1/(1+np.exp(-(Q@WT[:5]+(Q*Q)@WT[5:10]+WT[10])))   # stín: naučeno na silnicích a trávnících (stmu.py)
        gr=np.where(dark,pr,gr).astype('f4');ok=(~bb)*np.where(dark,.8*abs(2*pr-1),1.).astype('f4')
        c=lambda a:a.reshape(625,4,625,4).mean((1,3))
        t=(slice(j*625,(j+1)*625),slice(n*625,(n+1)*625));G[t]=c((gr*ok).astype('f4'));W[t]=c(ok.astype('f4'));P[t]=c((ok*(1-gr)).astype('f4'));RD[t]=c(rd.astype('f4'))>.4;BL[t]=c(b.astype('f4'));RB[t]=c(r-bl);SS[t]=c(s)
f=np.zeros_like(G);dn=np.zeros(G.shape,bool)
for q in(.55,1.1,2.2,4.5):   # i pod domy a při zdech: podle nejbližšího viditelného okolí
    w=nd.gaussian_filter(W,q,truncate=3);m=~dn&(w>(.25 if q<4 else .02));f[m]=(nd.gaussian_filter(G,q,truncate=3)/np.maximum(w,1e-6))[m];dn|=m
k=(F>=1)&(F<=3)&~RD;new=k&(f>.44)
# hřiště, parkoviště a hřbitovy z mapy nechat
im=Image.new('L',(nx,5000));d=ImageDraw.Draw(im)
for cl,r,*_ in D['g']+(json.load(open(R+'zlin_zapad.json'))['g'] if zap else []):
    if cl in('pitch','playground','cemetery'):d.polygon([((r[0][q]-X0)/2,(r[0][q+1]+6800)/2) for q in range(0,len(r[0]),2)],fill=1,outline=1)
new&=np.asarray(im)==0
np.save(S+'zar_f.npy',f);l,n=nd.label(new);z=np.bincount(l.ravel());gg=(F>=4);tch=nd.binary_dilation(gg);ti=np.bincount(l[tch],minlength=n+1)>0;ke=(z>=5)|ti&(z>=2);ke[0]=False;new=ke[l]
N=F.copy();near=nd.distance_transform_edt(F<4,return_distances=False,return_indices=True);N[new]=np.where(F[near[0],near[1]]==10,5,F[near[0],near[1]])[new]
# zbylé drobné ostrůvky „asfaltu“ mimo cesty, kde není nic zpevněného vidět
kk=(N>=1)&(N<=3)&~RD&(BL<.3);l,n=nd.label((N>=1)&(N<=3));z=np.bincount(l.ravel());sm=(z<5)[l]&kk;N[sm]=F[near[0],near[1]][sm]
# zpevněné dvorky, hřiště a holá půda vedené jako tráva: jen u domů, na světle, bez stromů
db=nd.distance_transform_edt(BL<.3)*2;H=np.zeros(N.shape,'f4') if zap else np.load(S+'h2m.npy')[:5000,:3750].astype('f4')
o=(N>=4)&(f<.14)&(BL<.2)&~RD&(P>.6)&(SS>250)&(db<60)&(np.nan_to_num(nd.uniform_filter(H,3))<1.5)&(np.asarray(im)==0);o=nd.binary_opening(o,structure=np.ones((2,2)));l,n=nd.label(o,structure=np.ones((3,3)));z=np.bincount(l.ravel(),minlength=n+1);ke=z>=9;ke[0]=False;o=ke[l]
rb=nd.median_filter(RB,3);so=nd.median_filter(SS,3);N[o]=np.where(rb[o]>40,np.where(so[o]>430,3,2),1);print('nově zpevněno / půda ha',round(o.sum()*4/1e4,1),round((o&(N>1)).sum()*4/1e4,1));np.save(S+('zar_oz.npy' if zap else 'zar_om.npy'),o)
# naopak: ostrůvky zeleně ve dvorech, kde ortofoto žádnou zeleň nemá (kontejnery, stíny, auta)
l,n=nd.label(N>=4);z=np.bincount(l.ravel(),minlength=n+1);mf=nd.mean(np.minimum(f,1),l,range(n+1));fa=(z<120)&(np.nan_to_num(mf)<.25);fa[0]=False;print('falešné ostrůvky zeleně',fa.sum(),'m2',int(z[fa].sum()*4));N[fa[l]]=1
if zap:N[:3130]=F[:3130]   # severně od z −540 jen hrubé ortofoto mimo model
np.save(S+('zar_fz.npy' if zap else 'zar_fm.npy'),f)
print('zpevněno dřív ha',round(((F<4)).sum()*4/1e4),'nově zeleně ha',round((N!=F).sum()*4/1e4,1));np.save(S+('zar_z.npy' if zap else 'zar_m.npy'),N!=F)
o=Image.fromarray(N,'P');o.putpalette(F0.getpalette());o.save(S+('zz_povrch1.png' if zap else 'zm_povrch1.png'),optimize=True,bits=4)
if 'zapis' in sys.argv:o.save(FN,optimize=True,bits=4)
