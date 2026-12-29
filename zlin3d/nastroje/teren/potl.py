import json,numpy as np
from PIL import Image,ImageDraw
import sys;sys.argv=['x']
import osy73m as M;M.init()
W={w[0]:w for w in json.loads(json.loads(open('wlx.txt').read().strip()[5:]))};R=json.load(open('potz.json'))+[[30,None,-972,-1700,-965,-1660,0]];s=6;n=50;o=[]
for r in R:
    cx,cz=(r[2]+r[4])/2,(r[3]+r[5])/2;X,Z=np.meshgrid(cx-n/2+np.arange(n*s)/s,cz-n/2+np.arange(n*s)/s);c=np.nan_to_num(M.smp(X,Z));I=Image.fromarray(np.clip(255*(c/255)**.55,0,255).astype('u1'));d=ImageDraw.Draw(I)
    for w in W.values():
        p=[((a-cx+n/2)*s,(b-cz+n/2)*s) for a,b in zip(w[4][::2],w[4][1::2])];d.line(p,fill=(255,0,0) if w[3] else (0,255,255),width=1)
    d.text((2,2),f'{r[1]} {r[2]},{r[3]}',fill=(255,255,0));o.append(I)
k=6;S=Image.new('RGB',(k*304,-(-len(o)//k)*304))
for i,I in enumerate(o):S.paste(I,(i%k*304,i//k*304))
S.save('potl.jpg',quality=88);print(S.size)
