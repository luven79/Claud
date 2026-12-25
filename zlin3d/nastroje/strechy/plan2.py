import json,sys,numpy as np
from PIL import Image,ImageDraw
from cleny import dsm,gr
D={q[0]:q for q in json.loads(json.loads(open('dum55.txt').read()[5:]))};K=9;out=[]
for i in map(int,sys.argv[1:]):
    R=[np.array(r).reshape(-1,2) for r in D[i][1]];p=R[0];x0,z0=p.min(0)-3;x1,z1=p.max(0)+3;W,H=int((x1-x0)*K),int((z1-z0)*K)
    im=Image.new('RGB',(W,H+14),'#223');d=ImageDraw.Draw(im);g=float(np.median(gr(p[:,0],p[:,1])))
    X,Z=np.meshgrid(np.arange(x0,x1,.5),np.arange(z0,z1,.5));V=np.asarray(dsm(X.ravel(),Z.ravel()),float).reshape(X.shape);t=np.clip((V-g+1)/17,0,1);t=np.nan_to_num(t)
    c=np.stack([255*t,255*(1-abs(2*t-1)),255*(1-t)],-1).astype('u1');im.paste(Image.fromarray(c).resize((W,H),0),(0,14))
    P=lambda q:((q[0]-x0)*K,(q[1]-z0)*K+14)
    for r in R:d.line([P(q) for q in r]+[P(r[0])],fill='white',width=2)
    for x in np.arange(x0+4,x1,5):
        for z in np.arange(z0+4,z1,4):d.text(P((x,z)),f'{V[int((z-z0)*2),int((x-x0)*2)]:.1f}',fill='black')
    for r in R:[d.text(P(q),f'{q[0]:.0f},{q[1]:.0f}',fill='white',stroke_width=2,stroke_fill='red') for q in r]
    d.text((2,0),f'{i} g={g:.1f}',fill='white');out.append(im)
w=sum(o.width for o in out);h=max(o.height for o in out);q=Image.new('RGB',(w,h));x=0
for o in out:q.paste(o,(x,0));x+=o.width
q.save('s3.png');print(q.size)
