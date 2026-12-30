import sys;sys.path.insert(0,'.')
import osy73m as M,json,math,numpy as np
from PIL import Image,ImageDraw
M.init();R=json.load(open('cerp/rad.json'));a=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a']).reshape(-1,4);W=Image.new('RGB',(4*370,3*370))
for n,(i,p,q) in enumerate(R):
    x,z=a[i,:2]/10;g=np.arange(-9,9,.05);X,Z=np.meshgrid(x+g,z+g);im=Image.fromarray(np.clip(M.smp(X.ravel(),Z.ravel()).reshape(X.shape+(3,)),0,255).astype('u1'));d=ImageDraw.Draw(im)
    for t,c in((p,'red'),(q,'lime')):
        u,v=math.cos(math.radians(t)),math.sin(math.radians(t));d.line([180-u*50,180-v*50,180+u*50,180+v*50],fill=c,width=2)
    d.text((3,3),f'{n} {x:.0f},{z:.0f} {p}->{q}',fill='yellow');W.paste(im,(n%4*370,n//4*370))
W.save('cerp/radv.jpg',quality=88)
