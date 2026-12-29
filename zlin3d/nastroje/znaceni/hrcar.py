"""hrcar.py – skutečné čáry hřišť z ortofota (rovnoběžné se stranami + kruhy) -> hrcar.json {číslo: [čáry s0,t0,s1,t1 …, kruhy s,t,r,a0,a1]} v osách hřiště, list hc*.jpg"""
import json,numpy as np,cv2
import osy73m as M;M.init()
L=json.load(open('hri79.json'));O={};IM=[]
BEZ={899,876,2218,2219,2267,2270,256,361,709,2298,1910,1949,1926}
VEL={103,700,701,802,804,806,807,999,1118,1951,1917,2275,2346,2350,650}
st=.1
def ridge(I,ax):   # hřeben šířky ~0,1–0,3 m kolmo na osu ax
    b=cv2.GaussianBlur(I,(0,0),1.1);k=5;s=np.roll(b,k,ax),np.roll(b,-k,ax);return b-np.maximum(*s)
def runs(v,g,mn):
    i=np.nonzero(v)[0]
    if not len(i):return[]
    return [(q[0],q[-1]) for q in np.split(i,np.nonzero(np.diff(i)>g)[0]+1) if q[-1]-q[0]>=mn and v[q[0]:q[-1]+1].mean()>.62]
for gi,sp,sf,_,P,Lr,Wr in L:
    if sp=='tennis' or gi in BEZ or gi in VEL or P[0][0]<-7250:continue
    P=np.array(P);u=(P[1]-P[0])/Lr;v=(P[3]-P[0])/Wr;c=P.mean(0);s=np.arange(-Lr/2-1,Lr/2+1,st);t=np.arange(-Wr/2-1,Wr/2+1,st);S,T_=np.meshgrid(s,t);X=c[0]+u[0]*S+v[0]*T_;Z=c[1]+u[1]*S+v[1]*T_
    C=np.nan_to_num(M.smp(X,Z)).astype('f4');I=np.log(C.mean(-1)+12);res=[];kr=[]
    n0=cv2.GaussianBlur(I,(0,0),6);sd=np.median(np.abs(cv2.GaussianBlur(I,(0,0),1.1)-cv2.GaussianBlur(I,(0,0),3)))*1.48
    R0=ridge(I,0);R1=ridge(I,1);th=max(.014,1.1*sd)
    for ax,R in((0,R0),(1,R1)):   # ax 0: čára podél s
        Q=R if ax==0 else R.T
        A=cv2.blur(Q,(25,1));B=(A>th)&(A>=np.maximum.reduce([np.roll(A,d,0) for d in(-3,-2,-1,1,2,3)]))
        B=cv2.dilate(B.astype('u1'),np.ones((3,1),'u1'))>0;used=np.zeros(B.shape[0],int)
        cand=[]
        for r in range(3,B.shape[0]-3):
            for a,b in runs(B[r],7,22):cand.append((float(A[r,a:b+1].mean())*(b-a)**.5,r,a,b))
        cand.sort(reverse=True);kp=[]
        for sc,r,a,b in cand:
            if any(abs(r-q[1])<4 and min(b,q[3])-max(a,q[2])>-3 and not(min(b,q[3])-max(a,q[2])<.3*(b-a) and abs(r-q[1])<1) for q in kp):continue
            kp.append((sc,r,a,b))
        for sc,r,a,b in kp:
            o0,o1=(t[r],s) if ax==0 else (s[r],t);p=(o1[a],o0,o1[b],o0) if ax==0 else (o0,o1[a],o0,o1[b])
            hw=Wr/2 if ax==0 else Lr/2;hl=Lr/2 if ax==0 else Wr/2
            if abs(o0)>hw-.35:continue      # plot nebo okraj plochy
            res.append([round(float(e),2) for e in p])
    # středový kruh a oblouky u branek
    N=np.maximum(R0,R1);mp=lambda S_,T__:cv2.remap(N,((S_-s[0])/st).astype('f4'),((T__-t[0])/st).astype('f4'),cv2.INTER_LINEAR)
    def kruh(cs,ct,rs,a0,a1,m):
        B=None;a=np.linspace(a0,a1,90)
        for x in cs:
            for y in ct:
                for r in rs:
                    e=mp((x+r*np.cos(a))[None],(y+r*np.sin(a))[None])[0];q=(e>.7*th).mean()
                    if B is None or q>B[0]:B=(q,x,y,r)
        return B if B and B[0]>m else None
    b=kruh(np.arange(-.8,.81,.2),np.arange(-.8,.81,.2),np.arange(1.6,min(5,Wr/2-1),.1),0,6.283,.62)
    if b:kr.append([round(float(e),2) for e in b[1:]]+[0,6.28])
    for sg in(-1,1):
        b=kruh(np.arange(Lr/2-3.5,Lr/2+.3,.25)*sg,np.arange(-.75,.76,.25),np.arange(4.5,min(7.6,Wr/2),.15),(np.pi/2 if sg>0 else -np.pi/2)+.25,(np.pi*1.5 if sg>0 else np.pi/2)-.25,.66)
        if b:kr.append([round(float(e),2) for e in b[1:]]+[1.57 if sg>0 else -1.57,4.71 if sg>0 else 1.57])
    res=[q for q in res if np.hypot(q[2]-q[0],q[3]-q[1])>2.2]
    tot=sum(np.hypot(q[2]-q[0],q[3]-q[1]) for q in res);O[gi]=[res,kr]
    J=np.clip(255*(C/255)**.6,0,255).astype('u1')[:,:,::-1].copy();K=J.copy();f=lambda x,y:(int((x-s[0])/st),int((y-t[0])/st))
    for q in res:cv2.line(K,f(*q[:2]),f(*q[2:]),(0,255,255),1)
    for q in kr:cv2.ellipse(K,f(q[0],q[1]),(int(q[2]/st),)*2,0,np.degrees(q[3]),np.degrees(q[4]),(255,255,0),1)
    J=np.vstack([J,K]);h=min(300/J.shape[0],310/J.shape[1]);J=cv2.resize(J,None,fx=h,fy=h,interpolation=cv2.INTER_AREA);W=np.zeros((316,314,3),'u1');W[14:14+J.shape[0],:J.shape[1]]=J;cv2.putText(W,f'{gi} {sp[:6]} n{len(res)} {tot:.0f}m k{len(kr)}',(2,11),0,.4,(0,255,255),1);IM.append(W)
json.dump(O,open('hrcar.json','w'));print(len(O))
w=6
for k in range(0,len(IM),36):
    o=IM[k:k+36]
    while len(o)%w:o.append(np.zeros_like(o[0]))
    cv2.imwrite(f'hc{k//36}.jpg',np.vstack([np.hstack(o[j:j+w]) for j in range(0,len(o),w)]),[1,86])
