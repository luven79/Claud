"""avn.py out half cx,cz cols: ortofoto s obrysy av (cervena), ox osy, maska travy (zelene tecky)"""
import json,sys,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
s=json.load(open('/home/user/Claud/zlin3d/zlin_sirky.json'));H=np.load('hrM.npy',mmap_mode='r')
R=float(sys.argv[2]);T=[]
for c in sys.argv[3:]:
    cx,cz=map(float,c.split(','));n=900;g=(np.arange(n)+.5)/n*2*R-R;X,Z=np.meshgrid(cx+g,cz+g);C=np.nan_to_num(M.smp(X,Z)).astype(float);I=255*(np.clip(C,0,255)/255)**.6
    m=H[((Z+6800)*2).astype(int),((X+7250)*2).astype(int)]>0;ed=m&~(np.roll(m,2,0)&np.roll(m,2,1)&np.roll(m,-2,0)&np.roll(m,-2,1));I[ed]=(0,255,0)
    I=Image.fromarray(I.astype('u1'));d=ImageDraw.Draw(I)
    for k,a in enumerate(s['av']):
        p=np.array(a[1]).reshape(-1,2)
        if (np.abs(p-(cx,cz)).max(1)<R).any():
            q=[tuple(v) for v in (p-(cx-R,cz-R))/(2*R)*n];d.line(q+q[:1],fill=(255,0,0),width=2)
            for j,(u,v) in enumerate(q):
                if 0<u<n and 0<v<n:d.text((u+2,v),f'{k}:{j}',fill=(255,200,0))
    for v in range(int(np.ceil((cx-R)/10)*10),int(cx+R),10):d.text(((v-cx+R)/(2*R)*n,0),str(v),fill=(0,255,255));d.line([((v-cx+R)/(2*R)*n,12),((v-cx+R)/(2*R)*n,20)],fill=(0,255,255))
    for v in range(int(np.ceil((cz-R)/10)*10),int(cz+R),10):d.text((0,(v-cz+R)/(2*R)*n),str(v),fill=(0,255,255))
    T.append(np.array(I))
Image.fromarray(np.hstack(T)).save(sys.argv[1],quality=88)
