"""cespr.py out id,id,… [m na řádek] – narovnané pruhy cest: zelená = okraj modelu, červená = změřený okraj"""
import sys,json,numpy as np,cv2
import osy73m as M;M.init();J={r[0]:r for r in json.load(open('cest80.json'))};R={r[0]:r for k in range(3) for r in json.load(open(f'ces80_{k}.json'))};px=5;o=np.arange(-7,7,1/px);LM=int(sys.argv[3]) if len(sys.argv)>3 else 340;O=[]
NW=json.load(open('ces80_n.json')) if len(sys.argv)>4 else {}
for i in map(int,sys.argv[2].split(',')):
    l=NW.get(str(i),[J[i][2],J[i][4]]);w=l[0];p=np.array(l[1],float).reshape(-1,2);d=np.hypot(*np.diff(p,axis=0).T);p=p[np.r_[True,d>.05]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    for a in np.arange(0,s[-1],LM):
        t=np.arange(a,min(a+LM,s[-1]),1/px);q=np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])];g=np.c_[np.interp(t+1.5,s,p[:,0])-np.interp(t-1.5,s,p[:,0]),np.interp(t+1.5,s,p[:,1])-np.interp(t-1.5,s,p[:,1])];g/=np.maximum(np.hypot(*g.T),1e-6)[:,None]
        I=np.nan_to_num(M.smp((q[:,0]-g[:,1]*o[:,None]),(q[:,1]+g[:,0]*o[:,None]))).astype(float);I=(255*(np.clip(I,0,255)/255)**.55).astype('u1')[...,::-1].copy();I=np.pad(I,((0,14),(0,LM*px-I.shape[1]+4),(0,0)))
        for e in(-w/2,w/2):y=int((e+7)*px);I[y,:len(t):4]=(0,255,0)
        if not NW:
            for k,c in enumerate(R[i][4]):
                if c and c[3]>.72:
                    x=int((k*16-a)*px)
                    if 0<=x<LM*px:
                        for e in c[:2]:cv2.line(I,(x+3,int((e+7)*px)),(x+16*px-3,int((e+7)*px)),(0,0,255),1)
        cv2.putText(I,f'{i} {a:.0f} w{w} ({q[0,0]:.0f},{q[0,1]:.0f})',(3,14*px+11),0,.4,(0,255,255),1);O.append(I)
cv2.imwrite(sys.argv[1],np.vstack(O),[1,88]);print(len(O))
