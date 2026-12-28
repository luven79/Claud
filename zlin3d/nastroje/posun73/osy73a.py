import pickle,json,numpy as np
from scipy.ndimage import uniform_filter1d
P={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))};R=pickle.load(open('osy73.pkl','rb'));O=np.arange(-9,9.01,.5);out={}
from collections import defaultdict
st=defaultdict(lambda:[0,0,0,0,0,0])
for k,t,E,H,dob in R:
    n=11;h=uniform_filter1d(H.astype('f4'),n,axis=0,mode='nearest');d=uniform_filter1d(dob.astype('f4'),n,axis=0,mode='nearest');p=h/np.maximum(d,.01);ok=d>.45;m=18;A=np.full(len(t),np.nan);B=A.copy()
    for r in range(len(t)):
        q=p[r];o=ok[r];c=None
        for s in range(0,7):              # nejbližší zpevněný bod do 3 m
            for i in((m+s,m-s)):
                if o[i] and q[i]>.55:c=i;break
            if c is not None:break
        if c is None:continue
        a=c
        while a>0 and o[a-1] and q[a-1]>.5:a-=1
        b=c
        while b<36 and o[b+1] and q[b+1]>.5:b+=1
        if a==0 or b==36 or not o[a-1] or not o[b+1]:continue   # okraj nevidět
        ia=O[a]-.5*(q[a]-.5)/max(q[a]-q[a-1],.01);ib=O[b]+.5*(q[b]-.5)/max(q[b]-q[b+1],.01);A[r]=ia;B[r]=ib
    out[k]=(t,A,B);c=P[k][1];g=np.isfinite(A);s=st[c];s[0]+=len(t);s[1]+=g.sum()
    if g.any():
        sh=(A+B)[g]/2;w=(B-A)[g];s[2]+=(abs(sh)>.6).sum();s[3]+=(abs(sh)>1).sum();s[4]+=(w-(P[k][2] or 0)>1).sum();s[5]+=(w-(P[k][2] or 0)<-1).sum()
pickle.dump(out,open('osy73b.pkl','wb'))
print('třída  m, změřeno, posun>.6, >1, širší o 1 m, užší o 1 m')
for c,s in sorted(st.items(),key=lambda x:-x[1][0]):print(c,s)
