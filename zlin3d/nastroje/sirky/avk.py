import json,numpy as np,cv2,sys
from asfo import dl
AV=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'))['av'];T=[]
for q in map(int,sys.argv[2:]):
    r=np.array(AV[q][1],float).reshape(-1,2);c=(r.min(0)+r.max(0))/2;h=min(max((r.max(0)-r.min(0)).max()/2+6,14),70);n=380;k=n/(2*h);X,Z=np.meshgrid(c[0]-h+(np.arange(n)+.5)/k,c[1]-h+(np.arange(n)+.5)/k);o=np.zeros((n,n,3),'u1');A=np.floor(X/250).astype(int);B=np.floor(Z/250).astype(int)
    for a,b in {(u,v) for u,v in zip(A.ravel(),B.ravel())}:
        m=(A==a)&(B==b);im=dl(a,b)
        if im is not None:o[m]=im[np.clip(((Z-b*250)*4).astype(int),0,999)[m],np.clip(((X-a*250)*4).astype(int),0,999)[m]]
    cv2.polylines(o,[np.round((r-c+h)*k*16).astype('i4')],True,(0,0,255),1,shift=4);cv2.putText(o,f'{q} {AV[q][0][:4]} {c[0]:.0f},{c[1]:.0f}',(4,14),0,.45,(0,255,255),1);T.append(o)
while len(T)%6:T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[k:k+6]) for k in range(0,len(T),6)]))
