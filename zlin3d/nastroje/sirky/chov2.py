# které doplněné chodníky u obrubníku jsou na ortofotu doložené: pruh 1,2-3,5 m jiné barvy než vozovka, nezelený, bez aut, s koncem
import numpy as np,sys,warnings;warnings.simplefilter('ignore')
Z=np.load('chov.npz');Q,O,R,ok,h=[Z[k] for k in('Q','O','RGB','ok','h')];n=len(Q)
key=(Q[:,0]*4+(Q[:,2]>0)).astype(int);o=np.lexsort((Q[:,1],key));Q,R,ok,h,key=Q[o],R[o].astype('f4'),ok[o],h[o],key[o]
sm=R.sum(2);eg=(2*R[...,1]-R[...,0]-R[...,2])/np.maximum(sm,1);wa=(R[...,0]-R[...,2])/np.maximum(sm,1);kn=ok&(sm>210)&(h<1.3);del R
c=(O>-4.2)&(O<-1.4);nm=lambda v,m:np.nanmedian(np.where(m,v,np.nan),axis=1)
f=kn[:,c].sum(1)>3;A0=np.where(f,nm(sm[:,c],kn[:,c]),np.nan);W0=np.where(f,nm(wa[:,c],kn[:,c]),np.nan)
kn&=f[:,None];rs=np.where(kn,sm/A0[:,None],np.nan).astype('f4');rw=np.where(kn,wa-W0[:,None],np.nan).astype('f4');eg=np.where(kn,eg,np.nan).astype('f4')
D=np.arange(-5,6);sk=np.zeros(n,'f4');Wd=np.zeros(n,'f4');inf=np.zeros(n,'f4')
for a in range(0,n,8000):
    k=np.arange(a,min(n,a+8000));J=np.clip(k[:,None]+D,0,n-1);gd=(key[J]==key[k][:,None])&(abs(Q[J,1]-Q[k,1][:,None])<=10)
    x=np.where(gd[...,None],rs[J],np.nan);g=np.isfinite(x).sum(1)>=np.maximum(3,.35*gd.sum(1))[:,None]
    p=np.nanpercentile(x,[25,50,75],axis=1);s_=np.where(g,p[1],np.nan);sp=np.where(g,p[2]-p[0],np.nan)
    w_=np.where(g,np.nanmedian(np.where(gd[...,None],rw[J],np.nan),axis=1),np.nan);e_=np.where(g,np.nanmedian(np.where(gd[...,None],eg[J],np.nan),axis=1),np.nan);gr=e_>.035
    best=np.zeros(len(k),'f4')
    for i0 in np.flatnonzero((O>=-1.5)&(O<=1.6)):
        for wd in(5,6,7,8,9,10,12,14):
            j=slice(i0,i0+wd)
            if i0+wd+5>=len(O):continue
            S=s_[:,j];md=np.nanmedian(S,1);mw=np.nanmedian(w_[:,j],1);hom=np.nanmax(abs(S-md[:,None]),1)
            bad=(np.isnan(S).mean(1)>.2)|gr[:,j].any(1)|~(hom<=.13)
            vn=slice(i0-5,i0-1);vv=abs(np.nanmedian(s_[:,vn],1)-md)/.07+abs(np.nanmedian(w_[:,vn],1)-mw)/.015
            kv=slice(i0+wd+1,i0+wd+5);T=s_[:,kv];out=np.where(np.isnan(T),1,gr[:,kv]|(abs(T-md[:,None])>.1)|(abs(w_[:,kv]-mw[:,None])>.02)).mean(1)
            v=np.minimum(vv,4)-3*np.nanmedian(sp[:,j],1)-hom*4;v=np.where(bad|(out<.6)|np.isnan(v),0,v);u=v>best;best[u]=v[u];Wd[k[u]]=wd*.25;inf[k[u]]=O[i0]
    sk[k]=best
np.savez('chov2.npz',Q=Q,sk=sk,W=Wd,inf=inf);print(np.percentile(sk,[10,25,50,75,90]),[(t,float((sk>t).mean().round(3))) for t in(.5,.8,1.1,1.5,2,2.5,3)])
