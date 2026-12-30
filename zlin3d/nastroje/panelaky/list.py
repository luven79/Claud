import json,sys,numpy as np
sys.path.insert(0,'.')
from PIL import Image,ImageDraw
import osy73m as M;M.init()
q=json.loads(json.loads(open('slep.txt').read()[5:]));B=[o for o in q if o[1]=='panelak' and o[6]<.25]
B.sort(key=lambda o:(o[5]//60,o[4]));N=300;R=19
json.dump([o[0] for o in B],open('nem3/poradi.json','w'))
for s in range(0,len(B),24):
    im=Image.new('RGB',(6*N,4*N))
    for k,o in enumerate(B[s:s+24]):
        r=max(R,(o[5]**.5)*.95) ;g=(np.arange(N)+.5)/N*2*r-r;X,Z=np.meshgrid(o[2]+g+.8,o[3]+g+.5);C=np.asarray(M.smp(X,Z)).reshape(N,N,3).astype(float)
        C=255*(C/255)**.6;t=Image.fromarray(np.clip(C,0,255).astype('uint8'));ImageDraw.Draw(t).text((4,4),f'{o[0]} h{o[4]}',fill=(255,255,0));im.paste(t,(k%6*N,k//6*N))
    im.save(f'nem3/L{s//24}.jpg',quality=90)
print(len(B))
