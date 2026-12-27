# autg.py: kontaktní listy ortofota kolem vybraných aut (index řádku v zlin_auta.json)
import numpy as np,sys,math,functools
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
L=np.load('autsel.npy').astype(int);q=np.load('autch.npy')
@functools.lru_cache(12)
def T(a,b):
    try:return Image.open(f'hi/{a}_{b}.jpg').convert('RGB')
    except Exception:return None
def vyr(x,z,r,px):
    im=Image.new('RGB',(px,px));k=px/(2*r)
    for a in range(int((x-r)//250),int((x+r)//250)+1):
        for b in range(int((z-r)//250),int((z+r)//250)+1):
            t=T(a,b)
            if t is None:continue
            s=t.size[0]/250;sz=t.size[1]/250;X0,X1=max(x-r,a*250),min(x+r,a*250+250);Z0,Z1=max(z-r,b*250),min(z+r,b*250+250);w,h=int(round((X1-X0)*k)),int(round((Z1-Z0)*k))
            if w<1 or h<1:continue
            im.paste(t.crop((round((X0-a*250)*s),round((Z0-b*250)*sz),round((X1-a*250)*s),round((Z1-b*250)*sz))).resize((w,h),3),(round((X0-x+r)*k),round((Z0-z+r)*k)))
    return im
