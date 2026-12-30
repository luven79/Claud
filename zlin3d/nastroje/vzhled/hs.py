import json,sys,os
from PIL import Image,ImageDraw
V=json.load(open('cerp/hv.json'));a,b=int(sys.argv[2]),int(sys.argv[3]);W,H=480,222;C=2
v=V[a:b];n=(len(v)+C-1)//C;o=Image.new('RGB',(C*(2*W+6),n*(H+2)));d=ImageDraw.Draw(o)
for i,q in enumerate(v):
    x=i%C*(2*W+6);y=i//C*(H+2)
    for k,p in enumerate('sn'):
        f=f'cerp/hv/{p}_{q[0]}.jpg'
        if os.path.exists(f):
            im=Image.open(f);o.paste(im.resize((W,H)),(x+k*W,y))
    d.rectangle((x,y,x+230,y+12),fill=0);d.text((x+2,y),f'{q[0]} {q[6][:30]}',fill=(255,255,0))
o.save(sys.argv[1],quality=86)
