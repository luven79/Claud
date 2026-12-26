import json,cv2,numpy as np
J=json.loads(json.loads(open('t.out').read()[5:]));o=[]
for i,r in J:
    r=np.array(r).reshape(-1,2);c=r.mean(0);h=max(np.ptp(r,axis=0))/2+5;k=460/(2*h);n=460
    X,Z=np.meshgrid(c[0]-h+(np.arange(n)+.5)/k,c[1]-h+(np.arange(n)+.5)/k);im=np.zeros((n,n,3),'u1');A=np.floor(X/250).astype(int);B=np.floor(Z/250).astype(int)
    for a,b in {(u,v) for u,v in zip(A.ravel(),B.ravel())}:
        t=cv2.resize(cv2.imread(f'hi/{a}_{b}.jpg'),(2000,2000));m=(A==a)&(B==b);im[m]=t[np.clip(((Z-b*250)*8).astype(int),0,1999)[m],np.clip(((X-a*250)*8).astype(int),0,1999)[m]]
    cv2.polylines(im,[np.round((r-c+h)*k).astype('i4')],True,(0,0,255),1);cv2.putText(im,f'{i} {2*h:.0f}m',(5,18),0,.6,(0,255,255),2);o.append(im)
o+=[o[0]*0]*(-len(o)%5);cv2.imwrite('xx.png',np.vstack([np.hstack(o[k:k+5]) for k in range(0,len(o),5)]))
