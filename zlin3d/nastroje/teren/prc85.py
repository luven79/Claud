import json,numpy as np
from scipy.spatial import cKDTree
rd=lambda f:np.array(json.loads(json.loads(open(f).read()[5:]))[0],float).reshape(-1,7)
b=rd('pric_69.txt');a=rd('pric_82.txt');d,i=cKDTree(a[:,2:4]).query(b[:,2:4],distance_upper_bound=.3);ok=np.isfinite(d)&(a[np.minimum(i,len(a)-1),0]==b[:,0]);D=np.abs(b[ok,4])-np.abs(a[i[ok],4]);print('horší >3 %',(D>30).sum(),'lepší',(D<-30).sum())
q=np.where(ok)[0][np.argsort(-D)[:12]];[print(int(b[k,0]),int(b[k,1]),b[k,2],b[k,3],a[i[k],4]/10,'->',b[k,4]/10) for k in q]
