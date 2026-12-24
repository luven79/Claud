# kontrolní listy: žlutě nové plochy s číslem, azurově dosavadní; python3 solrw.py od do soubor
import json,sys,math
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';V=json.load(open(S+'sola/vid.json'));P=json.load(open(S+'sola/doplnky_pred.json'))['p'];by={}
for v in V:by.setdefault(v[0],[]).append(v)
O=sorted(by);a0,a1=int(sys.argv[1]),int(sys.argv[2]);T=O[a0:a1];nc=10;W=190;im=Image.new('RGB',(W*nc,(W+12)*math.ceil(len(T)/nc)));C={};print(len(O),len(V))
def til(a,b):
    if (a,b) not in C:
        if len(C)>40:C.clear()
        f=S+f'hi/{a}_{b}.jpg'
        try:C[a,b]=Image.open(f).convert('RGB').resize((2000,2000))
        except Exception:C[a,b]=Image.new('RGB',(2000,2000))
    return C[a,b]

def bod(x,z,w,h,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return [(x+u*w*c-v*h*s,z+u*w*s+v*h*c) for u,v in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5),(-.5,-.5))]
for n,i in enumerate(T):
    Q=by[i];cx=(min(e[2] for e in Q)+max(e[2] for e in Q))/2;cz=(min(e[3] for e in Q)+max(e[3] for e in Q))/2
    hw=min(34,max(9,max(max(e[2] for e in Q)-min(e[2] for e in Q),max(e[3] for e in Q)-min(e[3] for e in Q))/2+6));t=Image.new('RGB',(int(hw*16),int(hw*16)))
    for a in range(math.floor((cx-hw)/250),math.floor((cx+hw)/250)+1):
        for c in range(math.floor((cz-hw)/250),math.floor((cz+hw)/250)+1):t.paste(til(a,c),(round((a*250-cx+hw)*8),round((c*250-cz+hw)*8)))
    f=186/(2*hw);t=t.resize((186,186),Image.LANCZOS);d=ImageDraw.Draw(t)
    for o in P:
        x,z=o[0]/10-Q[0][7],o[1]/10-Q[0][8]
        if abs(x-cx)<hw+15 and abs(z-cz)<hw+15:d.line([((X-cx+hw)*f,(Y-cz+hw)*f) for X,Y in bod(x,z,o[2]/10,o[3]/10,o[4]/10)],fill=(0,230,255))
    for e in Q:
        d.line([((X-cx+hw)*f,(Y-cz+hw)*f) for X,Y in bod(*e[2:7])],fill=(255,235,0));
        if len(Q)>1:d.text(((e[2]-cx+hw)*f-3,(e[3]-cz+hw)*f-5),str(e[1]),fill=(255,60,60))
    q=(n%nc*W,n//nc*(W+12));im.paste(t,q);ImageDraw.Draw(im).text((q[0]+2,q[1]+187),str(a0+n),fill=(255,255,255))
im.save(S+sys.argv[3])
