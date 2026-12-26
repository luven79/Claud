import json,sys,math,numpy as np
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
V=[(v[0]//4,0,'m' if v[1]>=-3500 else 'z',0,(v[1],v[2])) for v in json.load(open('pasy.json'))];a,b=map(int,sys.argv[2:4]);V=V[a:b] if len(sys.argv)<5 else V[a:b:int(sys.argv[4])];W=270;R={n:np.load(f't5/pasy_{n}.npy')*2 for n in 'mz'};o=Image.new('RGB',(7*274,-(-len(V)//7)*274))
for n,v in enumerate(V):
    x,z=v[4];x0={'m':-3500,'z':-7250}[v[2]];r=min(90,max(22,math.sqrt(v[0]*4)*.75));k=W/2/r;w=Image.new('RGB',(W,W))
    for i in range(math.floor((x-r)/250),math.floor((x+r)/250)+1):
        for j in range(math.floor((z-r)/250),math.floor((z+r)/250)+1):
            try:im=Image.open(f'hi/{i}_{j}.jpg').convert('RGB').resize((int(250*k),)*2)
            except Exception:continue
            w.paste(im,(round((i*250-x+r)*k),round((j*250-z+r)*k)))
    X=int((x-r-x0)/2);Z=int((z-r+6800)/2);m=int(r)+2;q=R[v[2]][max(0,Z):Z+m,max(0,X):X+m]==2;d=ImageDraw.Draw(w)
    for jj,ii in zip(*np.nonzero(q)):
        px=((max(0,X)+ii)*2+1+x0-x+r)*k;pz=((max(0,Z)+jj)*2+1-6800-z+r)*k;d.point((px,pz),fill=(255,0,0));d.point((px+1,pz),fill=(255,0,0))
    d.text((2,0),f'{x},{z} {v[0]*4}m2',fill=(255,255,0));o.paste(w,(n%7*274,n//7*274))
o.save(sys.argv[1])
