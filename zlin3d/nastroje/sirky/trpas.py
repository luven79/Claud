# trávníkové pásy podél ulic: buňky povrchu 1 (zpevněno), které jsou na ortofotu tráva -> 7; učí se na plochách, které v modelu sedí
import json,numpy as np,cv2,os,sys
from multiprocessing import Pool
from PIL import Image
from svrl import Mapa
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
C=json.loads(json.loads(open(S+'cst2.txt').read()[5:]));AV=json.load(open(Z+'zlin_sirky.json'))['av']
Image.MAX_IMAGE_PIXELS=None
P0=np.array(Image.open(S+'zaloha65/zlin_povrch.png'));PZ=np.array(Image.open(S+'zaloha65/zlin_zapad_povrch.png'))
G=np.hstack([PZ,P0]);X0=-3500-2*PZ.shape[1];assert X0==-7250
AU=json.load(open(S+'zaloha65/zlin_auta.json'))
MP=Mapa(S+'sv/j')
def dlaz(t):
    a,b=t;f=S+f'hi/{a}_{b}.jpg'
    if not os.path.exists(f):return None
    im=cv2.resize(cv2.imread(f),(500,500),interpolation=cv2.INTER_AREA);x0,z0=a*250,b*250
    if x0<X0 or x0+250>4000 or z0<-6800 or z0+250>3200:return None
    R=np.zeros((500,500),'u1');CH=R.copy();N=R.copy();P=lambda l:np.round((np.array(l,float).reshape(-1,2)-[x0,z0])*32).astype('i4')
    for c in C:
        p=np.array(c[4],float).reshape(-1,2)
        if p[:,0].max()<x0-20 or p[:,0].min()>x0+270 or p[:,1].max()<z0-20 or p[:,1].min()>z0+270:continue
        w=(c[2] or 3)*2
        if c[1] in('footway','pedestrian','cycleway'):cv2.polylines(CH,[P(c[4])],False,1,max(1,int(w*.6)),shift=4);cv2.polylines(N,[P(c[4])],False,1,int(w+24),shift=4)
        elif c[1] in('primary','secondary','tertiary','residential','unclassified','service','motorway'):
            cv2.polylines(R,[P(c[4])],False,1,max(1,int(w)),shift=4);cv2.polylines(N,[P(c[4])],False,1,int(w+(26 if c[1] in('primary','secondary','tertiary') else 14)),shift=4)
    for _,r in AV:
        q=np.array(r);
        if q[::2].max()>x0 and q[::2].min()<x0+250 and q[1::2].max()>z0 and q[1::2].min()<z0+250:cv2.fillPoly(R,[P(r)],1,shift=4);cv2.polylines(N,[P(r)],True,1,26,shift=4)
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype('f4');sd=cv2.blur(lab[...,0]**2,(5,5))-cv2.blur(lab[...,0],(5,5))**2
    F=np.dstack([lab,np.sqrt(np.maximum(sd,0)),cv2.GaussianBlur(lab,(0,0),2)])
    cz,cx=np.mgrid[0:125,0:125];i=(cx.ravel()*4+2);j=(cz.ravel()*4+2)
    M=lambda A:cv2.resize(A.astype('f4'),(125,125),interpolation=cv2.INTER_AREA)
    f=np.dstack([M(F[...,k]) for k in range(7)]);v=M((im.sum(2)>0))>.99
    gx,gz=np.meshgrid(x0+.25+.5*np.arange(500),z0+.25+.5*np.arange(500));TE=M((MP.body(gx.ravel(),gz.ravel()).reshape(500,500)==99))
    zl=M(((lab[...,1]<123.5)&(lab[...,0]>62)&(lab[...,0]<175)))
    v=v&(TE+M(((R>0)|(CH>0)))>.8)
    gi=(x0-X0)//2;gj=(z0+6800)//2;g=G[gj:gj+125,gi:gi+125]
    return a,b,f,v,g,M(R),M(CH),M(N),zl
if __name__=='__main__':
    T=[tuple(map(int,f[:-4].split('_'))) for f in os.listdir(S+'hi') if f.endswith('.jpg')]
    with Pool(4) as p:D=[d for d in p.map(dlaz,T,chunksize=8) if d]
    print(len(D),'dlaždic')
    O=np.zeros(G.shape,'u1');nn=0;Q=np.zeros(G.shape,'f4');KR=np.zeros(G.shape,'f4');NB=np.zeros(G.shape,bool)
    for a,b,f,v,g,R,CH,N,zl in D:
        k=v&(g==1)&(N>.5)&(R<.35)&(CH<.35)
        gi=(a*250-X0)//2;gj=(b*250+6800)//2;KR[gj:gj+125,gi:gi+125]=np.maximum(R,CH);NB[gj:gj+125,gi:gi+125]=N>.5
        if not k.any():continue
        p=np.zeros(g.shape);L,A,B_=f[k][:,0],f[k][:,1],f[k][:,2];p[k]=np.where((L<60)|(L>178),0,np.where((A<126)&(B_>127)|(A<127.6)&(B_>137),1,np.where((A<127)&(B_>132),.7,0)));gi=(a*250-X0)//2;gj=(b*250+6800)//2;Q[gj:gj+125,gi:gi+125]=p;nn+=k.sum()
    n,l=cv2.connectedComponents((Q>.6).astype('u1'),connectivity=4);sil=np.zeros(n,bool);sil[np.unique(l[(Q>.9)&(l>0)])]=True;O=sil[l].astype('u1')
    for x,z in zip(AU['l'][::3],AU['l'][1::3]):
        x/=10;z/=10;i=int((x-X0)//2);j=int((z+6800)//2);O[max(0,j-1):j+2,max(0,i-1):i+2]=0
    n,l,s,_=cv2.connectedComponentsWithStats(O,connectivity=4)
    # jen skupiny aspoň 4 buněk, nebo ty, co navazují na trávu
    gr=cv2.dilate((G>=4).astype('u1'),np.ones((3,3),'u1'));ok=np.zeros(n,bool);ok[np.unique(l[(l>0)&(gr>0)])]=True;ok|=s[:,4]>=4;ok[0]=False;O=ok[l]
    # buňky zčásti pod asfaltem nebo chodníkem: podle volných sousedů
    zl=((G>=4)|(O>0))&(KR<.35);tv=(G==1)&(O==0)&(KR<.35);ks=np.ones((3,3),'f4');a_=cv2.filter2D(zl.astype('f4'),-1,ks);b_=cv2.filter2D(tv.astype('f4'),-1,ks)
    pk=(G==1)&NB&(KR>=.35)&(KR<.98)&(a_>=3)&(b_==0);AK=np.zeros(G.shape,'u1');ix=((np.array(AU['l'][::3])/10-X0)//2).astype(int);iz=((np.array(AU['l'][1::3])/10+6800)//2).astype(int);AK[iz,ix]=1;pk&=cv2.dilate(AK,np.ones((3,3),'u1'))==0;print('částečně zakryté',pk.sum());O=(O>0)|pk
    print('kandidátů',nn,'-> tráva',O.sum(),'buněk');np.save(S+'trpas.npy',O)
    if 'zapis' in sys.argv:
        for A,f,c in((PZ,'zlin_zapad_povrch.png',0),(P0,'zlin_povrch.png',PZ.shape[1])):
            im=Image.open(S+'zaloha65/'+f);B=np.array(im);B[O[:,c:c+B.shape[1]]]=7;n=Image.fromarray(B,'P');n.putpalette(im.getpalette());n.save(Z+f,optimize=True)
        print('zapsáno')
