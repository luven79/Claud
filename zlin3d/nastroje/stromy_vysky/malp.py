import json,numpy as np
from collections import Counter
r=lambda f:json.loads(json.loads(open(f).read()[5:]))
d,rd=r('mal_d.txt');t,rt=r('mal_t.txt');print(len(d),len(t))
K=lambda q:(q[1],q[2],q[3])
T={K(q):q for q in t};n=0;df=[];sh=[]
for q in d:
    p=T.get(K(q))
    if p is None:n+=1;continue
    if p[0]!=q[0]:sh.append((q[0],p[0]))
    if p[4]!=q[4] or abs(p[5]-q[5])>.3:df.append((q,p))
print('na telefonu chybí',n,'jiné číslo',len(sh),sh[:3],sh[-2:]);print('jiný styl/výška',len(df));print(Counter((a[4],b[4]) for a,b in df).most_common(12))
for a,b in df[:40]:print(a,b[:1]+b[4:6])
m=[q for q in d if q[3]<70 and q[4] not in('house','shed','brick','velpr','halaW','garaz')]
print('malé',len(m),Counter((q[4],q[6]) for q in m).most_common(40))
json.dump(m,open('mal_m.json','w'))
P=[(q[0],q[2],np.array(q[3]).reshape(-1,2)) for q in rd]
seg=[(i,w,a[k],a[k+1]) for i,w,a in P for k in range(len(a)-1)];print('široké pěší',len(P),len(seg));C=[]
for a in range(len(seg)):
    ia,wa,p,q=seg[a];u=q-p;L=np.hypot(*u)
    if L<4:continue
    u=u/L;c=(p+q)/2
    for ib,wb,r_,s in seg[a+1:]:
        if ib==ia:continue
        v=s-r_;l2=np.hypot(*v)
        if l2<4:continue
        v=v/l2
        if abs(u@v)<.95:continue
        e=(r_+s)/2-c;off=abs(e@np.array([-u[1],u[0]]));al=abs(e@u)
        if al<(L+l2)/2*.6 and 1<off<(wa+wb)/2+.3:C.append((ia,ib,round(c[0]),round(c[1]),wa,wb,round(off,1)))
print(len(C));print(C[:60])
