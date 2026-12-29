"""ploz.py – živé ploty z laseru a ortofota: úzký hřbítek 0,9–3,6 m vysoký, z obou stran nižší terén, zelená barva → plz/{i}_{j}.json [[výška dm, x*10,z*10,…],…]
python3 ploz.py k n        celé město po částech; python3 ploz.py nahled out.jpg x,z,r …"""
import sys
from hra78 import *
NT=16;r_=11                                                   # půl jádra (0,5 m na bod): délka 7 m, boky ve 2,25 m
yy,xx=np.mgrid[-r_:r_+1,-r_:r_+1];KE=[]
for k in range(NT):
    t=np.pi*k/NT;u=xx*np.cos(t)+yy*np.sin(t);v=-xx*np.sin(t)+yy*np.cos(t);le=np.clip(7.5-abs(u),0,1);a=[]
    for c,w in((0,1.1),(-4.8,1.1),(4.8,1.1),(-3.6,.8),(3.6,.8)):
        q=le*np.clip(w+.5-abs(v-c),0,1);a.append((q/q.sum()).astype('f4'))
    KE.append(a)
RT=np.load(S+'sv/u77/trida3.npy',mmap_mode='r')
def najdi(i,j,M=40):
    C,ok,x,z=dlaz(i,j,M);n=len(C);h=dsm(x.ravel()-.75,z.ravel()+.35).reshape(x.shape)-dmr(x-.75,z+.35);h=np.where(np.isfinite(h),h,9)
    hs=cv2.GaussianBlur(np.clip(h,-1,5).astype('f4'),(0,0),1.1)
    b=cv2.GaussianBlur(C,(0,0),1.);s=b.sum(2)+1;eg=(2*b[...,1]-b[...,0]-b[...,2])/s;v=s/3;lg=np.log(b+6);ls=1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35
    w=np.clip((v-42)/20,0,1);ze=np.where(ok,w*np.clip((eg-.035)/.02,-2,2)+(1-w)*np.clip(ls/2,-2,2),-2).astype('f4')
    K=np.zeros((n,n),'u1')
    for r in BD[i,j]:cv2.fillPoly(K,[np.round(((r-np.array([i*250,j*250]))*2+M-.5)*8).astype(np.int32)],1,shift=3)
    K=cv2.dilate(K,np.ones((3,3),'u1'))
    iz=np.clip(((z+6800)/.4).astype(int),0,RT.shape[0]-1);ix=np.clip(((x+7260)/.4).astype(int),0,RT.shape[1]-1);R=RT[iz.min():iz.max()+1,ix.min():ix.max()+1][iz-iz.min(),ix-ix.min()]>0
    B=np.full((n,n),-9.,'f4');A=np.zeros((n,n),'i4');Hc=np.zeros((n,n),'f4')
    for k,(c,l,r,l2,r2) in enumerate(KE):
        hc=cv2.filter2D(hs,-1,c);p=hc-np.maximum(np.minimum(cv2.filter2D(hs,-1,l),cv2.filter2D(hs,-1,l2)),np.minimum(cv2.filter2D(hs,-1,r),cv2.filter2D(hs,-1,r2)));m=p>B;B[m]=p[m];A[m]=k;Hc[m]=hc[m]
    Z=np.zeros((n,n),'f4')
    for k,(c,*_) in enumerate(KE):
        m=A==k
        if m.any():Z[m]=cv2.filter2D(ze,-1,c)[m]
    sc=np.where((Hc>.85)&(Hc<3.7)&(Z>.45)&(K==0)&~R,B,0);sc[:4]=sc[-4:]=0;sc[:,:4]=sc[:,-4:]=0
    out=[];us=np.zeros((n,n),bool);yy_,xx_=np.nonzero(sc>.55);od=np.argsort(-sc[yy_,xx_])
    def smp(a,py,px):return a[int(round(py)),int(round(px))]
    for q in od:
        y0,x0=yy_[q],xx_[q]
        if us[y0,x0]:continue
        half=[]
        for sg in(1,-1):
            py,px=float(y0),float(x0);t=np.pi*A[y0,x0]/NT;d=np.array([np.sin(t),np.cos(t)])*sg;pts=[];mi=0
            for _ in range(120):
                qy,qx=py+d[0]*2,px+d[1]*2
                if not(4<qy<n-5 and 4<qx<n-5):break
                be=max((smp(sc,qy+o*d[1],qx-o*d[0])-.04*abs(o),o) for o in(-1.5,-.75,0,.75,1.5));qy+=be[1]*d[1];qx-=be[1]*d[0]
                if smp(us,qy,qx):break
                if be[0]<.33:
                    mi+=1
                    if mi>1:break
                else:mi=0
                nd_=np.array([qy-py,qx-px]);nd_/=np.hypot(*nd_)+1e-6;t=np.pi*A[int(round(qy)),int(round(qx))]/NT;e=np.array([np.sin(t),np.cos(t)]);e*=np.sign(e@d) or 1
                nw=nd_*.4+e*.6 if be[0]>=.33 else d
                nw/=np.hypot(*nw)+1e-6
                if nw@d<.55:break
                d=nw;py,px=qy,qx;pts.append((py,px,mi))
            while pts and pts[-1][2]:pts.pop()
            half.append([(a,b) for a,b,_ in pts])
        P=np.array(half[1][::-1]+[(y0,x0)]+half[0],float)
        ma=np.zeros((n,n),'u1');cv2.polylines(ma,[np.round(P[:,::-1]).astype(np.int32)],False,1,5);us|=ma>0
        if len(P)<7:continue
        hh=np.median([smp(Hc,a,b) for a,b in P]);k3=np.array([1,2,1])/4;Q=P.copy()
        for _ in range(2):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
        X=np.c_[(Q[:,1]-M+.5)*.5+i*250,(Q[:,0]-M+.5)*.5+j*250].astype('f4')
        c=X.mean(0);de=np.diff(X,axis=0);le=np.hypot(*de.T).sum();an=np.unwrap(np.arctan2(de[3:,1]+de[2:-1,1]+de[1:-2,1]+de[:-3,1],de[3:,0]+de[2:-1,0]+de[1:-2,0]+de[:-3,0]));tu=np.abs(np.diff(an)).sum() if len(an)>1 else 0
        if tu/le>.075 or le<6:continue                        # klikatá řada keřů není plot
        if not(i*250<=c[0]<i*250+250 and j*250<=c[1]<j*250+250):continue
        X=cv2.approxPolyDP(X[:,None],.28,False)[:,0];out.append([int(round(hh*10)),*np.round(X*10).astype(int).ravel().tolist()])
    return out
if __name__=='__main__':
    if sys.argv[1]=='nahled':
        a=sys.argv[:];sys.argv=['x','/dev/null'];exec(open('svet75.py').read().split('L=[tuple')[0]);o=[]
        for q in a[3:]:
            cx,cz,r=map(float,q.split(','));im=vyrez(cx,cz,r,860);P=lambda p:[np.round((np.array(p)/10-[cx-r,cz-r])*860/2/r*8).astype(np.int32)];g=im.copy()
            for i in range(int((cx-r)//250),int((cx+r)//250)+1):
                for j in range(int((cz-r)//250),int((cz+r)//250)+1):
                    for l in najdi(i,j):cv2.polylines(g,P(np.array(l[1:]).reshape(-1,2)),False,(255,60,255),3,shift=3)
            o.append(np.vstack([im,g]))
        cv2.imwrite(a[2],np.hstack(o))
    else:
        k,n=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);os_=__import__('os');os_.makedirs('plz',exist_ok=True)
        for q,(i,j) in enumerate(sorted(IX)):
            if q%n==k:json.dump(najdi(i,j),open(f'plz/{i}_{j}.json','w'))
        print('KON',k)
