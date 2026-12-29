"""stan83.py – čáry stání z ortofota: řady z cst.json (hledání) se po čarách ověří (úzká světlá čára, z obou stran stejný povrch),
prodlouží o další ověřené čáry, délka se měří z průměru řady; podélné čáry řad (okraj, střed) zvlášť. Výstup stan83.json"""
import json,numpy as np,sys
ns={};sys.argv=['cst.py'];exec(open('cst.py').read().split("if __name__")[0],ns);D,ID=ns['D'],ns['ID']
def smp(X,Z):
    i=np.floor(X/250).astype(int);j=np.floor(Z/250).astype(int);o=np.zeros(X.shape)
    for a in np.unique(i):
        for b in np.unique(j):
            m=(i==a)&(j==b);n=ID.get((int(a),int(b)))
            if n is None or not m.any():continue
            u=np.clip((X[m]-a*250)*4-.5,0,998.99);v=np.clip((Z[m]-b*250)*4-.5,0,998.99);p=u.astype(int);q=v.astype(int);f=u-p;g=v-q;T=D[n].astype('f4').mean(2) if 0 else D[n]
            G=lambda y,x:T[y,x].astype('f4').mean(1);o[m]=(G(q,p)*(1-f)+G(q,p+1)*f)*(1-g)+(G(q+1,p)*(1-f)+G(q+1,p+1)*f)*g
    return o
s=np.arange(-7,7.01,.25);nn=np.arange(-1.25,1.26,.125);
import cv2
M=np.load('hrM.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r')
def dlz(x,z):
    i=int((z+6800)*2);j=int((x+7250)*2);q=(np.asarray(M[i-3:i+4,j-3:j+4])==0)&(np.asarray(B[i-3:i+4,j-3:j+4])==0);return q.mean()>.5 if q.size else False
def pro(C,u,v,ss,nmax=.7):
    """pro středy C a směr (u,v): kontrast podél čáry, hladkost okolí, posun hřebene, šířka"""
    C=np.atleast_2d(C);X=C[:,0,None,None]+ss[None,:,None]*u-nn[None,None]*v;Z=C[:,1,None,None]+ss[None,:,None]*v+nn[None,None]*u;L=np.log(smp(X,Z)+8);R=[]
    c=abs(ss)<1.8 if len(ss)>16 else np.ones(len(ss),bool)
    for l in L:
        m=l[c].mean(0);b=int(np.argmax(np.where(abs(nn)<=nmax,m,-9)));b=int(np.clip(b,6,len(nn)-7));l=l[:,b-6:b+7];ce=l[:,5:8].mean(1);le=l[:,0:3].mean(1);pr=l[:,10:13].mean(1);cn=np.minimum(ce-le,ce-pr)
        p=l[c].mean(0);p=p-(p[0]+p[12])/2;w=(p>p[6]*.5).sum()*.125
        q=(float((cn[c]>.02).mean()),float(np.median(cn[c])),float(le[c].std()+pr[c].std())/2,float(abs(np.median(le[c])-np.median(pr[c]))))
        R.append((cn,q[0]>.75 and q[1]>.025 and q[2]<.14 and q[3]<.18,q,nn[b],w))
    return R
O=json.load(open('cst_a.json'));V=[]
VOL=lambda r:r[1] or (r[2][0]>.55 and r[2][1]>.014 and r[2][2]<.16 and r[2][3]<.2 and abs(r[3])<=.38)   # mírnější práh uvnitř potvrzené řady
for k,o in enumerate(O):
    P=np.array([q[:4] for q in o[8]]);a=np.arctan2(P[:,3],P[:,2]);a0=.5*np.arctan2(np.sin(2*a).mean(),np.cos(2*a).mean());u,v=np.cos(a0),np.sin(a0)
    t=-P[:,0]*v+P[:,1]*u;w=P[:,0]*u+P[:,1]*v;t0=t.mean();A=np.c_[t-t0,np.ones(len(t))];ok=np.ones(len(t),bool)
    for _ in range(3):
        c=np.linalg.lstsq(A[ok],w[ok],rcond=None)[0];r=w-A@c;n_=abs(r)<=max(.8,np.median(abs(r))*2.5)
        if n_.sum()<3:break
        ok=n_
    f=lambda t_:(lambda ww:np.c_[ww*u-t_*v,ww*v+t_*u])((t_-t0)*c[0]+c[1])
    R=pro(f(t),u,v,s);g=np.array([r[1] for r in R])
    if g.sum()<3:continue
    tg=np.sort(t[g]+np.array([r[3] for r in R])[g]);d=np.diff(tg);d=d[(d>2.1)&(d<3.6)];st=float(np.median(d)) if len(d) else o[3]
    # rozteč zpřesnit
    n=np.round((tg-tg[0])/st)
    if n.max()>0:
        q=np.polyfit(n,tg,1);
        if 2.1<q[0]<3.6:st=float(q[0])
    T=list(tg);typ=[1]*len(T)
    for sg in(1,-1):                                            # prodloužení řady
        e=tg[-1] if sg>0 else tg[0];mis=0
        while mis<4:
            e+=sg*st;r=pro(f(np.array([e])),u,v,s,.45)[0]
            if VOL(r):
                e+=r[3];mis=0
                if min(abs(np.array(T)-e))>1.2:T.append(e);typ.append(1)
            else:mis+=1
    T=np.array(T);o_=np.argsort(T);T=T[o_]
    m_=[]                                                       # mezery uvnitř řady: čára schovaná mezi auty
    for a_,b_ in zip(T[:-1],T[1:]):
        nn_=round((b_-a_)/st)
        if 2<=nn_<=9 and abs((b_-a_)/nn_-st)<.12:
            for h_ in range(1,nn_):m_.append(a_+(b_-a_)*h_/nn_)
    H=[]
    if m_:
        for x_,r in zip(m_,pro(f(np.array(m_)),u,v,s,.3)):
            if VOL(r):T=np.append(T,x_+r[3])
            elif r[2][2]>.16 or r[2][3]>.22:H.append(x_)              # okolí není hladké = auta
    T=np.sort(T);RR=pro(f(T),u,v,s);CC=np.array([r[0] for r in RR]);m=np.median(CC,0);th=.4*np.median(m[abs(s)<1.5]);i0=i1=len(s)//2
    if th<=0:continue
    while i0>0 and (m[i0-1]>th or (i0>1 and m[i0-2]>th)):i0-=1
    while i1<len(s)-1 and (m[i1+1]>th or (i1<len(s)-2 and m[i1+2]>th)):i1+=1
    e0,e1=float(s[i0]),float(s[i1]);wd=float(np.median([r[4] for r in RR]))
    V.append(dict(k=k,u=float(u),v=float(v),t0=float(t0),c=[float(x) for x in c],T=[float(x) for x in T],H=[float(x) for x in H],e=(e0,e1),st=st,w=wd,kn=float(np.median([r[2][1] for r in RR]))))
print('řad',len(V),'čar',sum(len(q['T']) for q in V),'schovaných',sum(len(q['H']) for q in V));print(np.percentile([q['e'][1]-q['e'][0] for q in V],[5,25,50,75,95]),np.percentile([q['w'] for q in V],[5,50,80,95]))
json.dump(V,open('stan83.json','w'))
