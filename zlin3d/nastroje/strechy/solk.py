import json,sys,math,numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon
from recto import rec
from nost import mrect
from rezy import D
J=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'));T=[]
for i in map(int,sys.argv[2:]):
    r=D[i][1][0];m=mrect(r);u=m[1];a=math.atan2(u[1],u[0]);W=m[3]-m[2];H=m[5]-m[4];pc=(m[2]+m[3])/2;qc=(m[4]+m[5])/2
    if W<H:a+=math.pi/2;W,H=H,W
    x=pc*u[0]-qc*u[1];z=pc*u[1]+qc*u[0];W=min(W+8,130);H=min(H+8,80);im=Image.fromarray(rec(x,z,a,W,H,8));k=620/im.width;im=im.resize((620,int(im.height*k)));o=Image.new('RGB',(1240,im.height+14));o.paste(im,(0,14));o.paste(im,(620,14));d=ImageDraw.Draw(o);d.text((2,1),f'{i} {round(x)} {round(z)}',fill='white');c,s=math.cos(a),math.sin(a)
    for q in J['p']:
        t=q[4]/10*math.pi/180;P=[]
        for e,f in((-1,-1),(1,-1),(1,1),(-1,1)):
            X=q[0]/10+e*q[2]/20*math.cos(t)-f*q[3]/20*math.sin(t)-x;Z=q[1]/10+e*q[2]/20*math.sin(t)+f*q[3]/20*math.cos(t)-z;P.append((620+(X*c+Z*s+W/2)*8*k,14+(-X*s+Z*c+H/2)*8*k))
        if all(p[0]>620 for p in P) and all(14<p[1]<o.height for p in P):d.polygon(P,outline='red')
    T.append(o)
R=[[],[]];h=[0,0]
for o in T:
    j=0 if h[0]<=h[1] else 1;R[j].append((o,h[j]));h[j]+=o.height+3
O=Image.new('RGB',(2483,max(h)))
for j in(0,1):
    for o,y in R[j]:O.paste(o,(j*1243,y))
O.save(sys.argv[1]);print(O.size)
