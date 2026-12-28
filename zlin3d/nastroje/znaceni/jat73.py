"""jat73.py [zapis] – Jateční: cyklostezka podél řeky (dělicí okraj a přerušovaná čára uprostřed) sledovaná na ortofotu. Zápis jen jednou."""
import json,sys,numpy as np,osy73m as M
from PIL import Image,ImageDraw
from scipy.ndimage import uniform_filter1d as uf
M.init();F='/home/user/Claud/zlin3d/';S=json.load(open(F+'zlin_sirky.json'));OUT=[];IM=[]
for e in S['ox']:
    if e[0] not in(6065,6084):continue
    for s in e[5]:
        q=np.array(s).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=np.arange(0,d[-1],.1);f=lambda a:np.c_[np.interp(a,d,q[:,0]),np.interp(a,d,q[:,1])];u=f(np.minimum(t+3,d[-1]))-f(np.maximum(t-3,0));u/=np.hypot(*u.T)[:,None];c=f(t);n=np.c_[-u[:,1],u[:,0]];o=np.arange(-6,3,.1)
        im=np.nan_to_num(M.smp(c[:,0,None]+n[:,0,None]*o,c[:,1,None]+n[:,1,None]*o));g=im.mean(-1);gr=im[...,1]-im[...,0]
        r=np.zeros_like(g);r[:,5:-5]=np.clip(g[:,5:-5]-np.maximum(g[:,:-10],g[:,10:]),-3,14);r[(gr>8)|(g<70)]=0
        R=uf(r,60,axis=0)[::10];ok=(o>-4)&(o<-.5);R[:,~ok]=-99;K=len(R);C=R[0].copy();B=[]
        for k in range(1,K):
            st=np.stack([np.r_[np.full(1,-1e9),C[:-1]]-1.2,C,np.r_[C[1:],np.full(1,-1e9)]-1.2]);b=st.argmax(0);B.append(b);C=st.max(0)+R[k]
        j=int(C.argmax());J=[j]
        for b in B[::-1]:j=j+int(b[j])-1;J.append(j)
        kr=uf(o[np.array(J[::-1])],9);tk=t[::10];kk=np.interp(t,tk,kr)
        # čárkovaná: posun proti okraji
        best=None
        sc=[]
        for w in np.arange(1.1,2.2,.1):
            i=np.clip(np.round((kk-w+6)/.1).astype(int),5,len(o)-6);sc.append((r[np.arange(len(t)),i].mean(),w))
        w=max(sc)[1];i=np.clip(np.round((kk-w+6)/.1).astype(int),5,len(o)-6);z=np.maximum.reduce([r[np.arange(len(t)),i+a] for a in(-1,0,1)]);z=uf(z,5)
        for a0 in range(0,len(t),900):
            zz=z[a0:a0+900];tt=t[a0:a0+900]
            if len(zz)<250:continue
            bp=max(((np.where(((tt-ph)%T)<T*.5,1,-1)*(zz-zz.mean())).mean(),T,ph) for T in (4.5,) for ph in np.arange(0,T,.2))
            if bp[0]>2.4:print('profil',[round(float(zz[((tt-bp[2])%bp[1]//.25)==q].mean()),1) for q in range(18)])
            print(e[0],round(a0/10),'okraj',kr[a0//10:(a0+900)//10:15].round(1),'odstup',round(w,1),'perioda',round(bp[1],2),'síla',round(bp[0],2));OUT.append((c,n,t,kk,w,a0,min(a0+900,len(t)),bp))
if 'zapis' in sys.argv:
    N=json.load(open(F+'zlin_znaceni.json'))
    def cr(wd,P):Q=np.round(np.array(P)*20).astype(int);N['l'].append([wd,int(Q[0,0]),int(Q[0,1]),*np.diff(Q,axis=0).ravel().tolist()])
    for c,n,t,kk,w,a,b,bp in OUT:
        ix=np.r_[np.arange(a,b-1,60),b-1];cr(36,c[ix]+n[ix]*kk[ix,None]);T=4.5;ph=(bp[2]+T/4-1.5)%T;x=ph
        while x<t[b-1]:
            if x>=t[a]:
                i0=int(x*10);i1=min(int((x+3)*10),b-1)
                if i1-i0>5:cr(24,[c[i0]+n[i0]*(kk[i0]-w),c[i1]+n[i1]*(kk[i1]-w)])
            x+=T
    json.dump(N,open(F+'zlin_znaceni.json','w'),separators=(',',':'));print(len(N['l']))
