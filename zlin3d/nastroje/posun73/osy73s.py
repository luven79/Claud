import pickle,json,numpy as np
from PIL import Image,ImageDraw
import osy73m as M
P={p[0]:p for p in M.P};D=pickle.load(open('osy73b.pkl','rb'))
def geo(k,t):
    q=np.array(P[k][4],'f8').reshape(-1,2);d=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,d>.05]];d=np.hypot(*np.diff(q,axis=0).T);s=np.r_[0,np.cumsum(d)];L=s[-1]
    f=lambda a:np.c_[np.interp(a,s,q[:,0]),np.interp(a,s,q[:,1])];u=f(np.minimum(t+1.5,L))-f(np.maximum(t-1.5,0));u/=np.hypot(*u.T)[:,None];return f(t),np.c_[-u[:,1],u[:,0]]
if __name__=='__main__':
    for cl in(('footway',),('residential','tertiary'),('service',)):
        N=[];V=[];X=[]
        for k,(t,A,B) in D.items():
            if P[k][1] not in cl:continue
            g=np.isfinite(A);
            if g.sum()<5:continue
            c,n=geo(k,t[g]);N.append(n);V.append((A+B)[g]/2);X.append(c)
        N=np.vstack(N);V=np.hstack(V);X=np.vstack(X);
        for nm,m in(('vše',X[:,0]<9e9),('západ',X[:,0]<-3500),('střed',abs(X[:,0])<2000)):
            v=np.linalg.lstsq(N[m],V[m],rcond=None)[0];r=V[m]-N[m]@v;print(cl[0],nm,m.sum(),'systematický posun x,z',v.round(2),'abs medián',np.median(abs(V[m])).round(2),'zbytek',np.median(abs(r)).round(2))
    M.init();rng=np.random.default_rng(3);S=[]
    for k,(t,A,B) in D.items():
        if P[k][1]!='footway':continue
        g=np.isfinite(A)&(abs(A+B)/2>1)
        if g.sum()>25:S.append(k)
    print(len(S));S=list(rng.permutation(S)[:9]);o=Image.new('RGB',(1500,9*170));d=ImageDraw.Draw(o)
    for j,k in enumerate(S):
        t,A,B=D[k];g=np.isfinite(A)&(abs(A+B)/2>1);c0=t[g][len(t[g])//2];t0=max(.5,min(c0-37,t[-1]-75));tt=np.arange(max(t0,.5),min(t0+75,t[-1]),.1);c,n=geo(k,tt);of=np.arange(-8,8,.1);im=M.smp(c[:,0,None]+n[:,0,None]*of,c[:,1,None]+n[:,1,None]*of)
        im=np.nan_to_num(im).transpose(1,0,2);im=(np.clip((im/255)**.7,0,1)*255).astype('u1');I=Image.fromarray(im).resize((len(tt)*2,160));o.paste(I,(0,j*170));w=P[k][2]/2
        for y in(-w,w):
            for x in range(0,len(tt)*2,16):d.line((x,j*170+80+y*10,x+7,j*170+80+y*10),fill=(255,230,0))
        for q in np.flatnonzero(np.isfinite(A)&(t>=tt[0])&(t<tt[-1])):
            for v in(A[q],B[q]):x=(t[q]-tt[0])*20;y=j*170+80+v*10;d.rectangle((x-2,y-1,x+2,y+1),fill=(255,0,255))
        d.text((3,j*170+2),f'{k} {P[k][1]} {c[len(c)//2].round()}',fill=(0,255,0))
    o.save('osy73s.jpg',quality=88)
