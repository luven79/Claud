# okraj asfaltu hlavních ulic z ortofota: plochy, kde model kreslí terén, ale na snímku je vozovka -> asfo.json [[id cesty, plocha m2, délka čar m, polygon…]]
import json,numpy as np,cv2,os,sys,functools
from multiprocessing import Pool
from svrl import Mapa
S='/tmp/claude-0/s/296628641854/scratchpad/';K=4;MG=24   # px/m, přesah m
C=json.loads(json.loads(open(S+'cst2.txt').read()[5:]));CAR=np.load(S+'car_ter.npy')
HL=('primary','secondary','tertiary');VO=HL+('residential','unclassified','service','motorway')
M=Mapa(S+'sv/j')
@functools.lru_cache(12)
def dl(a,b):
    f=S+f'hi/{a}_{b}.jpg'
    if not os.path.exists(f):return np.zeros((1000,1000,3),'u1')
    im=cv2.imread(f);return cv2.resize(im,(1000,1000),interpolation=cv2.INTER_AREA)
def okno(a,b):
    n=250*K;m=MG*K;o=np.zeros((3*n,3*n,3),'u1')
    for i in(-1,0,1):
        for j in(-1,0,1):o[(j+1)*n:(j+2)*n,(i+1)*n:(i+2)*n]=dl(a+i,b+j)
    return o[n-m:2*n+m,n-m:2*n+m]
