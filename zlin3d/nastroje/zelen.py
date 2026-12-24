"""Zeleň podle laseru: stíny stromů nejsou asfalt a menší lesíky (od 0,2 ha) patří do mapy lesů.
Použití: python3 zelen.py mesto|zapad SCRATCH ZALOHA_povrch.png ZALOHA_lesy.png   (vstup = mapy z build_povrch.py, výstup přímo do zlin3d/)
Potřebuje dsm/, ort/, dmr2.npy (západ v SCRATCH/mal) a cesty.json = síť silnic z modelu (dumpr.js)."""
import numpy as np,json,sys,os
from PIL import Image,ImageDraw
from scipy import ndimage as nd
K,S,FP,FL=sys.argv[1:5];S+='/';R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';zap=K=='zapad'
M=S+'mal/' if zap else S;I=(-3,-2,-1) if zap else range(6);X0=-7250 if zap else -3500;Z0=-550 if zap else -6800
nz=1875 if zap else 5000;nx=len(I)*625;oz=(Z0+6800)//2                     # oz = kolik 2m řádků od severu mapy chybí v terénu
G=(np.load(M+'dmr2.npy')-224.4413).astype('f4');H=np.zeros((5000,nx),'f4');O=np.zeros((5000,nx,3),'f4');C=np.zeros((1000,nx//5),'f4');Hh=np.zeros_like(C)
G5=np.zeros((5000,nx),'f4');G5[oz:]=G
D=json.load(open(R+'zlin.json'));rg=lambda f:[[v/10 for v in o[0]] for o in json.load(open(R+f+'.json'))['n']]
B=[b[4][0] for b in D['b']]+rg('zlin_domy')+rg('zlin_doplnky')+rg('zlin_zapad')
px=lambda r,k:[((r[j]-X0)/k,(r[j+1]+6800)/k) for j in range(0,len(r),2)]
im=Image.new('L',(nx,5000));d=ImageDraw.Draw(im)
for r in B:d.polygon(px(r,2),fill=1)
bl=np.asarray(im)>0;dB=nd.distance_transform_edt(~bl)*2
im=Image.new('L',(nx,5000));d=ImageDraw.Draw(im)
for q in json.load(open(S+'cesty.json')):d.line(px(q[3],2),fill=1,width=max(1,round(q[1]/2)))
road=np.asarray(im)>0
B1=np.repeat(np.repeat(dB<=2,2,0),2,1)
for n,i in enumerate(I):
    for j in range(8):
        s=(slice(j*625,(j+1)*625),slice(n*625,(n+1)*625));O[s]=np.asarray(Image.open(M+f'ort/{i}_{j}.jpg').convert('RGB').resize((625,625),Image.BOX))
        if (j+1)*625<=oz:continue
        t=np.load(M+f'dsm/{i}_{j}.npy').astype('f4')/100;H[s]=t.reshape(625,2,625,2).mean((1,3))-G5[s]
        h=t-np.repeat(np.repeat(nd.uniform_filter(G5[s],3),2,0),2,1);h[B1[j*1250:(j+1)*1250,n*1250:(n+1)*1250]]=0
        m=(h>3)&(h<45);q=lambda a:a.reshape(125,10,125,10).sum((1,3));w=(slice(j*125,(j+1)*125),slice(n*125,(n+1)*125));C[w]=q(m)/100;Hh[w]=q(np.where(m,h,0))/np.maximum(1,q(m))
H[:oz]=0;C[:oz//5+1]=0;b=nd.median_filter(O.sum(2),3)
# 1) povrch
F0=Image.open(FP);F=np.array(F0);hb=nd.maximum_filter(np.where(bl,H,0),9)>2.5
P=(F>=1)&(F<=3);dark=b<165;tree=(H>2.5)&~bl;lit=~dark&~bl;g=lambda a:nd.gaussian_filter(a.astype('f4'),4,truncate=2.5)
wg,ws=g(((F>=4)&lit)|(tree&~hb)),g(P&lit&~tree);m=P&(dark|tree)&~road&~bl&(wg>np.where(hb,2.3,1.6)*ws);m[:oz]=False
near=nd.distance_transform_edt(F<4,return_distances=False,return_indices=True);N=F.copy();N[m]=F[near[0],near[1]][m]
k=(N>=1)&(N<=3);l,_=nd.label(k);z=np.bincount(l.ravel());sm=(z<20)[l]&k&~road;l0,_=nd.label(P);z0=np.bincount(l0.ravel());sm&=(z0>=20)[l0];N[sm]=F[near[0],near[1]][sm]
print('stíny na zeleň ha',(N!=F).sum()*4/1e4);o=Image.fromarray(N,'P');o.putpalette(F0.getpalette());o.save(R+('zlin_zapad_povrch.png' if zap else 'zlin_povrch.png'),optimize=True,bits=4)
# 2) lesíky
V=np.array(Image.open(FL));L=V>0;im=Image.new('L',(nx//5,1000));d=ImageDraw.Draw(im)
for cl,r,*_ in D['g']+(json.load(open(R+'zlin_zapad.json'))['g'] if zap else []):
    if cl in('cemetery','pitch','playground','park'):d.polygon(px(r[0],10),fill=1,outline=1)
ban=np.asarray(im)>0;W=(C>.5)&(nd.uniform_filter(C,3)>.55)&(Hh>4)&(dB.reshape(1000,5,nx//5,5).min((1,3))>12)&~ban
o=nd.binary_opening(W|L,np.ones((3,3)))&~L&W;o|=nd.binary_dilation(L,np.ones((3,3)))&W&~L
l,_=nd.label(o|L,np.ones((3,3)));z=np.bincount(l.ravel());o&=(z>=20)[l]
lit=nd.gaussian_filter(np.percentile(b.reshape(1000,5,nx//5,5).transpose(0,2,1,3).reshape(1000,nx//5,25),70,axis=-1),.7)
q=np.maximum.accumulate([np.percentile(lit[L&((V&7)==t)],99.5) for t in range(7)]);V=V.copy();V[o]=(np.clip(np.round(Hh*.54),1,31).astype(int)*8+np.digitize(lit,q))[o]
print('lesíky ha',o.sum()/100);Image.fromarray(V.astype('u1')).save(R+('zlin_zapad_lesy.png' if zap else 'zlin_lesy.png'),optimize=True)
