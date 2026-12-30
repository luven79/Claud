import sys,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'.')
import osy73m as M;M.init()
# vyr9.py out r s x,z ...
out,r,n=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);P=[tuple(map(float,a.split(','))) for a in sys.argv[4:]];c=3;im=Image.new('RGB',(c*n+c*4,((len(P)+c-1)//c)*(n+4)))
for i,(x,z) in enumerate(P):
    o=(np.arange(n)+.5)/n*2*r-r;X,Z=np.meshgrid(x+o,z+o);A=np.nan_to_num(np.asarray(M.smp(X,Z)).astype(float)).clip(0,255);t=Image.fromarray((255*(A/255)**.65).astype(np.uint8));d=ImageDraw.Draw(t)
    for k in range(-int(r)//10*10,int(r)+1,10):
        p=(k+r)/(2*r)*n;d.line([(p,0),(p,6)],fill=(255,0,0));d.line([(0,p),(6,p)],fill=(255,0,0))
    d.text((8,8),f'{x:.0f} {z:.0f}',fill=(255,255,0));im.paste(t,(i%c*(n+4),i//c*(n+4)))
im.save(out,quality=90)
