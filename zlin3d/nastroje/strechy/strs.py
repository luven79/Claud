import json,glob,sys,numpy as np
from PIL import Image,ImageDraw
A=[e for f in glob.glob('strb/?.json') for e in json.load(open(f))]
D=lambda e:np.mean(np.abs(np.array(e[4])-e[3]))
B=[e for e in A if D(e)>float(sys.argv[2]) and e[2]>float(sys.argv[3])];rng=np.random.RandomState(int(sys.argv[4]));print(len(A),len(B));rng.shuffle(B:=list(range(len(B))) ) if 0 else None
idx=rng.choice(len(B),min(98,len(B)),replace=False);o=Image.new('RGB',(14*134,7*160))
for q,i in enumerate(idx):
    e=B[i];x,z=e[7],e[8];r=max(12,min(60,e[2]**.5*.9));im=Image.new('RGB',(int(r*16),int(r*16)))
    for a in range(int((x-r)//250),int((x+r)//250)+1):
        for b in range(int((z-r)//250),int((z+r)//250)+1):
            try:t=Image.open(f'hi/{a}_{b}.jpg').convert('RGB')
            except Exception:continue
            if t.size[0]!=2000:t=t.resize((2000,2000))
            im.paste(t,(int((a*250-x+r)*8),int((b*250-z+r)*8)))
    X,Y=q%14*134,q//14*160;o.paste(im.resize((130,130)),(X,Y));d=ImageDraw.Draw(o);d.rectangle([X,Y+131,X+64,Y+156],fill=tuple(e[3]));d.rectangle([X+65,Y+131,X+130,Y+156],fill=tuple(e[4]))
o.save(sys.argv[1])
