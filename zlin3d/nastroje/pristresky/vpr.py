import sys,json,cv2;sys.path.insert(0,'.')
import numpy as np
from chst0 import dsm
J=dict(json.loads(json.loads(open('t.out').read()[5:])));sh={864:(1.0,2.0),7618:(.3,2.2),7620:(.8,1.8),7776:(.7,.5),2524:(.4,-.6),9951:(.3,.2),9566:(-1.9,-1.4),844:(-.1,-.3),2666:(.1,-.1),1409:(0,0)}
col={844:'#47494b',864:'#47494b',1409:'#3f4346',2524:'#b9ab95',2666:'#4a3f3b',7618:'#6e534c',7620:'#6e534c',7776:'#6e534c',9566:'#5e4540',9951:'#b5a48c'}
J[1409]=[-399.8,268.4,-387.3,257.8,-383.1,259.0,-380.4,262.9,-396.3,272.3];O={}
for i,r in J.items():
    r=np.array(r,float).reshape(-1,2)+sh[i];c=r.mean(0)
    if i==9566:a=np.arange(6)*np.pi/3+.2;r=c+np.c_[np.cos(a),np.sin(a)]*3.4
    X,Z=np.meshgrid(np.arange(r[:,0].min(),r[:,0].max(),.5),np.arange(r[:,1].min(),r[:,1].max(),.5));m=np.array([cv2.pointPolygonTest(r.astype('f4').reshape(-1,1,2),(float(x),float(z)),True)>.8 for x,z in zip(X.ravel(),Z.ravel())]);x,z=X.ravel()[m],Z.ravel()[m];y=dsm(x,z);md=np.median(y);k=np.abs(y-md)<1.2
    A=np.c_[x-c[0],z-c[1],np.ones(len(x))]
    for _ in range(4):p=np.linalg.lstsq(A[k],y[k],rcond=None)[0];k=np.abs(A@p-y)<.35
    if i in(844,864,1409,2524,2666,9951):p[:2]=0;p[2]=np.median(y[k])
    if i==9566:p=[0,0,114.4]
    print(i,c.round(1),np.round(p,3),len(x),k.mean().round(2));O[i]=dict(r=r.round(2).ravel().tolist(),p=[round(float(v),4) for v in p],c=col[i])
O[9566]['s']=1.4;O[1409]['g']=1;O[2666]['l']='#cbb9ab';O[2524]['l']='#a98a7b'
json.dump(O,open('vpr.json','w'));print(json.dumps(O)[:200])
# dlažba pod střechou
from PIL import Image
F='/home/user/Claud/zlin3d/zlin_povrch.png';im=Image.open(F);pal=im.getpalette();a=np.array(im);n=0
for i,o in O.items():
    if i in(9951,):continue
    r=np.array(o['r']).reshape(-1,2).astype('f4')
    for zz in range(int((r[:,1].min()+6800)//2),int((r[:,1].max()+6800)//2)+1):
        for xx in range(int((r[:,0].min()+3500)//2),int((r[:,0].max()+3500)//2)+1):
            if cv2.pointPolygonTest(r.reshape(-1,1,2),(xx*2-3499.,zz*2-6799.),False)>=0 and a[zz,xx]>=4:a[zz,xx]=3;n+=1
q=Image.fromarray(a,'P');q.putpalette(pal);q.save(F,optimize=True);print('buněk dlažby',n)
