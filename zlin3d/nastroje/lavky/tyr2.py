import numpy as np,cv2,sys
import osy73m as M;M.init()
z=np.load('tyr.npz');P,s=z['P'],z['s']
def pas(a,b,o0,o1,px,out):
    R=[]
    for (a,b) in zip(a,b):
        Q=np.arange(a,b,1/px);C=np.stack([np.interp(Q,s,P[:,k]) for k in(0,1)],1);D=np.stack([np.interp(Q+4,s,P[:,k])-np.interp(Q-4,s,P[:,k]) for k in(0,1)],1);D/=np.hypot(*D.T)[:,None]
        o=np.arange(o0,o1,1/px);X=C[:,0]-o[:,None]*D[:,1];Z=C[:,1]+o[:,None]*D[:,0]
        I=np.nan_to_num(M.smp(X,Z)).astype(float);I=255*(np.clip(I,0,255)/255)**.55
        # místní kontrast (stíny)
        L=I.mean(2);B=cv2.GaussianBlur(L,(0,0),px*2);I=np.clip((I/np.maximum(B,30)[...,None])*150,0,255);I=np.clip((I-150)*1.7+140,0,255).astype('u1')[...,::-1].copy()
        for q in range(int(np.ceil(a/5)*5),int(b),5):
            x=int((q-a)*px);cv2.line(I,(x,0),(x,7),(0,0,255),1);cv2.putText(I,str(q),(x+2,12),0,.4,(0,0,255),1)
        for v in range(int(o0),int(o1)+1,2):
            y=int((v-o0)*px);cv2.line(I,(0,y),(10,y),(0,0,255),1);cv2.putText(I,str(v),(12,y+4),0,.38,(0,0,255),1)
        R.append(I)
    w=max(r.shape[1] for r in R);cv2.imwrite(out,np.vstack([np.pad(r,((0,6),(0,w-r.shape[1]),(0,0))) for r in R]))
A=list(map(float,sys.argv[2].split(',')));B=list(map(float,sys.argv[3].split(',')))
pas(A,B,-8,9,20,sys.argv[1])
