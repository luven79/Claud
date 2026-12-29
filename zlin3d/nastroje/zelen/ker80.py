"""ker80.py k n – stromy mimo dosah domů a ulic (parky, stráně, remízky), které v r79 zůstaly vynechané -> ke2/{i}_{j}.json [x,z,h,r,odstín]"""
import sys;sys.path.insert(0,'/home/user/Claud/zlin3d/nastroje/zelen')
A0=sys.argv[:];sys.argv=['x','x']
from ker79 import *
exec(open('/home/user/Claud/zlin3d/nastroje/zelen/ker79b.py').read().split("def dil(")[0].split('import os')[1].join(['import os','']) if 0 else '')
src=open('/home/user/Claud/zlin3d/nastroje/zelen/ker79b.py').read();exec("import os\n"+src[src.index('RT=np.load'):src.index('def dil(')])
raw=np.array(Image.open(Z+'zlin_kere.png').convert('RGB')).reshape(-1);r=raw[:len(raw)//6*6].reshape(-1,6).astype(int);nt=r[0,0]*65536+r[0,1]*256+r[0,2];q=r[1:nt+1]
KT=np.c_[(q[:,0]*256+q[:,1])/4-7260,(q[:,2]*256+q[:,3])/4-6800,1+(q[:,4]>>4)*.45]
def dil(i,j,M=16):
    C,ok,x,z,H,zm,K=zelen(i,j,M);n=len(C);P,B2,L=pokryti(i,j,n,M)
    m=(KT[:,0]>i*250-20)&(KT[:,0]<i*250+270)&(KT[:,1]>j*250-20)&(KT[:,1]<j*250+270)
    for a,b,rr in KT[m]:cv2.circle(P,(int(((a-i*250)*2+M-.5)*8),int(((b-j*250)*2+M-.5)*8)),int(rr*16),1,-1,shift=3)
    iz=np.clip(((z+6800)/.4).astype(int),0,RT.shape[0]-1);ix=np.clip(((x+7260)/.4).astype(int),0,RT.shape[1]-1);T3=RT[iz.min():iz.max()+1,ix.min():ix.max()+1][iz-iz.min(),ix-ix.min()]
    les=np.where(x<-3500,LW[np.clip(((z+6800)/10).astype(int),0,LW.shape[0]-1),np.clip(((x+7250)/10).astype(int),0,LW.shape[1]-1)],LE[np.clip(((z+6800)/10).astype(int),0,LE.shape[0]-1),np.clip(((x+3500)/10).astype(int),0,LE.shape[1]-1)])
    # vodiče a jeřáby nejsou stromy: koruna musí být v laseru souvislá
    V=cv2.morphologyEx((H>3.6).astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
    g=V&(zm>.1)&ok&(les==0);Hs=cv2.GaussianBlur(H.astype('f4'),(0,0),.7)
    k=~(cv2.dilate((T3>0).astype('u1'),np.ones((3,3),'u1'))>0)&(cv2.dilate(K,np.ones((3,3),'u1'))==0)&(cv2.erode(P,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0)
    T1=hrad(g&(P==0),Hs,(8,6,4.5),1,1.25,M,n,k,.85);c=cv2.GaussianBlur(C,(0,0),1.5);o=[]
    for a,b,rr,h in T1:
        a,b=int(a),int(b)
        if M<=a<n-M and M<=b<n-M:o.append([round(float(x[b,a]),2),round(float(z[b,a]),2),round(float(h),1),round(float(rr)*.56,2),[int(v) for v in c[b,a]]])
    return o,int((g&(P==0)).sum()/4)
if __name__=='__main__':
    import time;t0=time.time();k_,n_=int(A0[1]),int(A0[2]);a=s=0;ds=[t for t in sorted(IX) if -7260<=t[0]*250<4000 and -6800<=t[1]*250<3200]
    if len(A0)>3:ds=[(int(A0[3]),int(A0[4]))]
    for (i,j) in ds[k_::n_]:
        f=S+f'ke2/{i}_{j}.json'
        if os.path.exists(f) and len(A0)<=3:continue
        o,pl=dil(i,j);json.dump(o,open(f,'w'));a+=len(o);s+=pl
        if time.time()-t0>95:print('čas');break
    print(a,s,'m2',round(time.time()-t0))
