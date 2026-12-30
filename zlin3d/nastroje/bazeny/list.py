import json,numpy as np,sys
from PIL import Image,ImageDraw
import osy73m as M;M.init()
C=[c for c in json.load(open('baz/kand.json')) if c[7] in(1,2,3,7,5)]
C.sort(key=lambda c:(c[7]==5,-c[2]));json.dump(C,open('baz/kv.json','w'));n=108
for s in range(0,len(C),n):
    im=Image.new('RGB',(12*132,9*132))
    for i,c in enumerate(C[s:s+n]):
        o=(np.arange(128)+.5)/128*18-9;X,Z=np.meshgrid(c[0]+o,c[1]+o);a=np.asarray(M.smp(X,Z)).astype(float).clip(0,255);a=255*(a/255)**.7
        t=Image.fromarray(a.astype(np.uint8));d=ImageDraw.Draw(t);d.rectangle((0,0,26,10),fill=0);d.text((1,0),str(s+i),fill=(255,255,0));im.paste(t,(i%12*132,i//12*132))
    im.save(f'baz/k{s//n}.jpg',quality=88)
print(len(C))
