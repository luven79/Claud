import json,numpy as np
rd=lambda f:np.array(json.loads(json.loads(open(f).read()[5:]))[0],float).reshape(-1,7)
a,b=rd('pric_80a.txt'),rd('pric_69.txt');d=np.abs(b[:,4])-np.abs(a[:,4])
for k in(1,2,3):
    m=a[:,1]==k;print(k,'horší >3 %',(d[m]>30).sum(),'lepší',(d[m]<-30).sum())
for i in np.argsort(-d)[:12]:print(int(b[i,0]),int(b[i,1]),b[i,2],b[i,3],a[i,4]/10,b[i,4]/10)
