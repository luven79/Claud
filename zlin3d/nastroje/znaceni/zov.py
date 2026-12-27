import json,sys,math,numpy as np,autg_f as g
from PIL import Image,ImageDraw
F=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));N=json.load(open('znaceni68.json'));O=Image.new('RGB',(1500,0+500*((len(sys.argv)-1))))
for n,t in enumerate(sys.argv[1:]):
    x,z,r=map(float,t.split(','));s=500;k=s/2/r;ims=[g.vyr(x,z,r,s) for _ in range(3)];f=lambda a,b:((a-x+r)*k,(b-z+r)*k)
    d=ImageDraw.Draw(ims[1]);a,b=math.floor(x/250),math.floor(z/250)
    for e in json.load(open(f'znac68/{a}_{b}.json')):
        if e['t'] in 'ra':u,v=math.cos(e['a'])*e['l']/2,math.sin(e['a'])*e['l']/2;p=(e['c'][0]-u,e['c'][1]-v,e['c'][0]+u,e['c'][1]+v);c=(255,60,60) if e['t']=='r' else (80,255,80)
        else:p=e['p'][:4];c=(90,160,255)
        d.line([f(*p[:2]),f(*p[2:])],fill=c,width=2)
    d=ImageDraw.Draw(ims[2])
    for l in F['l']:q=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20;d.line([f(*p) for p in q],fill=(255,0,0),width=2)
    for X,Z,L,w,A in np.array(F['r'],float).reshape(-1,5):
        X/=20;Z/=20;L/=20;A/=1000
        if abs(X-x)<r and abs(Z-z)<r:u,v=math.cos(A)*L/2,math.sin(A)*L/2;d.line([f(X-u,Z-v),f(X+u,Z+v)],fill=(255,255,0),width=2)
    for q in F['p']:q=np.cumsum(np.array(q,float).reshape(-1,2),0)/20;d.polygon([f(*p) for p in q],outline=(0,255,0))
    for i in range(3):O.paste(ims[i],(500*i,500*n))
O.save('zov.jpg',quality=88)
