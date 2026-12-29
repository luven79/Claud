"""stt79.py k n – zpevněné plochy ve stínu, které maska má jako trávu (a naopak trávník ve stínu vedený jako dlažba): stinný logit proti hrM.npy -> stt/{i}_{j}.npz"""
import sys,os
exec(open('hra78.py').read().split("def rozhod")[0]);sys.argv=sys.argv if len(sys.argv)>2 else ['x','0','1']
hr=np.load('hrM.npy',mmap_mode='r');RT=np.load('sv/u78/trida3.npy',mmap_mode='r');os.makedirs('stt',exist_ok=True)
O=[]
for (i,j) in sorted(IX)[int(sys.argv[1])::int(sys.argv[2])]:
    if i*250<-7250 or i*250>=4000 or j*250<-6800 or j*250>=3200:continue
    M=16;C,ok,x,z=dlaz(i,j,M);b=cv2.GaussianBlur(C,(0,0),1.6);v=b.sum(2)/3;lg=np.log(b+6);ls=1.74*(lg[...,1]-lg[...,0])+20.8*(lg[...,1]-lg[...,2])-8.63*lg.mean(2)+35
    h=dsm(x.ravel()-.75,z.ravel()+.35).reshape(x.shape)-dmr(x-.75,z+.35);h=np.nan_to_num(h,nan=9);h=cv2.dilate(h.astype('f4'),np.ones((5,5)))
    K=np.zeros(x.shape,'u1')
    for r in BD[i,j]:cv2.fillPoly(K,[np.round(((r-np.array([i*250,j*250]))*2+M-.5)*8).astype(np.int32)],1,shift=3)
    K=cv2.dilate(K,np.ones((5,5),'u1'))
    y0=int((j*250+6800)*2)-M;x0=int((i*250+7250)*2)-M;Y=np.clip(np.arange(y0,y0+len(C)),0,19999);X=np.clip(np.arange(x0,x0+len(C)),0,22499);m=np.asarray(hr[Y.min():Y.max()+1,X.min():X.max()+1])[Y-Y.min()][:,X-X.min()]
    TT=RT[np.clip(((z[:,0]+6800)/.4).astype(int),0,RT.shape[0]-1)][:,np.clip(((x[0]+7260)/.4).astype(int),0,RT.shape[1]-1)]
    st=(v<62)&(v>14)&ok&(h<1.2)&(K==0)&(TT==0)
    d=(st&(m>0)&(ls<-2.2)).astype('u1');e=(st&(m==0)&(ls>-.3)).astype('u1')
    for q,D in((0,d),(1,e)):
        D=cv2.morphologyEx(D,cv2.MORPH_OPEN,np.ones((3,3),'u1'));D[:M]=D[-M:]=0;D[:,:M]=D[:,-M:]=0;n,lb,s,c=cv2.connectedComponentsWithStats(D,connectivity=4)
        for k in range(1,n):
            if s[k,4]>100:O.append([q,round(float(x[0,0]+c[k,0]*.5),1),round(float(z[0,0]+c[k,1]*.5),1),int(s[k,4]//4),round(float(ls[lb==k].mean()),2),round(float(v[lb==k].mean()),1)])
json.dump(O,open(f'stt/o{sys.argv[1]}.json','w'));print(len(O))