def prac(t):
    a,b=t;x0,z0=a*250-MG,b*250-MG;im=okno(a,b);H,W=im.shape[:2]
    R=np.zeros((H,W),'u1');Rv=R.copy();I=np.zeros((H,W),'i4')-1;UH=np.zeros((H,W),'u1')
    P=lambda q:np.round((q-[x0,z0])*K*16).astype('i4')
    for c in C:
        if c[6] or c[1] not in VO:continue
        p=np.array(c[4],float).reshape(-1,2)
        if p[:,0].max()<x0-20 or p[:,0].min()>x0+W/K+20 or p[:,1].max()<z0-20 or p[:,1].min()>z0+H/K+20:continue
        w=max(1,int(round((c[2] or 5)*K)));cv2.polylines(Rv,[P(p)],False,1,w,shift=4)
        hl=c[1] in HL
        if not hl and c[1]!='service' and len(CAR):
            for u,v in zip(p,p[1:]):
                L=np.hypot(*(v-u));d=(v-u)/(L or 1);r=CAR[:,:2]-u;s=r@d;o=np.abs(r@[-d[1],d[0]])
                if ((s>0)&(s<L)&(o<12)).sum()>6:hl=True;break
        if hl:
            for u,v in zip(p,p[1:]):
                if np.hypot(*(v-u))>.3:cv2.line(UH,*[tuple(x.tolist()) for x in P(np.array([u,v]))],int(1+(np.degrees(np.arctan2(v[1]-u[1],v[0]-u[0]))%180)//10),w+20*K,shift=4)
        if hl:cv2.polylines(R,[P(p)],False,1,w,shift=4);cv2.polylines(I,[P(p)],False,int(c[0]),w,shift=4)
    if not R.any():return []
    ok=im.sum(2)>0;lab=cv2.cvtColor(cv2.GaussianBlur(im,(0,0),1.2),cv2.COLOR_BGR2LAB).astype('f4')
    jm=(cv2.erode(R,np.ones((5,5),'u1'))>0)&ok&(lab[...,0]>70)&(lab[...,0]<200)
    k=(20*K+1,)*2;f=cv2.blur(jm.astype('f4'),k)+1e-6;med=np.dstack([cv2.blur(lab[...,q]*jm,k)/f for q in range(3)])
    d=lab-med
    g=(f>.01)&ok&(med[...,1]>124)&(np.abs(d[...,1])<4.5)&(np.abs(d[...,2])<6)&(d[...,0]<20)&(d[...,0]>-42)
    st=(f>.01)&ok&(d[...,0]<=-42)&(d[...,1]>-4)&(d[...,2]<4)           # stín na asfaltu (tráva ve stínu je zelenější)
    gx=(np.arange(W)+.5)/K+x0;gz=(np.arange(H)+.5)/K+z0;X,Z=np.meshgrid(gx,gz);t9=M.body(X.ravel(),Z.ravel()).reshape(H,W)
    te0=((t9==99)|(Rv>0)).astype('u1');te=cv2.morphologyEx(te0,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0;car=np.zeros((H,W),'u1')
    q=CAR[(CAR[:,0]>x0)&(CAR[:,0]<x0+W/K)&(CAR[:,1]>z0)&(CAR[:,1]<z0+H/K)]
    for u in q:cv2.circle(car,tuple(np.round((u[:2]-[x0,z0])*K).astype(int).tolist()),int(.45*K),1,-1)
    el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(round(r*K))+1,)*2)
    c0=((g|(car>0))&(te|(Rv>0))).astype('u1');c0[Rv>0]=1
    c0=cv2.morphologyEx(c0,cv2.MORPH_CLOSE,el(.5));c0[~(te|(Rv>0)|(t9==0))&(Rv==0)]=0
    c0=cv2.erode(c0,el(.4));dist=cv2.distanceTransform((R==0).astype('u1'),cv2.DIST_L2,5)/K;c0[dist>9]=0
    n,l=cv2.connectedComponents(c0);kp=np.unique(l[(R>0)&(c0>0)]);o=np.isin(l,kp[kp>0]).astype('u1');o=cv2.dilate(o,el(.4))
    n,l,s,_=cv2.connectedComponentsWithStats(1-o)                 # díry (auta, stíny)
    for q in range(1,n):
        if s[q,4]<30*K*K:o[l==q]=1
    # podél ulice: překlenout mezery do 16 m (auta, stíny), uříznout výběžky užší než 7 m (vjezdy)
    def smer(m,op,L):
        q=m.copy()
        for h in np.unique(UH[UH>0]):
            a=np.radians((h-.5)*10);n=int(L*K)|1;k=np.zeros((n,n),'u1');c=n//2;cv2.line(k,(int(round(c-c*np.cos(a))),int(round(c-c*np.sin(a)))),(int(round(c+c*np.cos(a))),int(round(c+c*np.sin(a)))),1,1)
            w=UH==h;q[w]=cv2.morphologyEx(m,op,cv2.dilate(k,np.ones((2,2),'u1')) if op==cv2.MORPH_CLOSE else k)[w]
        return q
    zel=cv2.morphologyEx(((lab[...,1]<122)&(d[...,1]<-5)&(d[...,0]>-60)&(car==0)).astype('u1'),cv2.MORPH_OPEN,el(.6))
    o=smer(o,cv2.MORPH_CLOSE,16);o[(dist>9)|(zel>0)]=0;o[Rv>0]=1;o=smer(o,cv2.MORPH_OPEN,7);o[Rv>0]=1
    zak=~(te|(Rv>0)|(car>0)|(t9==0))&(Rv==0);o[zak]=0
    # vyhlazení okraje jen podél ulice
    q=o.astype('f4');v=q.copy()
    for h in np.unique(UH[UH>0]):
        uh=np.radians((h-.5)*10);n=8*K+1;kk=np.zeros((n,n),'f4');c=n//2;cv2.line(kk,(int(round(c-c*np.cos(uh))),int(round(c-c*np.sin(uh)))),(int(round(c+c*np.cos(uh))),int(round(c+c*np.sin(uh)))),1,1)
        w=UH==h;v[w]=cv2.filter2D(q,-1,kk/kk.sum())[w]
    o=((v>.5)|(Rv>0)).astype('u1');o[zak]=0
    e=((o>0)&(Rv==0)).astype('u1');e=cv2.morphologyEx(e,cv2.MORPH_OPEN,el(.3))
    e=(cv2.GaussianBlur(((e>0)|(Rv>0)).astype('f4'),(0,0),.8*K)>.5)&(Rv==0)&(dist<9.2);e=e.astype('u1')
    n,l,s,ce=cv2.connectedComponentsWithStats(e);O=[]
    for q in range(1,n):
        A=s[q,4]/K/K;cx,cz=ce[q]/K+[x0,z0]
        if A<5 or not(a*250<=cx<a*250+250 and b*250<=cz<b*250+250):continue
        m=(l==q).astype('u1');sl=float(g[m>0].mean());lm=(m&car).sum()/K/K;big=cv2.dilate(m,el(.7));m2=m|(big&Rv);w=A/max(1,(cv2.dilate(m,np.ones((3,3),'u1'))&R).sum()/K/1)
        ids=I[(big>0)&(R>0)];
        if not len(ids):continue
        i=int(np.bincount(ids[ids>=0]).argmax());cs,_=cv2.findContours(m2,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        c=max(cs,key=cv2.contourArea);c=cv2.approxPolyDP(c,.22*K,True)[:,0]
        if len(c)<3:continue
        O.append([i,round(A,1),round(float(lm),1),round(float(w),2),np.round((c+.5)/K+[x0,z0],2).ravel().tolist(),round(sl,2)])
    return O
def dbg(a,b):pass
if __name__=='__main__':
    T=set()
    for c in C:
        if c[1] in HL and not c[6]:
            p=np.array(c[4],float).reshape(-1,2)
            for a,b in zip(p,p[1:]):
                for t in np.linspace(0,1,max(2,int(np.hypot(*(b-a))/40))):q=a+(b-a)*t;T.add((int(q[0]//250),int(q[1]//250)))
    for x,z in CAR[:,:2]:T.add((int(x//250),int(z//250)))
    T=sorted(T);
    if len(sys.argv)>1:T=[tuple(map(int,sys.argv[1].split(',')))]
    with Pool(4) as p:R=sum(p.map(prac,T,chunksize=4),[])
    json.dump(R,open(S+'asfo.json','w'));A=np.array([r[1] for r in R]);print(len(T),'dlaždic',len(R),'ploch',round(A.sum()),'m2; s čarami',sum(r[2]>0 for r in R),round(sum(r[1] for r in R if r[2]>0)))
