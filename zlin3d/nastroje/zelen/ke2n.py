"""ke2n.py out x0 z0 w … – kontrola: snímek + stávající (modré) a nové (červené) koruny"""
import sys;a=sys.argv[:];sys.argv=['x','x'];import ker80 as K,json,os,numpy as np,cv2
import osy73m as M;M.init();out=[]
for t in range(2,len(a),3):
    x0,z0,w=map(float,a[t:t+3]);n=640;s=w/n;g=(np.arange(n)+.5)*s;X,Z=np.meshgrid(x0+g,z0+g*1.0);C=np.nan_to_num(M.smp(X,Z)).astype('f4');C=(255*(np.clip(C,0,255)/255)**.6).astype('u1')[...,::-1].copy()
    def kr(L,c):
        for q in L:
            if x0-5<q[0]<x0+w+5 and z0-5<q[1]<z0+w+5:cv2.circle(C,(int((q[0]-x0)/s),int((q[1]-z0)/s)),max(2,int(q[2]/s)),c,1,cv2.LINE_AA)
    kr(K.TO[:,:3],(255,120,0));kr(K.KT,(255,255,0));N=[]
    for i in range(int(x0//250),int((x0+w)//250)+1):
        for j in range(int(z0//250),int((z0+w)//250)+1):
            f=f'ke2/{i}_{j}.json'
            if os.path.exists(f):N+=[[q[0],q[1],q[3]] for q in json.load(open(f))]
    kr(N,(0,0,255));cv2.putText(C,f'{x0:.0f} {z0:.0f} {w:.0f} n{len(N)}',(4,14),0,.45,(0,255,255),1);out.append(C)
while len(out)%3:out.append(np.zeros_like(out[0]))
cv2.imwrite(a[1],np.vstack([np.hstack(out[k:k+3]) for k in range(0,len(out),3)]))
