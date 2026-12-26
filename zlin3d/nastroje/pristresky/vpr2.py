import sys,json,cv2;sys.path.insert(0,'.')
import numpy as np
from chst0 import dsm
from PIL import Image
J=dict(json.loads(json.loads(open('t.out').read()[5:])));O=json.load(open('vpr1.json'))
S={12062:(.6,.3,'#8d9799',1),1332:(.3,.2,'#8f9190',1),920:(.4,0,'#d9d2cd',1),1355:(.4,.4,'#a3a8a8',1),14006:(1.2,1.1,'#b3b8b4',1),11273:(1.1,-.8,'#a3acb0',0),11271:(1.1,-1.2,'#a3acb0',0),10445:(.8,-.1,'#d07f7c',0),7691:(.6,.5,'#5b656a',0)}
F='/home/user/Claud/zlin3d/zlin_povrch.png';im=Image.open(F);pal=im.getpalette();a=np.array(im);n=0
for i,(dx,dz,c,f) in S.items():
    r=np.array(J[i]).reshape(-1,2)+(dx,dz)
    X,Z=np.meshgrid(np.arange(r[:,0].min(),r[:,0].max(),.5),np.arange(r[:,1].min(),r[:,1].max(),.5));m=np.array([cv2.pointPolygonTest(r.astype('f4').reshape(-1,1,2),(float(x),float(z)),True)>.8 for x,z in zip(X.ravel(),Z.ravel())]);y=dsm(X.ravel()[m],Z.ravel()[m]);h=np.median(y);print(i,h.round(2),np.percentile(y,[5,25,75,95]).round(1))
    if i==7691:h=57.1
    O[str(i)]=dict(r=r.round(2).ravel().tolist(),p=[0,0,round(float(h),2)],c=c)
    if f:O[str(i)]['f']=1
    if i==7691:O[str(i)]['g']=1
    if i==10445:continue
    q=r.astype('f4')
    for zz in range(int((q[:,1].min()+6800)//2),int((q[:,1].max()+6800)//2)+1):
        for xx in range(int((q[:,0].min()+3500)//2),int((q[:,0].max()+3500)//2)+1):
            if cv2.pointPolygonTest(q.reshape(-1,1,2),(xx*2-3499.,zz*2-6799.),True)>-1.5 and a[zz,xx]>=2:a[zz,xx]=1;n+=1
q=Image.fromarray(a,'P');q.putpalette(pal);q.save(F,optimize=True);print(n);json.dump(O,open('vpr.json','w'))
