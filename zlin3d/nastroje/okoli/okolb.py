# zlin_okoli.png (výšky + koruny lesů) a zlin_okoli1.jpg / zlin_okoli2.jpg (barvy z ortofota) z dílků okoli/
import numpy as np,json
from PIL import Image,ImageFilter
from scipy import ndimage as nd
Z='/home/user/Claud/zlin3d/';R=24000
def mos(k):
    G=np.zeros((2400,2400),'f4')
    for j in range(6):
        for i in range(6):G[j*400:(j+1)*400,i*400:(i+1)*400]=np.asarray(Image.open(f'okoli/{k}_{i}_{j}.tif'))
    return G
D=mos('d');P=mos('p');print('DMR',np.nanmin(D),np.nanmax(D),'mimo',(D<100).sum(),'DMP mimo',(P<100).sum())
bad=~((D>100)&(D<1500));P=np.where((P>100)&(P<1500),P,0)
if bad.any():i=nd.distance_transform_edt(bad,return_indices=True)[1];D=D[tuple(i)]
K=np.clip(np.where((P<100)|(P>1500),D,P)-D,0,26);K[K<4]=0
C=nd.percentile_filter(K,45,size=3);C[C<6]=0          # koruny lesa (20 m), jednotlivé domy a stromy pryč
D-=224.4413
sam=lambda G,X,Y,o=1:nd.map_coordinates(G,[(Y+R)/20-.5,(X+R)/20-.5],order=o,mode='nearest')
x1=np.concatenate([-7260-50.*np.arange(100,0,-1),np.linspace(-7260,4000,226),4000+50.*np.arange(1,101)]);z1=np.arange(-11800,8201,50.)
x2=np.arange(-23900,23901,200.);z2=x2.copy()
def enc(xs,zs,s):
    X,Y=np.meshgrid(xs,zs);Ds=nd.gaussian_filter(D,s/20/2.6);h=sam(Ds,X,Y);c=sam(nd.gaussian_filter(C,s/20/6),X,Y);return h,c
h1,c1=enc(x1,z1,50);h2,c2=enc(x2,z2,200);print(h1.shape,h2.shape,h2.min(),h2.max())
W=max(len(x1),len(x2));im=np.zeros((len(z1)+len(z2),W,3),'u1')
def put(r0,h,c):
    v=np.round(h*10).astype(int)+32768;im[r0:r0+h.shape[0],:h.shape[1]]=np.dstack([v>>8,v&255,np.clip(c*8,0,255)])
h1=h1.copy();ins=np.zeros(h1.shape,bool);ins[102:-102,102:-102]=1;v0=h1.min();h1[ins]=0;c1[ins]=0
put(0,h1,c1);put(len(z1),h2,c2);Image.fromarray(im).save(Z+'zlin_okoli.png',optimize=True)
O=Image.new('RGB',(6000,6000))
for j in range(6):
    for i in range(6):O.paste(Image.open(f'okoli/o_{i}_{j}.jpg').convert('RGB'),(i*1000,j*1000))
q=np.array(O);w=nd.binary_dilation(nd.binary_opening(q.min(2)>244,iterations=6),iterations=9);q[w]=(74,86,58);O=Image.fromarray(q)
px=lambda v:(v+R)/8
A=O.crop((round(px(x1[0])),round(px(z1[0])),round(px(x1[-1])),round(px(z1[-1])))).resize((2048,1920),Image.LANCZOS)
a=np.array(A);fx=2048/(x1[-1]-x1[0]);fz=1920/(z1[-1]-z1[0]);a[int((z1[0]*-1-6800+260)*fz):int((3200-260-z1[0])*fz),int((-7260+260-x1[0])*fx):int((4000-260-x1[0])*fx)]=(92,104,70)
Image.fromarray(a).save(Z+'zlin_okoli1.jpg',quality=74,optimize=True)
B=O.crop((round(px(x2[0])),round(px(z2[0])),round(px(x2[-1])),round(px(z2[-1])))).resize((1024,1024),Image.LANCZOS);B.save(Z+'zlin_okoli2.jpg',quality=74,optimize=True)
A.resize((1024,960)).save('oa.png');B.save('ob.png')
import os
for f in('.png','1.jpg','2.jpg'):print(f,os.path.getsize(Z+'zlin_okoli'+f)//1024,'kB')
