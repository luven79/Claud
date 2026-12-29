"""bre.py [zapis] – vzdálenost skutečné hladiny (ZABAGED, břehová čára) od okraje polygonu Dřevnice dovnitř; klíč re v zlin_sirky.json (0,1 m, pro body po 5 m)"""
import json,numpy as np,pickle,sys
from shapely import contains_xy,prepare
S='/tmp/claude-0/s/296628641854/scratchpad/'
R=[q for q in json.load(open(S+'reka84/ruby.json')) if len(q['P'])==8356][0];ZP=pickle.load(open(S+'reka84/zp.pkl','rb'));prepare(ZP)
P=np.array(R['P']);a=np.roll(P,1,0);b=np.roll(P,-1,0);e1=P-a;e2=b-P;e1/=np.hypot(*e1.T)[:,None]+1e-9;e2/=np.hypot(*e2.T)[:,None]+1e-9
s=R['s'];n=np.c_[-(e1[:,1]+e2[:,1])*s,(e1[:,0]+e2[:,0])*s];n/=np.hypot(*n.T)[:,None]+1e-9   # dovnitř
t=np.arange(-9,11.01,.1);X=P[:,0,None]+n[:,0,None]*t;Y=P[:,1,None]+n[:,1,None]*t;I=contains_xy(ZP,X,Y)
e=np.full(len(P),np.nan)
for j in range(len(P)):
    if not(-7300<P[j,0]<4080):continue
    w=I[j]
    k=int(np.argmin(np.abs(t-7)))      # u osy řeky (7 m dovnitř)
    if not w[k]:
        c=np.where(w)[0]
        if not len(c):continue
        k=c[np.argmin(np.abs(c-k))]
    while k>0 and w[k-1]:k-=1
    e[j]=t[k]
ok=np.isfinite(e);print('bodů',ok.sum(),'chybí v rozsahu',((P[:,0]>-7300)&(P[:,0]<4080)&~ok).sum(),np.round(np.nanpercentile(e,[0,5,25,50,75,95,100]),1))
ee=np.where(ok,e,3.5);ee=np.clip(ee,-7,6)
m=np.array([np.median(np.take(ee,range(j-1,j+2),mode='wrap')) for j in range(len(ee))]);m=(np.roll(m,1)+2*m+np.roll(m,-1))/4
if 'zapis' in sys.argv:
    p='/home/user/Claud/zlin3d/zlin_sirky.json';J=json.load(open(p));J['re']=[round(float(v)*10) for v in m];json.dump(J,open(p,'w'),separators=(',',':'),ensure_ascii=False);print('zapsáno',len(m))
