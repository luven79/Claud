"""Skutečné okraje asfaltu ulic z podrobného ortofota (příčné profily po 2 m, medián podél ulice)."""
import json,sys,numpy as np
from multiprocessing import Pool
from collections import defaultdict
import autg_f as g
U=[o for o in json.load(open('uzke.json'))];C={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))};S=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))
H=defaultdict(float);
for o in U:
    if 1<=o[0]:H[o[2]]+=o[1]
def dl(p):q=np.array(p[4]).reshape(-1,2);return np.hypot(*np.diff(q,axis=0).T).sum()
K=[k for k,v in H.items() if C[k][1] in('residential','unclassified','tertiary') and C[k][4][0]>-7000 and v>.35*dl(C[k]) and dl(C[k])>=24]
def osa(p,kr=1.5):
    q=np.array(p[4],'f8').reshape(-1,2);D=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,D>.01]];D=np.hypot(*np.diff(q,axis=0).T);s=np.r_[0,np.cumsum(D)];t=np.arange(kr/2,s[-1],kr);j=np.clip(np.searchsorted(s,t)-1,0,len(D)-1);u=(np.diff(q,axis=0)/D[:,None])[j];return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])],u,t,s[-1]
OF=np.arange(-11,11.01,.25)
def prof(k):
    p=C[k];X,u,t,L=osa(p);n=np.c_[-u[:,1],u[:,0]];R=np.full((len(X),len(OF),3),np.nan)
    for a in range(0,len(X),12):
        x=X[a:a+12];c=(x.min(0)+x.max(0))/2;r=max(x.max(0)-x.min(0))/2+12;px=int(r*2*8);im=np.asarray(g.vyr(c[0],c[1],r,px),'f4')
        P=x[:,None]+n[a:a+12,None]*OF[None,:,None];i=((P-(c-r))*8).astype(int);i=np.clip(i,0,px-1);v=im[i[...,1],i[...,0]];R[a:a+12]=v
    e=p[2]/2;cen=np.abs(OF)<e*.6;ref=np.nanmedian(R[:,cen],1)          # barva vozovky v každém řezu
    lum=R.mean(2);lr=ref.mean(1)[:,None]
    ch=(R-lum[...,None])/np.maximum(lum,20)[...,None]-((ref-lr)/np.maximum(lr,20))[:,None]
    d=np.abs(ch).max(2);rat=lum/np.maximum(lr,8)
    ok=(d<.10)&(rat>.72)&(rat<1.3)|(d<.13)&(rat>.25)&(rat<=.72)|(d<.13)&(rat<3.2)&(rat>=1.3)&(lr<62)      # stejná barva, stín na světlé, světlo na stinné
    ok&=lum>3;f=ok.mean(0);ff=np.convolve(f,np.ones(3)/3,'same');out=[]
    for sd in(-1,1):
        o=OF*sd;I=np.argsort(o);I=I[o[I]>=e*.6];b=e*.6;mi=0
        for i in I:
            if ff[i]>=.52:b=o[i]+.12;mi=0
            else:
                mi+=1
                if mi>5:break
        out.append(round(float(b),2))
    return k,out,round(float(L),1),[round(float(v),2) for v in f[::2]]
if __name__=='__main__':
    K.sort(key=lambda k:(C[k][4][0]//250,C[k][4][1]//250));print(len(K))
    with Pool(4) as P:R=P.map(prof,K,chunksize=8)
    json.dump(R,open('sirs.json','w'));z=[(k,C[k][3],C[k][2],a,b,round(a+b,1),L) for k,(a,b),L,_ in R];z.sort(key=lambda q:-(q[5]-q[2])*q[6]);print(sum(1 for q in z if q[5]>q[2]+.8),sum(q[6] for q in z if q[5]>q[2]+.8))
    for q in z[:40]:print(q)
