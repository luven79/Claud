# kontrolní listy: budovy seřazené podle nejvyšší pravděpodobnosti; python3 solra.py od do soubor
import json,sys,math,os,numpy as np
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/'
A=[e for w in range(3) for e in json.load(open(S+f'sola/r{w}.json'))];p=np.load(S+'sola/rp.npy');by={}
for k,e in enumerate(A):
    if e[13]==0:by.setdefault(e[0],[]).append(k)
O=sorted(by,key=lambda i:-max(p[k] for k in by[i]))
LB=json.load(open(S+'sola/rlab.json')) if os.path.exists(S+'sola/rlab.json') else {}
O=[i for i in O if str(i) not in LB];json.dump([int(i) for i in O],open(S+'sola/poradi.json','w'))
a0,a1=int(sys.argv[1]),int(sys.argv[2]);nc=10;W,H=190,204;L=O[a0:a1];im=Image.new('RGB',(W*nc,H*math.ceil(len(L)/nc)));C={}
def til(a,b):
    if (a,b) not in C:
        if len(C)>40:C.clear()
        f=S+f'hi/{a}_{b}.jpg'
        try:C[a,b]=Image.open(f).convert('RGB').resize((2000,2000))
        except Exception:C[a,b]=Image.new('RGB',(2000,2000))
    return C[a,b]
for n,i in enumerate(L):
    ks=sorted(by[i],key=lambda k:-p[k])[:12];b=A[ks[0]];cx,cz=b[1],b[2];hw=min(22,max(9,max(b[3],b[4])/2+5));t=Image.new('RGB',(int(hw*16),int(hw*16)))
    for a in range(math.floor((cx-hw)/250),math.floor((cx+hw)/250)+1):
        for c in range(math.floor((cz-hw)/250),math.floor((cz+hw)/250)+1):t.paste(til(a,c),(round((a*250-cx+hw)*8),round((c*250-cz+hw)*8)))
    q=(n%nc*W,n//nc*H);im.paste(t.resize((186,186),Image.LANCZOS),q);d=ImageDraw.Draw(im);f=186/(2*hw)
    e=b;an=math.radians(e[5]);P=[(q[0]+(hw+u*math.cos(an)-v*math.sin(an))*f,q[1]+(hw+u*math.sin(an)+v*math.cos(an))*f) for u,v in((-e[3]/2,-e[4]/2),(e[3]/2,-e[4]/2),(e[3]/2,e[4]/2),(-e[3]/2,e[4]/2))]
    for u in P:d.rectangle([u[0]-1,u[1]-1,u[0]+1,u[1]+1],fill=(255,230,0))
    d.text((q[0]+2,q[1]+188),f'{a0+n}  p{p[ks[0]]:.2f}',fill=(255,255,255))
im.save(S+sys.argv[3])
print(len(O),[sum(max(p[k] for k in by[i])>t for i in O) for t in(.3,.2,.15,.12,.1)])
