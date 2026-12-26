import json,numpy as np
rd=lambda f:json.loads(json.loads(open(f).read()[5:]))
for o in rd('avo.txt'):print(o['id'],o['n'],o['v'],o['k'],'v asfaltu',len(o['a'])//3,o['a'][:6])
A=rd('avv.txt')['o'];B=[]
for i,p in enumerate(A):
    p=np.array(p,float).reshape(-1,7)
    if len(p):
        q=np.abs(p[:,3]+p[:,4]-2*p[:,2]);w=np.abs(p[:,5]+p[:,6]-2*p[:,2]);s=np.hypot(p[:,3]-p[:,4],p[:,5]-p[:,6])/4
        for k in range(len(p)):B.append((i,p[k,0],p[k,1],max(q[k],w[k]),s[k]))
B=np.array(B);print(len(B),'bodů; zlom 2 m >10 cm',(B[:,3]>10).sum(),'>20',(B[:,3]>20).sum(),'sklon >10 %',(B[:,4]>10).sum(),'>15',(B[:,4]>15).sum())
o=B[np.argsort(-B[:,3])][:300];s=[]
for b in o:
    if all(np.hypot(b[1]-c[1],b[2]-c[2])>25 for c in s):s.append(b)
print([(int(b[0]),int(b[1]),int(b[2]),int(b[3]),int(b[4])) for b in s[:25]])
