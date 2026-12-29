import sys,json,glob,numpy as np,cv2
sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0])
from scipy.spatial import cKDTree
J=json.load(open('/home/user/Claud/zlin3d/zlin_zahrady.json'));o=[]
def hus(P,s=.5):return np.vstack([a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))/s)))[:,None] for a,b in zip(P[:-1],P[1:])])
have=cKDTree(np.vstack([hus(np.array(l[1:],float).reshape(-1,2)/10) for l in J['zp']]+[hus(np.array(q[2:],float).reshape(-1,2)/10) for q in J['p'] if q[0]%10==1 and len(q)>5]))
R=[]
for f in glob.glob('plz/*.json'):
    for l in json.load(open(f)):
        P=np.array(l[1:],float).reshape(-1,2)/10;c=P.mean(0)
        if not(-1720<c[0]<-540 and 560<c[1]<1130):continue
        d=np.diff(P,axis=0);a=np.arctan2(d[:,1],d[:,0]);k=[0]+[i+1 for i in range(len(a)-1) if abs((a[i+1]-a[i]+np.pi)%(2*np.pi)-np.pi)>.6]+[len(P)-1]
        for u,v in zip(k[:-1],k[1:]):
            Q=P[u:v+1];L=np.hypot(*np.diff(Q,axis=0).T).sum()
            if L<6 or np.mean(have.query(hus(Q))[0]<1.5)>.4:continue
            R.append([l[0],*np.round(Q*10).astype(int).ravel().tolist()])
R.sort(key=lambda l:(round(l[2]/500),l[1]));json.dump(R,open('zple.json','w'));print(len(R))
for k,l in enumerate(R):
    P=np.array(l[1:]).reshape(-1,2)/10;c=(P.min(0)+P.max(0))/2;S=max(10,np.abs(P-c).max()+3);im=vyrez(c[0],c[1],S,186);q=np.round((P-c+S)*186/2/S*8).astype(np.int32)
    cv2.polylines(im,[q],False,(255,60,255),1,cv2.LINE_AA,shift=3);cv2.putText(im,str(k),(3,14),0,.45,(0,0,0),3);cv2.putText(im,str(k),(3,14),0,.45,(255,255,255),1);o.append(cv2.copyMakeBorder(im,0,4,0,4,cv2.BORDER_CONSTANT))
for s in range(0,len(o),80):
    a=o[s:s+80];a+=[np.zeros_like(o[0])]*(80-len(a));cv2.imwrite(f'ple_{s//80}.jpg',np.vstack([np.hstack(a[r*10:r*10+10]) for r in range(8)]))
