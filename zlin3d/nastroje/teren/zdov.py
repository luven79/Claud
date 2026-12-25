# zdov.py: nové zdi na ortofotu, vlevo čistý výřez, vpravo s linií (červená; tečky = horní strana)
import json,sys,os,math,numpy as np
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';W=json.load(open(S+'t5/zdiN.json'));C={}
def til(a,b):
    if (a,b) not in C:
        f=S+f'hi/{a}_{b}.jpg';C[a,b]=Image.open(f).convert('RGB').resize((2000,2000)) if os.path.exists(f) else Image.new('RGB',(2000,2000))
    return C[a,b]
a0,a1=int(sys.argv[1]),int(sys.argv[2]);nc=3;w=330;o=Image.new('RGB',(nc*(2*w+10),math.ceil((a1-a0)/nc)*(w+16)))
for k,q in enumerate(W[a0:a1]):
    r=np.array(q[0]).reshape(-1,2);cx,cz=(r.min(0)+r.max(0))/2;hw=max(14,np.ptp(r,axis=0).max()/2+8);t=Image.new('RGB',(int(hw*16),)*2)
    for a in range(math.floor((cx-hw)/250),math.floor((cx+hw)/250)+1):
        for b in range(math.floor((cz-hw)/250),math.floor((cz+hw)/250)+1):t.paste(til(a,b),(round((a*250-cx+hw)*8),round((b*250-cz+hw)*8)))
    x,y=k%nc*(2*w+10),k//nc*(w+16);o.paste(t.resize((w,w)),(x,y));d=ImageDraw.Draw(t);P=(r-[cx,cz]+hw)*8;d.line([tuple(p) for p in P],fill=(255,0,0),width=max(2,int(hw/6)))
    for p,e in zip(P[:-1],P[1:]):
        v=(e-p)/np.hypot(*(e-p));m=(p+e)/2+np.array([-v[1],v[0]])*16;d.ellipse([m[0]-5,m[1]-5,m[0]+5,m[1]+5],fill=(255,255,0))
    o.paste(t.resize((w,w)),(x+w+2,y));ImageDraw.Draw(o).text((x,y+w+2),f'{a0+k}: {cx:.0f},{cz:.0f} skok {q[1]} m, {q[2]} m',fill=(255,255,255))
o.save(S+'zd.png');print(o.size)
