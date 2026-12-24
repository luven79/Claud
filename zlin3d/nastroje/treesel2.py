# výběr stromů: stejné ředění jako dřív, ale bez stromů uvnitř lesů (ty model tvoří sám), místo nich remízky a stromořadí v polích; pak doplnit místa, kde zeleň nemá strom
import numpy as np,json,os
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';os.chdir(S)
D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))
T0=np.load('treesel.npy');x,z,h,R,C=T0.T;C=C.astype(int);K=np.arange(len(x))
_o=np.load('o2m.npy').astype(int).sum(2)[np.clip(((z+6800)/2).astype(int),0,4999),np.clip(((x+3500)/2).astype(int),0,3749)]/3
tone=np.clip(np.floor((_o-90)/45),0,3).astype(int)
X=np.round((x+3500)*2).astype(int);Z=np.round((z+6800)*2).astype(int);H=np.clip(np.round(h/.6),0,63).astype(int);Q=np.clip(np.round((R-1)/.45),0,15).astype(int)
B=np.stack([X>>6,(X&63)<<2|Z>>13,(Z>>5)&255,(Z&31)<<3|H>>3,(H&7)<<5|Q<<1|C,tone],1).astype(np.uint8)
_p=np.array(Image.open(S+'zlin_stromy_r45.png').convert('RGB')).reshape(-1);_p=_p[:105000*6].reshape(-1,6)
print('rozdíl proti dosavadnímu souboru',(np.abs(B[:105000,:5].astype(int)-_p[:,:5]).sum(1)>0).sum());B[:105000]=_p
from scipy import ndimage as N
import sys
Z0='/home/user/Claud/zlin3d/';LE=np.array(Image.open(Z0+'zlin_lesy.png'))>0;inn=N.binary_erosion(LE,np.ones((3,3)))
ci=lambda X,Y:(np.clip(((Y+6800)/10).astype(int),0,999),np.clip(((X+3500)/10).astype(int),0,749))
k=~inn[ci(x[K],z[K])];print('po vyřazení vnitřku lesa',k.sum())
B=B[k];Kx,Kz=x[K][k],z[K][k]
H2=np.load('h2m.npy');O2=np.load('o2m.npy').astype(int);g=(2*O2[:,:,1]-O2[:,:,0]-O2[:,:,2])>8
BM=Image.new('L',(3750,5000));dr=ImageDraw.Draw(BM)
for r_ in [b[4][0] for b in D['b']]+[[v/10 for v in o[0]] for f in('zlin_domy','zlin_doplnky') for o in json.load(open(Z0+f+'.json'))['n']]:dr.polygon([((r_[q]+3500)/2,(r_[q+1]+6800)/2) for q in range(0,len(r_),2)],fill=1)
bm=N.binary_dilation(np.asarray(BM)>0,iterations=1);yy,xx=np.mgrid[0:5000,0:3750];LL=LE[yy//5,xx//5]
m=(H2>3.2)&(H2<40)&g&~LL&~bm;m=N.binary_opening(m,np.ones((2,2)))
T=np.zeros(m.shape,bool);T[np.clip(((Kz+6800)/2).astype(int),0,4999),np.clip(((Kx+3500)/2).astype(int),0,3749)]=1
Dt=N.distance_transform_edt(~T)*2;mi=m&(Dt>6.5);print('chybí ha',mi.sum()*4/1e4,'z',m.sum()*4/1e4)
# nové stromy: nejvyšší body v dosud prázdné zeleni, rozestup 6 m
s=np.where(mi,N.gaussian_filter(np.where(m,H2,0).astype('f4'),.7),0);pk=(s==N.maximum_filter(s,3))&(s>0);jj,ii=np.nonzero(pk);o=np.argsort(-s[jj,ii]);G={};A=[]
for q in o:
    X_,Y_=ii[q]*2-3499,jj[q]*2-6799;cx,cz=X_//6,Y_//6
    if any((a-X_)**2+(b-Y_)**2<36 for u in(-1,0,1) for v in(-1,0,1) for a,b in G.get((cx+u,cz+v),())):continue
    G.setdefault((cx,cz),[]).append((X_,Y_));A.append((X_,Y_,H2[jj[q],ii[q]]))
A=np.array(A,float);print('nových',len(A),'medián výšky',np.median(A[:,2]))
ph=np.random.default_rng(1);A[:,:2]+=ph.random((len(A),2))-.5
br2=O2.sum(2)[np.clip(((A[:,1]+6800)/2).astype(int),0,4999),np.clip(((A[:,0]+3500)/2).astype(int),0,3749)]/3
hh=np.minimum(A[:,2]*1.05,30);R2=np.clip(hh*.34,1.6,4.6)
X=np.round((A[:,0]+3500)*2).astype(int);Z=np.round((A[:,1]+6800)*2).astype(int);H_=np.clip(np.round(hh/.6),0,63).astype(int);Q=np.clip(np.round((R2-1)/.45),0,15).astype(int);t2=np.clip(np.floor((br2-90)/45),0,3).astype(int)
B2=np.stack([X>>6,(X&63)<<2|Z>>13,(Z>>5)&255,(Z&31)<<3|H_>>3,(H_&7)<<5|Q<<1,t2],1).astype(np.uint8)
# pořadí: telefon bere jen začátek – nová zeleň vyšší než 6 m jde před řídké stromy na konci
B=np.concatenate([B[:58000],B2[hh>6],B[58000:],B2[hh<=6]]);print('celkem',len(B))
n=len(B);W=512;rows=int(np.ceil(n*2/W));P=np.zeros((rows*W,3),np.uint8);P[:n*2]=B.reshape(-1,3);Image.fromarray(P.reshape(rows,W,3),'RGB').save(sys.argv[1],optimize=True)
