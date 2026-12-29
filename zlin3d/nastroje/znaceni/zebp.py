import json,sys,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
O=sum([json.load(open(f'zeb/r{k}.json')) for k in range(4)],[]);O.sort(key=lambda s:(s[0][0]=='E',s[0][0],int(''.join(c for c in s[0] if c.isdigit()))));a,b=map(int,sys.argv[2:4]);R=[]
for nm,q,B in O[a:b]:
    x,z=(np.mean(B['p'],0) if B else q[:2]);g=np.arange(-9,9,.1);X,Z=np.meshgrid(x+g,z+g);I=Image.fromarray(np.clip(255*(np.nan_to_num(M.smp(X,Z))/255)**.5,0,255).astype('u1'));d=ImageDraw.Draw(I)
    if B:
        c,s=np.cos(B['a']),np.sin(B['a'])
        for px,pz in B['p']:
            for u,w in B['sg']:d.line([((px+u*c-x+9)*10,(pz+u*s-z+9)*10),((px+w*c-x+9)*10,(pz+w*s-z+9)*10)],fill=(255,0,0),width=1)
        d.text((2,12),f"{B['n']}/{len(B['p'])} l{B['lam']:.2f}",fill=(0,255,255))
    d.text((2,2),nm,fill=(255,255,0));R.append(np.pad(np.array(I),((0,2),(0,2),(0,0))))
w=11
while len(R)%w:R.append(np.zeros_like(R[0]))
Image.fromarray(np.vstack([np.hstack(R[k:k+w]) for k in range(0,len(R),w)])).save(sys.argv[1],quality=86);print(len(O))
