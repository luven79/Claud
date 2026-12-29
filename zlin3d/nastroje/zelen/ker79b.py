"""ker79b.py k n – chybějící stromy a keře: hladové pokrytí zeleně z laseru a ortofota kruhy -> ke/{i}_{j}.json {t:[x,z,h,r,con,odstin],b:[x,z,r,h,odstin]}"""
from ker79 import *
import os
RT=np.load(S+'sv/u78/trida3.npy',mmap_mode='r');LE=np.array(Image.open(Z+'zlin_lesy.png'));LW=np.array(Image.open(Z+'zlin_zapad_lesy.png'));print(LE.shape,LW.shape) if 0 else 0
os.makedirs(S+'ke',exist_ok=True)
hasB=set()
for g,l in BD.items():hasB.add(g)
def kruh(P,cx,cy,r,v=1):cv2.circle(P,(int(round(cx*8)),int(round(cy*8))),int(round(r*8)),v,-1,shift=3)
def hrad(R,Hs,rs,mn,f,M,n,ok2=None,hh=.75):
    """opakovaně umístí kruh do nejširšího místa zbylé masky"""
    o=[]
    for r in rs:
        for _ in range(12):
            D=cv2.distanceTransform(R.astype('u1'),cv2.DIST_L2,5)
            if ok2 is not None:D=np.where(ok2,D,0)
            mx=cv2.dilate(D,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(r)+1,)*2));y,x=np.nonzero((D>=mx-1e-6)&(D>=r))
            if not len(y):break
            od=np.argsort(-D[y,x]);P=np.zeros_like(R,'u1');q=0
            for k in od:
                if P[y[k],x[k]]:continue
                rr=min(D[y[k],x[k]],rs[0]*1.15);s=np.s_[max(0,y[k]-int(rr)):y[k]+int(rr)+1,max(0,x[k]-int(rr)):x[k]+int(rr)+1];hs=Hs[s];hs=hs[hs>.6]
                h=np.percentile(hs,hh*100) if len(hs) else .8
                o.append((x[k],y[k],rr,h));kruh(P,x[k],y[k],rr*1.9);cv2.circle(R,(int(x[k]),int(y[k])),int(round(rr*f)),0,-1);q+=1
            if not q:break
    return o
def dil(i,j,M=16):
    C,ok,x,z,H,zm,K=zelen(i,j,M);n=len(C);P,B2,L=pokryti(i,j,n,M)
    iz=np.clip(((z+6800)/.4).astype(int),0,RT.shape[0]-1);ix=np.clip(((x+7260)/.4).astype(int),0,RT.shape[1]-1);T3=RT[iz.min():iz.max()+1,ix.min():ix.max()+1][iz-iz.min(),ix-ix.min()]
    les=np.where(x<-3500,LW[np.clip(((z+6800)/10).astype(int),0,LW.shape[0]-1),np.clip(((x+7250)/10).astype(int),0,LW.shape[1]-1)],LE[np.clip(((z+6800)/10).astype(int),0,LE.shape[0]-1),np.clip(((x+3500)/10).astype(int),0,LE.shape[1]-1)])
    bl=cv2.distanceTransform((K==0).astype('u1'),cv2.DIST_L2,5)<60 if K.any() else np.zeros((n,n),bool);bl|=cv2.distanceTransform((T3!=2).astype('u1'),cv2.DIST_L2,5)<14 if (T3==2).any() else False
    g=(H>.85)&(zm>.25)&ok&(les==0)&bl
    A=np.zeros((n,n),'u1');m=(CA[:,0]>i*250-12)&(CA[:,0]<i*250+262)&(CA[:,1]>j*250-12)&(CA[:,1]<j*250+262)
    for q in CA[m]:
        t=np.radians(q[2]);u=np.array([np.cos(t),np.sin(t)])*2.5;v2=np.array([-np.sin(t),np.cos(t)])*1.2;c=q[:2]-np.array([i*250,j*250])
        cv2.fillPoly(A,[np.round((np.array([c+u+v2,c+u-v2,c-u-v2,c-u+v2])*2+M-.5)*8).astype(np.int32)],1,shift=3)
    Hs=cv2.GaussianBlur(H.astype('f4'),(0,0),.7);cest=cv2.dilate(((T3==2)|(T3==3)).astype('u1'),np.ones((3,3),'u1'))>0;dum=cv2.dilate(K,np.ones((3,3),'u1'))>0
    # stromy: vysoká zeleň, kterou nekryje žádná koruna modelu
    P1=cv2.erode(P,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)));Rt=(H>3.6)&g&(P==0)
    kmen=~(cest|(A>0)|dum|(cv2.dilate(T3.astype('u1')*(T3==1),np.ones((3,3),'u1'))>0));kmen&=cv2.erode(P,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0
    T1=hrad(Rt.copy(),Hs,(7,5,3.2),1,1.15,M,n,kmen,.85);PT=P.copy()
    for a,b,r,h in T1:cv2.circle(PT,(int(a),int(b)),int(r*1.2),1,-1)
    # keře: zbytek do 5 m výšky; nízké koruny stromů kryjí jen nad sebou, pod vysokým stromem keř nejde poznat
    PT=cv2.dilate(PT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    Rb=g&(H<5.5)&(PT==0)&(cv2.dilate(L,np.ones((3,3),'u1'))==0)&(L==0)&~cest&~dum&(A==0)
    B1=hrad(Rb.copy(),Hs,(4.4,3.2,2.3,1.6,1.3),1,1.5,M,n,None,.7)
    c=cv2.GaussianBlur(C,(0,0),1.5);o={'t':[],'b':[]};IN=lambda a,b:M<=a<n-M and M<=b<n-M
    for a,b,r,h in T1:
        if IN(a,b):
            q=c[b,a];o['t'].append([round(float(x[b,a]),1),round(float(z[b,a]),1),round(float(h),1),round(float(r)*.5*1.12,1),0,int(np.clip(q.mean(),0,255))])
    for a,b,r,h in B1:
        if IN(a,b):
            q=c[b,a];o['b'].append([round(float(x[b,a]),2),round(float(z[b,a]),2),round(float(r)*.5*1.3,2),round(float(min(max(h,.8),4.5)),2),int(np.clip(q.mean(),0,255)),round(float((q[0]-q[2])/(q.sum()+1)),3)])
    return o
if __name__=='__main__':
    k_,n_=int(sys.argv[1]),int(sys.argv[2]);a=b=0
    for (i,j) in sorted(IX)[k_::n_]:
        if i*250<-7260 or i*250>=4000 or j*250<-6800 or j*250>=3200:continue
        o=dil(i,j);json.dump(o,open(S+f'ke/{i}_{j}.json','w'));a+=len(o['t']);b+=len(o['b'])
    print(a,b)
