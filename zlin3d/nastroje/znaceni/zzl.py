import json,sys,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
o=json.load(open('zeb/sez.json'));a,b=int(sys.argv[2]),int(sys.argv[3]);R=[]
for n in range(a,min(b,len(o))):
    q=o[n];x,z=round(q[2]),round(q[3]);g=np.linspace(-9.2,9.2,220);X,Zz=np.meshgrid(x+g,z+g);c=Image.fromarray(np.clip(255*(np.nan_to_num(M.smp(X,Zz))/255)**.55,0,255).astype('u1'))
    I=Image.open(f'w_{n}.png').convert('RGB');W,H=I.size;s=W/40.9;h=int(9.2*s);m=I.crop((W//2-h,H//2-h,W//2+h,H//2+h)).resize((220,220))
    p=Image.new('RGB',(444,223));p.paste(c,(0,0));p.paste(m,(221,0));ImageDraw.Draw(p).text((3,2),f'{n} {q[0]}{q[1]}',fill=(255,255,0));R.append(np.array(p))
w=4
while len(R)%w:R.append(np.zeros_like(R[0]))
Image.fromarray(np.vstack([np.hstack(R[k:k+w]) for k in range(0,len(R),w)])).save(sys.argv[1],quality=86)
