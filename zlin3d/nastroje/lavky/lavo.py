import json,numpy as np,cv2,sys
import osy73m as M;M.init()
F=json.load(open('lav80.json'))[0]
T=[]
for f in F:
    for k,(p,q) in enumerate(((f[1],f[2]),(f[2],f[1]))):
        c=np.array(p);n=340;h=11;g=(np.arange(n)+.5)*2*h/n-h;X,Z=np.meshgrid(c[0]+g,c[1]+g);I=np.nan_to_num(M.smp(X,Z)).astype(float);I=(255*(np.clip(I,0,255)/255)**.55).astype('u1')[...,::-1].copy()
        px=lambda v:tuple(int(round(t)) for t in ((v-c+h)/(2*h)*n))
        a,b=np.array(p),np.array(q);u=(b-a)/np.hypot(*(b-a));m=np.array([-u[1],u[0]])*f[3]/2
        for sg in(-1,1):cv2.line(I,px(a+sg*m),px(b+sg*m),(0,0,255),1)
        cv2.line(I,px(a-m),px(a+m),(0,0,255),1)
        for d in range(2,11,2):cv2.circle(I,px(a+u*d),2,(0,255,255),-1)
        for v in range(-10,11,5):cv2.line(I,(px(c+v)[0],0),(px(c+v)[0],6),(255,255,0),1);cv2.line(I,(0,px(c+v)[1]),(6,px(c+v)[1]),(255,255,0),1)
        cv2.putText(I,f'{f[0]}{"ab"[k]} {p[0]} {p[1]} w{f[3]}',(4,n-6),0,.45,(0,255,255),1);T.append(I)
while len(T)%6:T.append(T[0]*0)
R=[np.hstack(T[i:i+6]) for i in range(0,len(T),6)]
cv2.imwrite('lavo_0.jpg',np.vstack(R[:4]));cv2.imwrite('lavo_1.jpg',np.vstack(R[4:]))
