import json,numpy as np,osy73m as M
from PIL import Image,ImageDraw
M.init();L=json.load(open('autz84.json'));S=130;N=11
for p in range(0,len(L),77):
    o=Image.new('RGB',(N*(S+3),7*(S+3)));
    for q,(k,x,z,a,g) in enumerate(L[p:p+77]):
        s=.125;u=(np.arange(S)-S/2+.5)*s;X,Z=np.meshgrid(x+u,z+u);c=np.clip(255*(np.asarray(M.smp(X,Z),float)/255)**.6,0,255).astype('u1');im=Image.fromarray(c);d=ImageDraw.Draw(im)
        for e in((2,2,18,2),(2,2,2,2)):pass
        for w in(-1,1):
            d.line((S/2+w*30,S/2,S/2+w*40,S/2),fill=(255,60,60));d.line((S/2,S/2+w*30,S/2,S/2+w*40),fill=(255,60,60))
        d.rectangle((0,0,26,11),fill=(0,0,0));d.text((2,0),str(p+q),fill=(255,255,0));o.paste(im,(q%N*(S+3),q//N*(S+3)))
    o.save(f'al84_{p//77}.jpg',quality=88)
