"""kolb.py – barva štěrkového lože a svahů podle ortofota po 20 m trati → klíč kb v zlin_sirky.json: {číslo trati: 'rrggbbRRGGBB…'} (lože, svah)"""
import json,numpy as np,osy73m as M
from scipy.ndimage import gaussian_filter1d as g1
M.init();R=json.loads(json.loads(open('cst.txt').read()[5:]));Z='/home/user/Claud/zlin3d/zlin_sirky.json';D=json.load(open(Z));o={};al=[]
T=np.array([114,112,107.]);RF=np.array([168,153,142.])
def rada(x,z,t,W,n):
    s=[]
    for w in W:
        c=M.smp(x-t[:,1]*w,z+t[:,0]*w).astype(float);v=c.mean(1);c[(c[:,2]>c[:,0]+2)|(v<62)|(v>175)|(c[:,1]>c[:,0]+4)]=np.nan;s.append(c)
    s=np.stack(s,1);q=[]
    for k in range(n):
        a=s[k*20:(k+1)*20].reshape(-1,3);a=a[~np.isnan(a[:,0])];q.append(np.median(a,0) if len(a)>25 else [np.nan]*3)
    q=np.array(q);m=~np.isnan(q[:,0])
    if not m.any():return None
    i=np.arange(n);q=np.stack([np.interp(i,i[m],q[m,k]) for k in range(3)],1);return g1(q,1.5,axis=0,mode='nearest')
for r in R:
    if r[1]!='rail':continue
    p=np.array(r[4],float).reshape(-1,2);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(1,int(np.ceil(d[-1]/20)))
    s=np.minimum(np.arange(n*20)+.5,d[-1]);x=np.interp(s,d,p[:,0]);z=np.interp(s,d,p[:,1]);e=np.minimum(s+1,d[-1]);b=np.maximum(e-2,0);t=np.c_[np.interp(e,d,p[:,0])-np.interp(b,d,p[:,0]),np.interp(e,d,p[:,1])-np.interp(b,d,p[:,1])];t/=np.hypot(*t.T)[:,None]+1e-9
    a=rada(x,z,t,(-1.6,-1.2,-.4,0,.4,1.2,1.6),n);b=rada(x,z,t,(-2.6,-2.1,2.1,2.6),n)
    if a is None:a=np.tile([112,99,93.],(n,1))
    if b is None:b=a
    f=lambda c:np.clip(T*(c/RF)**1.5*.95,[44,40,37],[104,98,92]).round().astype(int)
    A,B=f(a),f(b);al+=A.tolist();o[str(r[0])]=''.join('%02x%02x%02x%02x%02x%02x'%(*u,*v) for u,v in zip(A,B))
D['kb']=o;json.dump(D,open(Z,'w'),separators=(',',':'),ensure_ascii=False);print(len(o),sum(map(len,o.values())),np.percentile(al,[5,50,95],0).round().tolist())
