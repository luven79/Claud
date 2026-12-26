import numpy as np,cv2,sys
sys.path.insert(0,'.')
from asfo import dl
O=np.load('trpas.npy').astype(bool);r=np.random.default_rng(int(sys.argv[1]));j,i=np.nonzero(O);T=[]
G=None
for q in r.permutation(len(i))[:24]:
    cx=-7250+2*i[q]+1;cz=-6800+2*j[q]+1;h=22;n=380;k=n/(2*h);X,Z=np.meshgrid(cx-h+(np.arange(n)+.5)/k,cz-h+(np.arange(n)+.5)/k);o=np.zeros((n,n,3),'u1');A=np.floor(X/250).astype(int);B=np.floor(Z/250).astype(int)
    for a,b in {(u,v) for u,v in zip(A.ravel(),B.ravel())}:
        m=(A==a)&(B==b);im=dl(a,b);o[m]=im[np.clip(((Z-b*250)*4).astype(int),0,999)[m],np.clip(((X-a*250)*4).astype(int),0,999)[m]]
    m=O[np.clip(((Z+6800)//2).astype(int),0,4999),np.clip(((X+7250)//2).astype(int),0,O.shape[1]-1)].astype('u1')
    c,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(o,c,-1,(0,0,255),1);cv2.putText(o,f'{cx},{cz}',(4,14),0,.45,(0,255,255),1);T.append(o)
cv2.imwrite('xx.png',np.vstack([np.hstack(T[k:k+6]) for k in range(0,24,6)]))
