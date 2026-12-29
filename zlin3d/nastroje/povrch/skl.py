import numpy as np,json,cv2,sys
O=np.load('or05.npy',mmap_mode='r');L=np.load('skL.npy',mmap_mode='r')
def list_(S,out,k=8,n=40,s=5):
    o=[]
    for q in S:
        cx,cz=q[12],q[13];n_=max(n,int(max(q[10],q[11])*1.2));n_=min(n_,80);y=int((cz+6800-n_/2)*2);x=int((cx+7250-n_/2)*2);y=max(0,min(19990-2*n_,y));x=max(0,min(22490-2*n_,x));sl=np.s_[y:y+2*n_,x:x+2*n_];c=O[sl].astype('f4');d=np.clip(1-c.mean(2,keepdims=True)/90,0,1);c=c*(1-d)+c*np.array([2.6,1.55,1.05])*2*d
        I=cv2.resize(np.clip(c,0,255).astype('u1')[...,::-1],(200,200),interpolation=cv2.INTER_CUBIC);m=cv2.resize((L[sl]==q[0]).astype('u1'),(200,200),interpolation=0);K,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cv2.drawContours(I,K,-1,(0,255,255),1)
        cv2.putText(I,f'{cx:.0f},{cz:.0f} {q[1]//4}',(2,11),0,.36,(255,255,0),1);cv2.putText(I,f'{q[4]:.1f} r{q[3]} v{q[7]:.0f}',(2,195),0,.36,(255,255,0),1);o.append(I)
    while len(o)%k:o.append(np.zeros((200,200,3),'u1'))
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+k]) for i in range(0,len(o),k)]),[1,88])
if __name__=='__main__':
    Q=json.load(open('skv.json'));r=np.random.default_rng(3);A=[q for q in Q if q[3]<=1];Bq=[q for q in Q if q[3]>8]
    print(np.percentile([q[4] for q in A],[5,25,50,75,95]).round(1),np.percentile([q[4] for q in Bq],[5,25,50,75,95]).round(1),sum(q[1] for q in A)/4)
    A.sort(key=lambda q:q[4]);list_([A[i] for i in np.linspace(5,len(A)-5,72).astype(int)],'skA.jpg',9)
    Bq.sort(key=lambda q:q[4]);list_([Bq[i] for i in np.linspace(5,len(Bq)-5,72).astype(int)],'skB.jpg',9)
