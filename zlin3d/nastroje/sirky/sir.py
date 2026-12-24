# skutečná zpevněná šířka ulic z ortofota po 10 m na obě strany (bez korun a stínů) -> sir.json {klíč:{T:[...],L:[...],R:[...]}}; python3 sir.py
import json,math,os,numpy as np
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/';NS={};exec(open(S+'chst0.py').read(),NS);dsm=NS['dsm']
GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,NS['G']]);gr=lambda x,z:GW[np.clip(((z+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((x+7250)/2).astype(int),0,GW.shape[1]-1)]
D=json.load(open(Z+'zlin.json'));U=json.load(open(Z+'zlin_ulice.json'));W=json.load(open(Z+'zlin_zapad.json'))
CL=('residential','unclassified','tertiary','service','living_street');Q=[(k+str(i),r) for k,R in(('d',D['r']),('u',U),('w',W['r'])) for i,r in enumerate(R) if r[0] in CL]
O=np.arange(-10,10.01,.25);P=[];K=[]
for k,r in Q:
    p=r[3];s=0;nx=1.
    for i in range(0,len(p)-3,2):
        ax,az,bx,bz=p[i:i+4];L=math.hypot(bx-ax,bz-az)
        if L<.05:continue
        ux,uz=(bx-ax)/L,(bz-az)/L
        while nx<=s+L:
            t=nx-s;P.append((ax+ux*t,az+uz*t,-uz,ux));K.append((k,nx));nx+=2
        s+=L
P=np.array(P);X=P[:,0:1]+P[:,2:3]*O;Y=P[:,1:2]+P[:,3:4]*O;print('ulic',len(Q),'řezů',len(P))
RGB=np.zeros(X.shape+(3,),np.uint8);ok=np.zeros(X.shape,bool);ta=np.floor(X/250).astype(int);tb=np.floor(Y/250).astype(int);key=ta*1000+tb
for q in np.unique(key):
    m=key==q;a,b=ta[m][0],tb[m][0];f=S+f'hi/{a}_{b}.jpg'
    if not os.path.exists(f):continue
    im=np.asarray(Image.open(f).convert('RGB').resize((2000,2000)));RGB[m]=im[np.clip(((Y[m]-b*250)*8).astype(int),0,1999),np.clip(((X[m]-a*250)*8).astype(int),0,1999)];ok[m]=True
h=dsm(X.ravel()-.75*0,Y.ravel()).reshape(X.shape)-gr(X,Y);c=RGB.astype(float);sm=c.sum(2);eg=(2*c[:,:,1]-c[:,:,0]-c[:,:,2])/np.maximum(sm,1)
kn=ok&(h<1.8)&(sm>170);gn=kn&(eg>.055)
np.savez_compressed(S+'sir.npz',kn=kn,gn=gn,h=h.astype('f4'),sm=sm.astype('f4'),eg=eg.astype('f4'),k=np.array([a for a,_ in K]),s=np.array([b for _,b in K]),P=P)
