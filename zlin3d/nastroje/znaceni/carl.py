import numpy as np,json,cv2,sys
from cary73 import N,OF
O=np.load('cary73.npy')
A=O[(O[:,5]>75)&(O[:,1]>8)&(O[:,2]<18)&(O[:,2]>=6)];B=O[((O[:,2]<6))&(O[:,1]>4)]
print('slabé 6-18:',len(A),A[:,1].sum().round(),'pod 6:',len(B),B[:,1].sum().round())
def pas(L,out,K=10,W=1500,H=80):
    im=np.zeros((len(L)*(H+3),W,3),'u1');C={}
    for r,o in enumerate(L):
        l=N['l'][int(o[0])];x,z=l[1]/20,l[2]/20;P=[(x,z)]
        for k in range(3,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
        P=np.array(P);d=np.hypot(*np.diff(P,axis=0).T);k=d>0;s=np.r_[0,np.cumsum(d)];t=np.arange(-4,min(s[-1]+4,W/K-4),1/K);X=np.interp(t,s,P[:,0]);Y=np.interp(t,s,P[:,1]);j=np.clip(np.searchsorted(s,t)-1,0,len(d)-1);u=np.diff(P,axis=0)[j]/np.maximum(d[j],1e-6)[:,None]
        X+=np.where(t<0,t,0)*u[:,0]+np.where(t>s[-1],t-s[-1],0)*u[:,0];Y+=np.where(t<0,t,0)*u[:,1]+np.where(t>s[-1],t-s[-1],0)*u[:,1]
        of=(np.arange(H)-H/2)/K;xx=X[None]-u[None,:,1]*of[:,None];yy=Y[None]+u[None,:,0]*of[:,None];I=np.zeros((H,len(t),3),'u1')
        ti=np.floor(xx/250).astype(int);tj=np.floor(yy/250).astype(int)
        for a,b in {(a,b) for a,b in zip(ti.ravel(),tj.ravel())}:
            if (a,b) not in C:C[(a,b)]=cv2.imread(f'hi/{a}_{b}.jpg')
            g=C[(a,b)]
            if g is None:continue
            h,w=g.shape[:2];m=(ti==a)&(tj==b);q=cv2.remap(g,((xx-a*250)*w/250-.5).astype('f4'),((yy-b*250)*h/250-.5).astype('f4'),cv2.INTER_LINEAR);I[m]=q[m]
        I=(255*(I/255.)**.7).astype('u1');y=r*(H+3);im[y:y+H,:len(t)]=I;im[y+H//2,40-6:40]=(0,255,255);e=int(40+s[-1]*K)
        if e<W-6:im[y+H//2,e:e+6]=(0,255,255)
        cv2.putText(im,f'{int(o[0])} k{o[2]:.0f} {P[0].round().astype(int).tolist()}',(2,y+10),0,.35,(0,255,0),1)
        if len(C)>40:C.clear()
    cv2.imwrite(out,im,[1,85])
if __name__=='__main__':
    A=A[np.argsort(-A[:,1])];B=B[np.argsort(-B[:,1])]
    for i in range(4):pas(A[i*24:i*24+24],f'cl{i}.jpg')
    pas(B[:24],'cm0.jpg')
