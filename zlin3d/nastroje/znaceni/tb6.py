import numpy as np,cv2
from tb1 import *
import osy73m as M;M.init()
R=[]
for s0 in range(560,2150,265):
    s,o=np.meshgrid(np.arange(s0,s0+265,1/6),np.arange(-15,14,1/6));s=np.minimum(s,2159)
    X,Z=bod(s.ravel(),o.ravel());f=M.smp(X,Z).reshape(*s.shape,3).astype('f4');d=np.clip(1-f.mean(2,keepdims=True)/90,0,1);f=f*(1-d)+f*np.array([2.4,1.6,1.15])*1.9*d
    im=np.clip(f,0,255).astype('u1')[...,::-1].copy()
    for v in range((s0+9)//10*10,s0+265,10):p=(v-s0)*6;cv2.line(im,(p,0),(p,174 if v%50==0 else 6),(0,255,255),1);cv2.putText(im,str(v),(p+1,16),0,.35,(0,255,255),1)
    for v in(-9,-6,7,10):p=(v+15)*6;cv2.line(im,(0,p),(8,p),(0,255,255),1);cv2.putText(im,str(v),(9,p+4),0,.3,(0,255,255),1)
    R.append(im)
cv2.imwrite('tb6.jpg',np.vstack(R))
