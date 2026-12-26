# sirs.py : ulice, které jsou ve skutečnosti širší než v modelu (asfalt stejné barvy až k zeleni) -> sirs.json
import json,numpy as np,re
q=np.load('sir.npz');K=q['k'];S=q['s'];P=q['P'];kn,gn=q['kn'],q['gn'];sm=q['sm'].astype('f4');eg=q['eg'];O=np.arange(-10,10.01,.25)
C=json.loads(json.loads(open('cst2.txt').read()[5:]));Z='/home/user/Claud/zlin3d/';si=json.load(open(Z+'zlin_sirky.json'))
from scipy.spatial import cKDTree
FP=[]
for c in C:
    if c[1] in('footway','path','cycleway','pedestrian','steps'):
        l=np.array(c[4],float).reshape(-1,2)
        for a,b in zip(l,l[1:]):n=max(2,int(np.hypot(*(b-a)))+1);FP.append(a+(b-a)*np.linspace(0,1,n)[:,None])
FT=cKDTree(np.vstack(FP));RP=[];RI=[]
for c in C:
    if c[1] not in('footway','path','cycleway','pedestrian','steps','rail'):
        l=np.array(c[4],float).reshape(-1,2)
        for a,b in zip(l,l[1:]):n=max(2,int(np.hypot(*(b-a)))+1);RP.append(a+(b-a)*np.linspace(0,1,n)[:,None]);RI+=[c[0]]*n
RT=cKDTree(np.vstack(RP));RI=np.array(RI);W={c[0]:c for c in C};src=open('r51_vydano.html').read();RUC=set(re.findall(r'D\.r\[(\d+)\]',src))|set(re.findall(r'ri===(\d+)',src))
R=[];co=np.abs(O)<=1.2
for k in np.unique(K):
    m=np.flatnonzero(K==k)
    if len(m)<6:continue
    # šířka v modelu: nejbližší cesta v modelu
    d,i=RT.query(P[m,:2]);u,n=np.unique(RI[i],return_counts=True);r=W[u[n.argmax()]]
    if n.max()<.8*len(m) or str(r[0]) in RUC:continue
    w=r[2] or 5;ref=np.array([np.median(sm[j][co&kn[j]]) if (co&kn[j]).sum()>3 else np.nan for j in m]);L=np.full((len(m),2),np.nan)
    for a,j in enumerate(m):
        if not np.isfinite(ref[a]):continue
        s=sm[j]/ref[a];good=kn[j]&~gn[j]&(abs(s-1)<.13)&(eg[j]<.05)
        for sd in(0,1):
            idx=np.arange(40,81) if sd else np.arange(40,-1,-1);g=good[idx];b=0;e=None
            for t,v in enumerate(g):
                b=0 if v else b+1
                if b>=3:e=t-2;break
            if e is None:continue
            nx=idx[min(e+1,40):min(e+7,41)]
            if gn[j][nx].mean()>.5:L[a,sd]=e*.25   # hned za asfaltem je zeleň
    both=L.sum(1);ok=np.isfinite(both)
    if ok.sum()<max(4,.25*len(m)):continue
    T=np.median(both[ok]);iq=np.subtract(*np.percentile(both[ok],(75,25)));of=np.median((L[:,1]-L[:,0])[ok])/2;fd=FT.query(P[m,:2])[0]
    if T>w+1.1 and iq<1.6 and T<13:R.append((round(float((T-w)*len(m)*2)),k,r[0],r[1],r[3],round(float(w),1),round(float(T),1),round(float(of),1),round(float(iq),1),len(m)*2,round(float((fd<T/2+1).mean()),2),round(float(ok.mean()),2),np.round(P[m[len(m)//2],:2]).astype(int).tolist()))
R.sort(key=lambda r:-r[0]);json.dump(R,open('sirs.json','w'),ensure_ascii=False);print(len(R),'ulic',sum(r[9] for r in R),'m');[print(r) for r in R[:60]]
