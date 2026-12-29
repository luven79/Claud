"""parc.py [zapis] – červená/růžová dlažba stání na parkovištích (SIR.pc: [barva, obrys]); parcv.json = přijatá"""
import json,numpy as np,cv2,os,sys
from shapely.geometry import Polygon
Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'));O=np.load('or05.npy',mmap_mode='r');SB=np.load('skB.npy',mmap_mode='r')
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);T=300;TI=[];R={}
V=json.load(open('parcv.json')) if os.path.exists('parcv.json') else None
for n,p in enumerate(D['pk']):
    p=np.array(p,float).reshape(-1,2);x0,z0=np.floor(p.min(0)-3);x1,z1=np.ceil(p.max(0)+3);x0=max(x0,-7250);z0=max(z0,-6800);x1=min(x1,4000);z1=min(z1,3200);w,h=int((x1-x0)*2),int((z1-z0)*2);i0=int((z0+6800)*2);j0=int((x0+7250)*2)
    if w<4 or h<4:continue
    f=lambda q:((np.asarray(q,float).reshape(-1,2)-[x0,z0])*2*16).round().astype('i4')
    im=np.array(O[i0:i0+h,j0:j0+w]).astype('f4');h,w=im.shape[:2];K=np.zeros((h,w),'u1');cv2.fillPoly(K,[f(p)],1,8,4);K[np.array(SB[i0:i0+h,j0:j0+w])>0]=0
    im=cv2.GaussianBlur(im,(3,3),0);s=im.sum(2)+1;m=((im[...,0]-im[...,1])/s>.035)&((im[...,0]-im[...,2])/s>.055)&(s>110)
    C=np.zeros_like(K);q=A[(A[:,0]/10>x0-3)&(A[:,0]/10<x1+3)&(A[:,1]/10>z0-3)&(A[:,1]/10<z1+3)]
    for x,z,a,_ in q:
        u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);v=np.array([-u[1],u[0]]);c=np.array([x/10,z/10]);cv2.fillPoly(C,[f([c+u*2.4+v*1.,c+u*2.4-v*1.,c-u*2.4-v*1.,c-u*2.4+v*1.])],1,8,4)
    m=m.astype('u1');m0=m&K&(1-C);g=cv2.morphologyEx(m0,cv2.MORPH_OPEN,np.ones((3,3),'u1'));ks=cv2.getStructuringElement(2,(7,7));g2=cv2.dilate(g,ks);g=cv2.morphologyEx(g|(C&g2),cv2.MORPH_CLOSE,ks)&K;g=cv2.morphologyEx(g,cv2.MORPH_OPEN,ks)
    k,lb,st,_=cv2.connectedComponentsWithStats(g);r=[]
    for c in range(1,k):
        b=lb==c
        if b.sum()/4<26 or m0[b].sum()/max(1,(b&(C==0)).sum())<.6:continue
        f2=cv2.GaussianBlur(cv2.resize(b.astype('u1')*255,None,fx=4,fy=4,interpolation=1),(0,0),5);cs,_=cv2.findContours((f2>127).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        for c2 in cs:
            e=cv2.approxPolyDP(c2,4.5,True)[:,0]
            if len(e)>2 and cv2.contourArea(c2)/64>24:
                cc=np.median(np.array(O[i0:i0+h,j0:j0+w])[b&(m0>0)],0)
                if cc[0]-cc[1]>.155*cc[0]:r.append(([[float(x)/8+x0,float(y)/8+z0] for x,y in e],cc))
    if r and (V is None or n in V):R[n]=r;TI.append((n,sum(Polygon(q[0]).area for q in r),x0,z0,x1,z1))
TI.sort(key=lambda t:-t[1]);print(len(TI),[(t[0],round(t[1]),round((t[2]+t[4])/2),round((t[3]+t[5])/2),[[int(v) for v in q[1]] for q in R[t[0]]][:2]) for t in TI])
json.dump({n:[q[0] for q in r] for n,r in R.items()},open('parc.json','w'))
for s0 in range(0,len(TI),30):
    W=np.zeros((5*T,6*T,3),'u1')
    for q,(n,a,x0,z0,x1,z1) in enumerate(TI[s0:s0+30]):
        h=max(x1-x0,z1-z0)/2;cx,cz=(x0+x1)/2,(z0+z1)/2;i0=int((cz-h+6800)*2);j0=int((cx-h+7250)*2);N=int(h*4);I=np.zeros((N,N,3),'u1');a0=np.array(O[max(0,i0):i0+N,max(0,j0):j0+N]);I[max(0,-i0):max(0,-i0)+a0.shape[0],max(0,-j0):max(0,-j0)+a0.shape[1]]=a0
        I=np.clip(255*(I/255.)**.55,0,255).astype('u1')[...,::-1];I=cv2.resize(I,(T,T),interpolation=cv2.INTER_AREA if N>T else cv2.INTER_CUBIC);g=lambda r:((np.asarray(r).reshape(-1,2)-[cx-h,cz-h])/(2*h)*T*16).round().astype('i4')
        cv2.polylines(I,[g(D['pk'][n])],True,(255,120,0),1,8,4)
        for r,_ in R[n]:cv2.polylines(I,[g(r)],True,(0,255,255),1,8,4)
        cv2.putText(I,f'{n}: {cx:.0f},{cz:.0f} {a:.0f}',(3,12),0,.4,(0,255,0),1);W[q//6*T:q//6*T+T,q%6*T:q%6*T+T]=I
    cv2.imwrite(f'pcl_{s0//30}.jpg',W,[1,88])
