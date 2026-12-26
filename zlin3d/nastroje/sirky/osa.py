# osa.py vystup x0 z0 x1 z1 px/m [id…] : ortofoto s osami cest (červeně zadané, ostatní modře + číslo)
import sys,json,math,numpy as np
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
f=sys.argv[1];x0,z0,x1,z1,k=map(float,sys.argv[2:7]);ID=set(map(int,sys.argv[7:]));W,H=int((x1-x0)*k),int((z1-z0)*k);o=Image.new('RGB',(W,H));t=int(250*k)
for a in range(math.floor(x0/250),math.floor(x1/250)+1):
    for b in range(math.floor(z0/250),math.floor(z1/250)+1):
        try:o.paste(Image.open(f'hi/{a}_{b}.jpg').convert('RGB').resize((t,t)),(round((a*250-x0)*k),round((b*250-z0)*k)))
        except Exception:pass
o=o.point([min(255,int(255*(v/255)**.65)) for v in range(256)]*3);d=ImageDraw.Draw(o)
for p in json.loads(json.loads(open('cst.txt').read()[5:])):
    l=np.array(p[4]).reshape(-1,2)
    if l[:,0].max()<x0 or l[:,0].min()>x1 or l[:,1].max()<z0 or l[:,1].min()>z1:continue
    q=[((x-x0)*k,(z-z0)*k) for x,z in l];d.line(q,fill=(255,0,0) if p[0] in ID else (0,120,255) if p[1] in('footway','path','steps','cycleway','pedestrian') else (255,200,0),width=1)
    for u,v in q[len(q)//2:]+q:
        if 5<u<W-30 and 5<v<H-12:d.text((u+2,v),str(p[0]),fill=(255,255,255));break
s=20 if k>=5 else 50
for x in range(math.ceil(x0/s)*s,int(x1)+1,s):d.text(((x-x0)*k,0),str(x),fill=(0,255,0));d.line([((x-x0)*k,0),((x-x0)*k,8)],fill=(0,255,0))
for z in range(math.ceil(z0/s)*s,int(z1)+1,s):d.text((0,(z-z0)*k),str(z),fill=(0,255,0));d.line([(0,(z-z0)*k),(8,(z-z0)*k)],fill=(0,255,0))
o.save(f)
