import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
R=json.load(open('sirs.json'));C={c[0]:c for c in json.loads(json.loads(open('cst2.txt').read()[5:]))};R=[[r[2],r[5],r[6],r[7],r[12]] for r in R]+[[2282,4,8.2,0,[-552,-318]],[2282,4,8.2,0,[-519,-286]]]
W=310;r=16;k=W/2/r;o=Image.new('RGB',(6*(W+4),4*(W+4)))
for n,(i,w,T,of,(x,z)) in enumerate(R[:24]):
    im=Image.new('RGB',(W,W))
    for a in range(math.floor((x-r)/250),math.floor((x+r)/250)+1):
        for b in range(math.floor((z-r)/250),math.floor((z+r)/250)+1):
            try:q=Image.open(f'hi/{a}_{b}.jpg').convert('RGB')
            except Exception:continue
            x0,z0,x1,z1=[max(0,x-r-a*250),max(0,z-r-b*250),min(250,x+r-a*250),min(250,z+r-b*250)];q=q.crop((int(x0*q.width/250),int(z0*q.height/250),int(x1*q.width/250),int(z1*q.height/250))).resize((max(1,round((x1-x0)*k)),max(1,round((z1-z0)*k))));im.paste(q,(round((x0+a*250-x+r)*k),round((z0+b*250-z+r)*k)))
    d=ImageDraw.Draw(im)
    for c in C.values():
        l=np.array(c[4],float).reshape(-1,2)
        if len(l)<2 or l[:,0].max()<x-r or l[:,0].min()>x+r or l[:,1].max()<z-r or l[:,1].min()>z+r:continue
        for a,b in zip(l,l[1:]):
            L=np.hypot(*(b-a))
            if L<.05:continue
            N=np.array([-(b-a)[1],(b-a)[0]])/L
            for h,col in(((c[2] or 4)/2,(255,255,0)),)+(((T/2),(255,40,40)),)*(c[0]==i):
                for s in(-1,1):e=N*(s*h+(of if col[1]==40 else 0));d.line([tuple((np.array(p)+e-[x-r,z-r])*k) for p in(a,b)],fill=col)
    d.text((3,2),f'{i} {w}->{T} ({x},{z})',fill=(255,255,255));o.paste(im,(n%6*(W+4),n//6*(W+4)))
o.save('sirs.png')
