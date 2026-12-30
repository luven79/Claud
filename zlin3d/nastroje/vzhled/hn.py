# list jen nových pohledů: hn.py out p_od p_do
import json,sys,os
from PIL import Image,ImageDraw
W=json.load(open('cerp/hv_proc.json'));V=[q for q in json.load(open('cerp/hv.json')) if os.path.exists(f'cerp/hv/n_{q[0]}.jpg')][int(sys.argv[2]):int(sys.argv[3])]
w,h=640,292;C=3;n=(len(V)+C-1)//C;o=Image.new('RGB',(C*w,n*h));d=ImageDraw.Draw(o)
for i,q in enumerate(V):
    x=i%C*w;y=i//C*h;o.paste(Image.open(f'cerp/hv/n_{q[0]}.jpg').resize((w,h)),(x,y));t=f"{q[0]} {q[6][:26]} {W[q[0]]}"[:100];d.rectangle((x,y,x+len(t)*6+4,y+12),fill=0);d.text((x+2,y),t,fill=(255,255,0))
o.save(sys.argv[1],quality=86);print(len(V))
