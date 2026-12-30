import sys,json,numpy as np;sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import osy73m as M
M.init()
L=json.load(open(sys.argv[1]));out=sys.argv[2];R=float(sys.argv[3]);nc=int(sys.argv[4]);px=int(sys.argv[5])
O=json.loads(json.loads(open('cerp/ring.txt').read()[5:]))
nr=-(-len(L)//nc);im=Image.new('RGB',(nc*px,nr*px))
for k,(n,x,z) in enumerate(L):
    s=np.linspace(-R,R,px);X,Z=np.meshgrid(x+s,z+s);a=np.asarray(M.smp(X,Z),float).reshape(X.shape+(3,))
    if a.max()<=1.5:a=a*255
    a=np.clip((a/255)**.7*255,0,255).astype('uint8');t=Image.fromarray(a[...,:3]);d=ImageDraw.Draw(t)
    for q in O:
        if q[2]=='brick' and abs(q[1][0]-x)<R+15 and abs(q[1][1]-z)<R+15:
            p=[((q[1][i]-x+R)/(2*R)*px,(q[1][i+1]-z+R)/(2*R)*px) for i in range(0,len(q[1]),2)];d.line(p+[p[0]],fill=(255,230,0))
    d.rectangle((0,0,150,12),fill=0);d.text((2,0),f'{n} {x:.0f},{z:.0f}',fill=(255,255,255));im.paste(t,(k%nc*px,k//nc*px))
im.save(out,quality=88);print(im.size)
if len(sys.argv)>6:
    R9=json.load(open(sys.argv[6]))['R'];d=ImageDraw.Draw(im)
    for k,(n,x,z) in enumerate(L):
        for i,a,b,q in R9:
            if abs(a-x)<R-6 and abs(b-z)<R-6 and q:
                u=k%nc*px+(a-x+R)/(2*R)*px;v=k//nc*px+(b-z+R)/(2*R)*px;s=8/(2*R)*px;d.line((u,v,u+q[1]*s,v+q[2]*s),fill=(255,0,0),width=3);d.ellipse((u+q[1]*s-4,v+q[2]*s-4,u+q[1]*s+4,v+q[2]*s+4),fill=(255,0,0))
    im.save(out,quality=88)
