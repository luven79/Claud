# zv.py soubor.png půlšířka px_na_m sloupců x z x z … : výřezy ortofota s metrovou mřížkou po 5 m na okraji a křížkem ve středu
import sys,glob
from PIL import Image,ImageDraw
f,r,s,c=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]);a=list(map(float,sys.argv[5:]));n=len(a)//2;W=int(2*r*s)
o=Image.new('RGB',(c*(W+4),((n+c-1)//c)*(W+4)))
for k in range(n):
    x,z=a[2*k:2*k+2];im=Image.new('RGB',(int(16*r),)*2)
    for i in range(int((x-r)//250),int((x+r)//250)+1):
        for j in range(int((z-r)//250),int((z+r)//250)+1):
            try:t=Image.open(f'hi/{i}_{j}.jpg').convert('RGB')
            except Exception:continue
            t=t if t.size[0]==2000 else t.resize((2000,2000));im.paste(t,(round((i*250-x+r)*8),round((j*250-z+r)*8)))
    im=im.resize((W,W),3);d=ImageDraw.Draw(im)
    for q in range(-int(r),int(r)+1):
        if q%5==0:
            p=(q+r)*s;l=8 if q%10 else 14;d.line([p,0,p,l],fill=(255,255,0));d.line([0,p,l,p],fill=(255,255,0))
    d.line([W/2-4,W/2,W/2+4,W/2],fill=(255,0,0));d.line([W/2,W/2-4,W/2,W/2+4],fill=(255,0,0));d.text((18,16),f'{x:.0f},{z:.0f}',fill=(255,255,0))
    o.paste(im,(k%c*(W+4),k//c*(W+4)))
o.save(f)
