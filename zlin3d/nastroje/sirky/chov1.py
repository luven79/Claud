# každý doplněný chodník u obrubníku: barevný příčný profil z podrobného ortofota (12,5 cm) -> chov.npz
import sys,os,functools,numpy as np
from PIL import Image,ImageFile;ImageFile.LOAD_TRUNCATED_IMAGES=True
from svrl import *
M=Mapa(sys.argv[1]);P=json.loads(json.loads(open('cst.txt').read()[5:]));GEN=[k+1 for k,l in enumerate(M.L) if l[3]==-2 and l[6] and l[6][2] and all(abs(a-b)<4 for a,b in zip(l[6][2],[162,156,146]))];print(GEN)
Q=[]
for i,c,w,n,l,zv,br in P:
    if br or c not in('residential','tertiary','primary','secondary','unclassified'):continue
    w=w or 5;S=0
    for a in range(0,len(l)-3,2):
        ax,az,bx,bz=l[a:a+4];L=np.hypot(bx-ax,bz-az)
        if L<.01:continue
        ux,uz=(bx-ax)/L,(bz-az)/L;t=np.ceil(S/2)*2-S
        while t<L:
            for sd in(1,-1):Q.append((i,S+t,sd,ax+ux*t,az+uz*t,-uz*sd,ux*sd,w/2))
            t+=2
        S+=L
Q=np.array(Q);g=np.zeros(len(Q),bool)
for d in(.6,1.1,1.6):g|=np.isin(M.body(Q[:,3]+Q[:,5]*(Q[:,7]+d),Q[:,4]+Q[:,6]*(Q[:,7]+d)),GEN)
Q=Q[g];print('řezů s doplněným chodníkem',len(Q),'=',len(Q)*2/1000,'km')
O=np.arange(-6,9.01,.25)   # od okraje vozovky ven
X=Q[:,3:4]+Q[:,5:6]*(Q[:,7:8]+O);Y=Q[:,4:5]+Q[:,6:7]*(Q[:,7:8]+O);RGB=np.zeros(X.shape+(3,),'u1');ok=np.zeros(X.shape,bool);ta=np.floor(X/250).astype(int);tb=np.floor(Y/250).astype(int);key=ta*1000+tb
for q in np.unique(key):
    m=key==q;a,b=ta[m][0],tb[m][0];f=f'hi/{a}_{b}.jpg'
    if not os.path.exists(f):continue
    im=np.asarray(Image.open(f).convert('RGB').resize((1000,1000),Image.BOX));RGB[m]=im[np.clip(((Y[m]-b*250)*4).astype(int),0,999),np.clip(((X[m]-a*250)*4).astype(int),0,999)];ok[m]=True
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];GW=np.hstack([np.load('mal/dmr2w.npy')-224.4413,np.load('dmr2.npy')-224.4413])
h=np.asarray(dsm(X.ravel(),Y.ravel()),float).reshape(X.shape)-GW[np.clip(((Y+6800)/2).astype(int),0,4999),np.clip(((X+7250)/2).astype(int),0,GW.shape[1]-1)]
np.savez_compressed('chov.npz',Q=Q,O=O,RGB=RGB,ok=ok,h=h.astype('f4'));print('ortofoto',ok.mean())
