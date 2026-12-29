"""stz79.py k n – zpevněné plochy v hlubokém stínu domů po 0,5 m podle barvy zesvětleného stínu (tráva nad -1, asfalt a dlažba pod -1,8) -> stz/{i}_{j}.npz; bere je maska78.py"""
import sys,os
a_=sys.argv;sys.argv=['x']
exec(open('hra78.py').read().split("def rozhod")[0]);os.makedirs('stz',exist_ok=True);tot=0
for (i,j) in sorted(IX)[int(a_[1])::int(a_[2])]:
    if i*250<-7250 or i*250>=4000 or j*250<-6800 or j*250>=3200 or not BD[i,j]:continue
    M=40;C,ok,x,z=dlaz(i,j,M);pc=parc(x,z);b=cv2.GaussianBlur(C,(0,0),1.3);v=b.sum(2)/3;lg=np.log(b+6);ls=1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35
    h=dsm(x.ravel()-.75,z.ravel()+.35).reshape(x.shape)-dmr(x-.75,z+.35);h=cv2.erode(cv2.dilate(np.nan_to_num(h,nan=9).astype('f4'),np.ones((3,3))),np.ones((3,3)))
    K=np.zeros(x.shape,'u1')
    for r in BD[i,j]:cv2.fillPoly(K,[np.round(((r-np.array([i*250,j*250]))*2+M-.5)*8).astype(np.int32)],1,shift=3)
    K2=cv2.dilate(K,np.ones((5,5),'u1'));nr=cv2.distanceTransform((K==0).astype('u1'),cv2.DIST_L2,3)<60
    st=(v<66)&(v>14)&ok&(h<1.3)&(K2==0)&np.isin(pc,(2,3,4,5))&nr
    lo=(st&(ls<-1.9)).astype('u1');lo=cv2.morphologyEx(lo,cv2.MORPH_OPEN,np.ones((3,3),'u1'));n,lb,s,_=cv2.connectedComponentsWithStats(lo,connectivity=4)
    sd=np.bincount(lb.ravel(),(st&(ls<-2.7)).ravel(),n);m1=np.bincount(lb.ravel(),np.where(np.isfinite(ls),ls,0).ravel(),n)/np.maximum(s[:,4],1);g=(s[:,4]>60)&(sd>.4*s[:,4])&(m1<-2.55);g[0]=0;d=g[lb].astype('u1')
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));ring=(K2>0)&(K==0);d=np.where(ring,cv2.dilate(d,np.ones((5,5),'u1')),d)
    d=(cv2.GaussianBlur(d.astype('f4'),(5,5),0)>.5)[M:-M,M:-M]
    if d.any():np.savez_compressed(f'stz/{i}_{j}.npz',d=np.packbits(d));tot+=d.sum()/4
print(tot)
