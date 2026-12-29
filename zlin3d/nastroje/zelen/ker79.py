"""ker79.py – chybějící a přebytečná zeleň: laser (výška > 1 m) + ortofoto proti stromům, keřům a plotům modelu, po 0,5 m
python3 ker79.py k n   -> ke/{i}_{j}.npz ; python3 ker79.py nahled out.jpg x,z,r …"""
import sys
from hra78 import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
V=np.load(S+'vegd.npz');TO=V['o']/10.;BU=V['b']/1.;ZH=json.load(open(Z+'zlin_zahrady.json'))
HP=[]
for k in('p','zp'):
    for q in ZH.get(k,[]):
        if k=='zp' or q[0]==2 or True:HP.append((q,k))
def zelen(i,j,M=16):
    C,ok,x,z=dlaz(i,j,M);n=len(C);h=dsm(x.ravel()-.75,z.ravel()+.35).reshape(x.shape)-dmr(x-.75,z+.35);h=np.where(np.isfinite(h),h,0)
    b=cv2.GaussianBlur(C,(0,0),1.3);s=b.sum(2)+1;eg=(2*b[...,1]-b[...,0]-b[...,2])/s;v=s/3;lg=np.log(b+6);ls=1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35
    w=np.clip((v-42)/20,0,1);ze=w*np.clip((eg-.035)/.02,-2,2)+(1-w)*np.clip(ls/2,-2,2)
    K=np.zeros((n,n),'u1')
    for r in BD[i,j]:cv2.fillPoly(K,[np.round(((r-np.array([i*250,j*250]))*2+M-.5)*8).astype(np.int32)],1,shift=3)
    K1=cv2.dilate(K,np.ones((5,5),'u1'))           # střecha v laseru přesahuje
    A=np.zeros((n,n),'u1')
    m=(CA[:,0]>i*250-12)&(CA[:,0]<i*250+262)&(CA[:,1]>j*250-12)&(CA[:,1]<j*250+262)
    for q in CA[m]:
        t=np.radians(q[2]);u=np.array([np.cos(t),np.sin(t)])*2.4;v2=np.array([-np.sin(t),np.cos(t)])*1.2;c=q[:2]-np.array([i*250,j*250])
        cv2.fillPoly(A,[np.round((np.array([c+u+v2,c+u-v2,c-u-v2,c-u+v2])*2+M-.5)*8).astype(np.int32)],1,shift=3)
    H=np.where((K1>0)|((A>0)&(h<2.4)),0,h);zm=cv2.GaussianBlur(ze.astype('f4'),(0,0),1.5)
    return C,ok,x,z,H,zm,K
def pokryti(i,j,n,M=16):
    P=np.zeros((n,n),'u1');px=lambda X,Zz:((np.c_[X,Zz]-np.array([i*250,j*250]))*2+M-.5)
    m=(TO[:,0]>i*250-20)&(TO[:,0]<i*250+270)&(TO[:,1]>j*250-20)&(TO[:,1]<j*250+270)
    for (a,b),r in zip(px(TO[m,0],TO[m,1]),TO[m,2]):cv2.circle(P,(int(a*8),int(b*8)),int(max(r,.8)*2*8),1,-1,shift=3)
    X=BU[:,0]/10;Y=BU[:,1]/10;m=(X>i*250-10)&(X<i*250+260)&(Y>j*250-10)&(Y<j*250+260);m2=np.zeros((n,n),'u1')
    for (a,b),r in zip(px(X[m],Y[m]),BU[m,2]/100*1.2):cv2.circle(m2,(int(a*8),int(b*8)),int(r*2*8),1,-1,shift=3)
    L=np.zeros((n,n),'u1')
    for q,k in HP:
        l=np.array(q[2:] if k=='p' else q[1:],float)/10
        if len(l)%2:l=np.array(q[2:],float)/10
        l=l.reshape(-1,2)
        if l[:,0].max()<i*250-5 or l[:,0].min()>i*250+255 or l[:,1].max()<j*250-5 or l[:,1].min()>j*250+255:continue
        if k=='p' and q[0]!=2:continue
        cv2.polylines(L,[np.round(px(l[:,0],l[:,1])*8).astype(np.int32)],False,1,3,shift=3)
    return P,m2,L
if __name__=='__main__' and sys.argv[1]=='nahled':
    R=[]
    for a in sys.argv[3:]:
        X,Y,r=map(float,a.split(','));i,j=int(X//250),int(Y//250);M=int(2*r)+8;C,ok,x,z,H,zm,K=zelen(i,j,M);P,B2,L=pokryti(i,j,len(C),M)
        g=(H>1.)&(zm>.3);cx,cy=int((X-i*250)*2+M),int((Y-j*250)*2+M);q=int(2*r);sl=np.s_[cy-q:cy+q,cx-q:cx+q]
        C0=np.clip(C*1.7,0,255)[sl].astype('u1');D=C0.copy();k=((P|B2|L)>0)[sl];gg=g[sl]
        D=(D*.6).astype('u1');D[gg&~k]=(255,40,40);D[gg&k]=(40,160,40);D[k&~gg]=(60,90,220);D[(B2[sl]>0)&~gg]=(230,220,40);D[K[sl]>0]=(150,150,150)
        u=lambda I:cv2.resize(I,(700,700),interpolation=cv2.INTER_NEAREST);R.append(np.hstack([u(C0),u(D),u(np.repeat(np.clip(H[sl]*30,0,255).astype('u1')[...,None],3,2))]))
    Image.fromarray(np.vstack(R)).save(sys.argv[2],quality=88)
elif __name__=='__main__':
    k_,n_=int(sys.argv[1]),int(sys.argv[2]);S0=np.zeros(5)
    for (i,j) in sorted(IX)[k_::n_]:
        if i*250<-7260 or i*250>=4000 or j*250<-6800 or j*250>=3200:continue
        C,ok,x,z,H,zm,K=zelen(i,j);P,B2,L=pokryti(i,j,len(C));g=(H>1.)&(zm>.3);k=(P|B2|L)>0;c=np.s_[16:-16,16:-16]
        s=np.array([g[c].sum(),(g&~k)[c].sum(),(k&~g)[c].sum(),((B2>0)&~g)[c].sum(),(B2>0)[c].sum()])/4;S0+=s
    print(S0.round())
