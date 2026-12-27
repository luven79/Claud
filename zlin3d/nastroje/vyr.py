# výřez ortofota: python3 vyr.py x z výška_kamery ... (stejné pole jako render 1000x600, fov 60)
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import sys
from PIL import Image
S_='/tmp/claude-0/s/296628641854/scratchpad/';a=list(map(float,sys.argv[1:]));n=len(a)//3;W=Image.new('RGB',(952*2,437*((n+1)//2)))
for k in range(n):
    x,z,h=a[k*3:k*3+3];hh=h*math.tan(math.radians(30));hw=hh*946/431;im=Image.new('RGB',(int(hw*2*8),int(hh*2*8)))
    x0,z0=x-hw,z-hh
    for f in __import__('glob').glob(S_+'hi/*_*.jpg'):
        i,j=map(int,os.path.basename(f)[:-4].split('_')[:2]);X,Y=i*250,j*250
        if X+250<x0 or X>x0+2*hw or Y+250<z0 or Y>z0+2*hh:continue
        t=Image.open(f).convert('RGB');s=t.size[0]/250;t=t if t.size==(2000,2000) else t.resize((2000,2000));im.paste(t,(int((X-x0)*8),int((Y-z0)*8)))
    W.paste(im.resize((946,431)),((k%2)*952,(k//2)*437))
W.save(S_+'vyr.png')
