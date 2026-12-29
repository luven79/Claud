"""hra78.py – jako hra72, navíc rozlišení trávy ve stínu (naučená barva), druh pozemku z RÚIAN a důkaz z korun stromů; zkouška: hranice zeleně a zpevněné plochy po 0,5 m z ortofota, výchozí je mapa povrchů po 2 m"""
import numpy as np,cv2,json,sys
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
T=np.load(S+'dl4.npy',mmap_mode='r');IX={tuple(q):k for k,q in enumerate(np.load(S+'dl4_i.npy').tolist())}
P0=np.array(Image.open(Z+'zlin_povrch.png'));P1=np.array(Image.open(Z+'zlin_zapad_povrch.png'));G=np.load(S+'t5/G0.npy')
def povr(x,z):
    i=np.clip(((z+6800)/2).astype(int),0,4999);w=x<-3500
    return np.where(w,P1[i,np.clip(((x+7250)/2).astype(int),0,1874)],P0[i,np.clip(((x+3500)/2).astype(int),0,3749)])
def dmr(x,z):
    i=np.clip((z+6800)/2,0,G.shape[0]-1.01);j=np.clip((x+7250)/2,0,G.shape[1]-1.01);a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
    return (G[a,b]*(1-v)+G[a,b+1]*v)*(1-u)+(G[a+1,b]*(1-v)+G[a+1,b+1]*v)*u
def dlaz(i,j,M=16):
    """vlastnosti dlaždice 250 m po 0,5 m s okrajem M bodů"""
    n=500+2*M;C=np.zeros((n,n,3),'f4');ok=np.zeros((n,n),bool)
    for a in(-1,0,1):
        for b in(-1,0,1):
            k=IX.get((i+a,j+b))
            if k is None:continue
            t=cv2.resize(T[k],(500,500),interpolation=cv2.INTER_AREA).astype('f4');y0,x0=M+500*b,M+500*a
            Y0,X0,Y1,X1=max(0,y0),max(0,x0),min(n,y0+500),min(n,x0+500)
            if Y1>Y0 and X1>X0:C[Y0:Y1,X0:X1]=t[Y0-y0:Y1-y0,X0-x0:X1-x0];ok[Y0:Y1,X0:X1]=1
    q=(np.arange(n)-M+.5)*.5;x,z=np.meshgrid(i*250+q,j*250+q)
    return C,ok,x,z
