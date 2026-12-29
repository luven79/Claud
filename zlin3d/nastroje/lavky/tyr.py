import json,numpy as np,cv2,sys
import osy73m as M;M.init()
j=json.load(open('lav80.json'));W={r[0]:np.array(r[4]).reshape(-1,2) for r in j[1]}
P=np.vstack([W[3595],W[3603][::-1][1:],W[3696][::-1][1:],W[3973][::-1][1:]])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=s[-1];print(L)
def at(q):return np.array([np.interp(q,s,P[:,k]) for k in(0,1)])
Q=np.arange(0,L,.125);C=np.stack([np.interp(Q,s,P[:,k]) for k in(0,1)],1)
k=np.ones(33)/33;D=np.stack([np.interp(Q+4,s,P[:,k])-np.interp(Q-4,s,P[:,k]) for k in(0,1)],1);D/=np.hypot(*D.T)[:,None]
o=np.arange(-14,14,.125);N=np.stack([-D[:,1],D[:,0]],1)
X=C[:,0]+o[:,None]*N[:,0];Z=C[:,1]+o[:,None]*N[:,1]
I=np.nan_to_num(M.smp(X,Z)).astype(float);I=(255*(np.clip(I,0,255)/255)**.55).astype('u1')[...,::-1].copy()
np.savez('tyr.npz',P=P,s=s)
seg=800;R=[]
for a in range(0,I.shape[1],seg):
    J=I[:,a:a+seg];J=np.pad(J,((0,0),(0,seg-J.shape[1]),(0,0)));J=cv2.resize(J,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    for q in range(0,seg,80):
        cv2.line(J,(q*2,0),(q*2,8),(0,0,255),1);p=at((a+q)*.125);cv2.putText(J,f'{(a+q)*.125:.0f} ({p[0]:.0f},{p[1]:.0f})',(q*2+2,18),0,.38,(0,255,255),1)
    for v in(-10,-5,0,5,10):
        y=int((v+14)*16);cv2.line(J,(0,y),(14,y),(0,0,255),1);cv2.putText(J,str(v),(16,y+4),0,.38,(0,255,255),1)
    R.append(J)
for i in range(0,len(R),3):cv2.imwrite(f'tyr_{i//3}.jpg',np.vstack(R[i:i+3]))
print(len(R))
