import json,numpy as np,osy73m as M
from PIL import Image,ImageDraw
M.init();Q=json.load(open('stop73.json'));K=9;w=13;n=int(w*K);A=[q for q in Q if q[2]];B=[q for q in Q if not q[2]]
def sh(L,out,ar):
    C=14;o=Image.new('RGB',(C*(n+2),((len(L)+C-1)//C)*(n+2)));
    for k,q in enumerate(L):
        c=(np.array(q[0])+q[1])/2 if not ar else np.array(q[0]);X,Z=np.meshgrid(c[0]+np.arange(-w/2,w/2,1/K),c[1]+np.arange(-w/2,w/2,1/K));im=np.nan_to_num(M.smp(X,Z))[:n,:n];I=Image.fromarray((np.clip((im/255)**.7,0,1)*255).astype('u1'));d=ImageDraw.Draw(I)
        if not ar:
            for p in(q[0],q[1]):x,y=(np.array(p)-c+w/2)*K;d.ellipse((x-2,y-2,x+2,y+2),fill=(255,0,255))
        d.text((2,2),str(k),fill=(0,255,0));o.paste(I,(k%C*(n+2),k//C*(n+2)))
    o.save(out,quality=88)
sh(A,'st0.jpg',0);sh(B,'st1.jpg',1)
