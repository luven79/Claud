import json,sys,numpy as np
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import osy73m as M;M.init()
# zv.py out g px_na_m: "x0,x1,z0,z1" …
out,g=sys.argv[1],float(sys.argv[2]);T=[]
for a in sys.argv[3:]:
    n,b=a.split(':');x0,x1,z0,z1=map(float,b.split(','));s=25;X,Z=np.meshgrid(np.arange(x0,x1,1/s),np.arange(z0,z1,1/s));C=255*(np.asarray(M.smp(X,Z)).reshape(X.shape+(3,))/255.)**g;t=Image.fromarray(np.clip(C,0,255).astype('uint8'));d=ImageDraw.Draw(t);d.text((4,4),n,fill=(255,255,0))
    for k in range(0,int(x1-x0)):d.line([(k*s,0),(k*s,8 if k%5 else 16)],fill=(255,0,0))
    T.append(t)
W=max(t.width for t in T);cols=max(1,1800//W);H=max(t.height for t in T);o=Image.new('RGB',(W*cols,H*((len(T)+cols-1)//cols)))
for k,t in enumerate(T):o.paste(t,(k%cols*W,k//cols*H))
o.save(out);print(o.size)
