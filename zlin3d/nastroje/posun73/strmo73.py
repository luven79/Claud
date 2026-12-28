"""strmo73.py – auta na hraně v modelu: nejbližší místo do 2,4 m, kde kola stojí na rovině, na zpevněné ploše a mimo jiná auta; jinak vyřadit."""
import json,numpy as np,sys
Q=json.load(open('strm_in.json'));R=json.loads(json.loads(open('strmo.txt').read()[5:]));f='/home/user/Claud/zlin3d/zlin_auta.json';J=json.load(open(f));A=np.array(J['a']).reshape(-1,4);T=np.load('sv/u/trida3.npy',mmap_mode='r');M=np.load('hrM.npy',mmap_mode='r');pr=[];ps=0
def tv(x,z):
    t=T[int((z+6800)/.4),int((x+7260)/.4)];g=M[int((z+6800)*2),int((x+7250)*2)] if x>-7250 else 0;return t in(2,3) or (t==0 and g==0)
for (x,z,an),r in zip(Q,R):
    k=np.flatnonzero((abs(A[:,0]/10-x)<.06)&(abs(A[:,1]/10-z)<.06))
    if not len(k):continue
    k=k[0];B=A[(abs(A[:,0]/10-x)<8)&(abs(A[:,1]/10-z)<8)];B=B[(B[:,0]!=A[k,0])|(B[:,1]!=A[k,1])];an=np.radians(an);c,s=np.cos(an),np.sin(an);best=None
    for X,Z,sl in r:
        d=np.hypot(X-x,Z-z)
        if sl>11 or d>2.45:continue
        if not all(tv(X+c*u-s*v,Z+s*u+c*v) for u in(-1.7,0,1.7) for v in(-.8,.8)):continue
        if len(B):
            dx,dz=B[:,0]/10-X,B[:,1]/10-Z;u=dx*c+dz*s;v=-dx*s+dz*c
            if ((abs(u)<4.3)&(abs(v)<2.0)).any():continue
        if best is None or d<best[0]:best=(d,X,Z,sl)
    if best:A[k,0]=round(best[1]*10);A[k,1]=round(best[2]*10);ps+=1
    else:pr.append(k)
print('posunuto',ps,'vyřazeno',len(pr),[(A[k,:2]/10).round().tolist() for k in pr]);A=np.delete(A,pr,0);J['a']=A.ravel().tolist();json.dump(J,open(f,'w'),separators=(',',':'));print(len(A))
