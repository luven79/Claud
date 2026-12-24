import json,math,random,sys,numpy as np
from PIL import Image,ImageDraw
exec(open('/tmp/claude-0/s/296628641854/scratchpad/stin.py').read().split("M=json.load")[0])
M={m[0]:m for m in json.load(open(S+'strd.json'))};R=json.load(open(S+'sloz.json'));random.seed(int(sys.argv[1]))
G=[r for r in R if r[3]<.62*r[2] and r[3]<.75]
if len(sys.argv)>2 and sys.argv[2]=='p':G=[r for r in G if M[r[0]][3]['t']==1]
if len(sys.argv)>2 and sys.argv[2]=='s':G=[r for r in G if M[r[0]][3]['t']>1]
if len(sys.argv)>2 and sys.argv[2]=='v':G=[r for r in G if len(r[5])>1]
print(len(G));H=14
def crop(x,z,H,px):
    im=Image.new('RGB',(px,px))
    a,b=int((x-H)//250),int((z-H)//250)
    for u in(0,1):
        for v in(0,1):
            t=tile(a+u,b+v)
            if t is None:continue
            bx=tuple(int(q*8) for q in(x-H-(a+u)*250,z-H-(b+v)*250,x+H-(a+u)*250,z+H-(b+v)*250));im.paste(Image.fromarray(t).crop(bx).resize((px,px)),(0,0),Image.new('L',(2000,2000),255).crop(bx).resize((px,px)))
    return im
L=random.sample(G,min(48,len(G)));W=Image.new('RGB',(8*238,6*238))
for n,r in enumerate(L):
    m=M[r[0]];p=m[4];x=(min(p[::2])+max(p[::2]))/2;z=(min(p[1::2])+max(p[1::2]))/2;im=crop(x+.13*(m[1] or 5),z+.065*(m[1] or 5),H,234);d=ImageDraw.Draw(im);K=234/2/H;f=lambda a,b:((a-x+H)*K,(b-z+H)*K)
    d.polygon([f(p[j],p[j+1]) for j in range(0,len(p),2)],outline=(255,255,0));co,si=math.cos(r[4]),math.sin(r[4]);g=lambda a,b:f(a*co-b*si,a*si+b*co)
    for c,q in zip([(0,255,255),(255,0,255),(0,255,0),(255,140,0)],r[5]):
        p0,p1,q0,q1,ax,h,e,s=q;d.polygon([g(p0,q0),g(p1,q0),g(p1,q1),g(p0,q1)],outline=c)
        u=(lambda a,b:g(b,a)) if ax else g
        if ax:p0,p1,q0,q1=q0,q1,p0,p1
        w=(q1-q0)/2;qc=(q0+q1)/2;a=p0+(w if h&1 else 0);b=p1-(w if h&2 else 0)
        if b<a:a=b=(a+b)/2
        d.line([u(a,qc),u(b,qc)],fill=c,width=2)
        if h&1:d.line([u(p0,q0),u(a,qc),u(p0,q1)],fill=c)
        if h&2:d.line([u(p1,q0),u(b,qc),u(p1,q1)],fill=c)
    d.text((2,2),f'{r[0]} t{m[3]["t"]} {r[1]}/{r[2]}/{r[3]}',fill=(255,255,255));W.paste(im,(n%8*238,n//8*238))
W.save(S+'z1.png')
