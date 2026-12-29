"""ces80.py k n – šířka a poloha pěších cest, cyklostezek a pěšin na ortofotu (narovnaný pruh ±6 m, medián po 16 m) -> ces80_k.json"""
import sys,json,time,numpy as np
import osy73m as M;M.init();k_,n_=int(sys.argv[1]),int(sys.argv[2]);J=json.load(open('cest80.json'));R=[];t0=time.time();o=np.arange(-6,6.01,.25)
def zel(I):
    s=I.sum(-1)+1;eg=(2*I[...,1]-I[...,0]-I[...,2])/s;v=s/3;l=np.log(I+6);ls=1.74*(l[...,1]-l[...,0])+20.8*(l[...,1]-l[...,2])-8.63*l.mean(-1)+35
    w=np.clip((v-42)/20,0,1);return w*np.clip((eg-.035)/.02,-2,2)+(1-w)*np.clip(ls/2,-2,2),v
for i,c,w,ex,l in J[k_::n_]:
    if w<1:continue
    p=np.array(l,float).reshape(-1,2);d=np.hypot(*np.diff(p,axis=0).T);p=p[np.r_[True,d>.05]]
    if len(p)<2:continue
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if s[-1]<10:continue
    t=np.arange(.5,s[-1],1.);q=np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])];g=np.c_[np.interp(t+1.5,s,p[:,0])-np.interp(t-1.5,s,p[:,0]),np.interp(t+1.5,s,p[:,1])-np.interp(t-1.5,s,p[:,1])];g/=np.maximum(np.hypot(*g.T),1e-6)[:,None]
    X=q[:,:1]-g[:,1:]*o;Z=q[:,1:]+g[:,:1]*o
    try:I=M.smp(X,Z)
    except Exception:continue
    I=np.asarray(I,float);ok=np.isfinite(I).all((1,2))&(np.nan_to_num(I).sum((1,2))>0)
    if ok.mean()<.6:continue
    I=np.nan_to_num(I);E,v=zel(I);C=[]
    for a in range(0,len(t),16):
        b=min(len(t),a+16)
        if b-a<7:continue
        m=np.median(E[a:b],0);m=np.convolve(np.r_[m[0],m,m[-1]],[.25,.5,.25],'valid');z=(np.abs(o)<=1.76);j=np.nonzero(z)[0][m[z].argmin()]
        if m[j]>-.4:C.append(None);continue
        x=j
        while x>0 and m[x-1]<0:x-=1
        y=j
        while y<len(o)-1 and m[y+1]<0:y+=1
        if x<4 or y>len(o)-5:C.append(None);continue          # po straně je další zpevněná plocha
        f=lambda a1,b1:o[a1]+.25*(0-m[a1])/((m[b1]-m[a1])or 1);L=o[x]-.25*(m[x]/(m[x]-m[x-1]));H=o[y]+.25*(m[y]/(m[y]-m[y+1]))
        ze=min(m[max(0,x-4):x].mean(),m[y+1:y+5].mean());ag=np.mean([np.mean(E[a:b,x:y+1]<0),np.mean(E[a:b,max(0,x-3):x]>0),np.mean(E[a:b,y+1:y+4]>0)])
        C.append([round(float(L),2),round(float(H),2),round(float(ze),2),round(float(ag),2)])
    R.append([i,c,w,round(s[-1],1),C])
    if time.time()-t0>95:print('čas',i);break
json.dump(R,open(f'ces80_{k_}.json','w'));print(k_,len(R),round(time.time()-t0))