J=json.loads(open(S+'ringy2.txt').read()[5:]);J=json.loads(J) if isinstance(J,str) else J
from collections import defaultdict
BD=defaultdict(list)
for q in J:
    if not q:continue
    r=np.array(q[0][0]).reshape(-1,2)
    for g in {(int(u//250),int(v//250)) for u in(r[:,0].min()-14,r[:,0].max()+14) for v in(r[:,1].min()-14,r[:,1].max()+14)}:BD[g].append(r)
CA=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);CA[:,:2]/=10
PARR=np.load(S+'parr.npy',mmap_mode='r')
PRI=np.array([0,1.5,-.15,1.3,-.75,0,.3,0],'f4')            # sklon podle druhu pozemku (parr.py)
def parc(x,z):return PARR[np.clip((z+6800).astype(int),0,9999),np.clip((x+7250).astype(int),0,11249)]
def rozhod(i,j,M=16):
    C,ok,x,z=dlaz(i,j,M);n=len(C);b=cv2.GaussianBlur(C,(0,0),.9);s=b.sum(2)+1;eg=(2*b[...,1]-b[...,0]-b[...,2])/s;v=s/3;rb=(b[...,0]-b[...,2])/s
    p=povr(x+.75,z-.35);zel=(p>=4)&(p<=10);h=dsm(x.ravel(),z.ravel()).reshape(x.shape)-dmr(x,z)
    W=np.clip((v-42)/30,0,1)*ok                              # ve stínu se ortofotu nevěří
    strom=cv2.GaussianBlur(np.clip((h-1.2)/1.5,0,1).astype('f4'),(0,0),1.5)*(eg>.03);W=W*(1-strom)
    pc=parc(x,z);pri=cv2.GaussianBlur(PRI[pc],(0,0),1.2);zah=cv2.GaussianBlur(np.array([0,1,0,.9,0,0,0,0],'f4')[pc],(0,0),1.2)
    lg=np.log(b+6);ls=(1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35)      # logit trávy ve stínu (stinz.py)
    ls=np.clip(ls/2.2,-2.2,2.2);Ws=np.clip((58-v)/14,0,1)*np.clip((v-10)/8,0,1)*ok*(1-strom)*.8
    K=np.zeros((n,n),'u1');px=lambda r:np.round(((r-np.array([i*250,j*250]))*2+M-.5)*8).astype(np.int32)
    for r in BD[i,j]:                                         # domy i s náklonem střech na snímku
        hh=np.nanmax(h[tuple(np.clip((((r[:,::-1]*.8+r[:,::-1].mean(0)*.2)-np.array([j*250,i*250]))*2+M).astype(int),0,n-1).T)]);hh=min(max(hh if np.isfinite(hh) else 5,2),30)
        for k in(0,.5,1):cv2.fillPoly(K,[px(r+np.array([.2,.1])*hh*k)],1,shift=3)
    K=cv2.dilate(K,np.ones((3,3),'u1'))
    m=(CA[:,0]>i*250-12)&(CA[:,0]<i*250+262)&(CA[:,1]>j*250-12)&(CA[:,1]<j*250+262)
    for cx,cz,an,_ in CA[m]:
        c,s_=np.cos(np.radians(an)),np.sin(np.radians(an));cv2.fillPoly(K,[px(np.array([(cx+c*u-s_*w,cz+s_*u+c*w) for u,w in((2.7,1.25),(2.7,-1.25),(-2.7,-1.25),(-2.7,1.25))]))],1,shift=3)
    W=W*(K==0);Ws=Ws*(K==0)*(1-W)
    lz=np.clip((eg-.05)/.018,-3,3);lz=np.where(lz<0,lz*np.clip((.17-.03*zah-rb)/.07,0,1),lz);lz=lz*W+ls*Ws;W=np.maximum(W+Ws,1e-4);lz=lz/W
    jas=np.clip((v-88)/22,0,1)*np.clip((.15-rb)/.03,0,1);lz=np.where(lz<0,lz*(1-zah*(1-(.12+.88*jas))),lz)      # v zahradě je dlažba jen jasně viditelná světlá plocha      # holá hlína není dlažba
    G2=lambda a,q:cv2.GaussianBlur(a.astype('f4'),(0,0),q);sw=G2(W,2.6);near=G2(lz*W,2.6)/(sw+.06)      # doplnění pod auty, u domů a ve stínu z okolí
    pr=G2(zel,2.2)
    L=lz*W*1.35+(1-W)*np.where(near<0,near*(1-.7*zah),near)*.55*np.clip(sw*3,0,1)+(np.clip((pr-.5)*4.2,-2.1,2.1)*.5+pri)*(1-.45*W)+strom*(K==0)*.7*(pc!=4)
    m=G2(L,1.5)
    g=(m>0).astype('u1')
    for val,lim in((0,44),(1,20)):                             # drobné skvrny pryč (0,25 m² na bod)
        q,lb,st,_=cv2.connectedComponentsWithStats((g==val).astype('u1'),connectivity=4);bad=np.flatnonzero(st[:,4]<lim);bad=bad[bad>0]
        if len(bad):f=np.isin(lb,bad);g[f]=1-val;m[f]=.05 if val==0 else -.05
    ev=lz*W;g=(m>0).astype('u1')                               # menší plochy bez vlastního důkazu na snímku (stín, mezi auty) patří k okolí
    for val,lim in((0,700),(1,480)):
        q,lb,st,_=cv2.connectedComponentsWithStats((g==val).astype('u1'),connectivity=4);e=np.bincount(lb.ravel(),ev.ravel(),q)/np.maximum(st[:,4],1)
        bad=np.flatnonzero((st[:,4]<lim)&((e>-.7) if val==0 else (e<.45)));bad=bad[bad>0]
        if len(bad):f=np.isin(lb,bad);g[f]=1-val;m[f]=.05 if val==0 else -.05
    return C,x,z,p,h,m
if __name__=='__main__':
    A=[(1066,-6477),(-3401,1353),(-720,2839),(-1579,197),(2702,2014),(-1098,-187),(-1200,-1900),(800,-900)];R=[]
    PAL=np.array([(0,0,0),(115,112,110),(113,97,77),(147,129,112),(86,120,62),(98,135,67),(110,148,74),(124,158,83),(136,168,92),(149,182,100),(66,92,48),(84,86,90)],'u1')
    for cx,cz in A if len(sys.argv)<2 else [tuple(map(float,a.split(','))) for a in sys.argv[1:]]:
        o=np.zeros((160,160,3),'f4');c=np.zeros((160,160,3),'u1');mm=np.zeros((160,160),'f4')
        for i in range(int((cx-40)//250),int((cx+40)//250)+1):
            for j in range(int((cz-40)//250),int((cz+40)//250)+1):
                C,x,z,p,h,m=rozhod(i,j);u=((x-cx+40)*2).astype(int);w=((z-cz+40)*2).astype(int);q=(x>cx-40)&(x<cx+40)&(z>cz-40)&(z<cz+40)&(x>i*250)&(x<i*250+250)&(z>j*250)&(z<j*250+250);o[w[q],u[q]]=C[q];c[w[q],u[q]]=PAL[p[q]];mm[w[q],u[q]]=m[q]
        n=np.where((mm>0)[...,None],np.array([98,135,67]),np.array([115,112,115])).astype('u1');f=lambda a,it=cv2.INTER_NEAREST:cv2.resize(a,(480,480),interpolation=it)
        oo=f(np.clip(o,0,255).astype('u1'),cv2.INTER_CUBIC);ob=oo.copy();cs,_=cv2.findContours((f(mm,cv2.INTER_LINEAR)>0).astype('u1'),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(ob,cs,-1,(255,0,0),1);R.append(np.hstack([oo,f(c),f(n),ob]))
    a=np.vstack(R);k=(len(R)+1)//2;b=np.zeros((k*480,3840,3),'u1')
    for q,r in enumerate(R):b[q%k*480:q%k*480+480,q//k*1920:q//k*1920+1920]=r
    Image.fromarray(b).resize((1920,k*240)).save(S+'hra.jpg',quality=90);print(b.shape)
