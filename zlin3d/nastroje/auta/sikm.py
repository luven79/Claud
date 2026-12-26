import json,numpy as np,autg_f as g
from PIL import Image,ImageDraw
q=np.load('auts_sl67.npy');c=np.load('autch.npy');I=np.flatnonzero(q[:,3]>.15);I=I[np.lexsort((q[I,1],q[I,0]//60))];im=Image.new('RGB',(12*156,6*156))
for j,i in enumerate(I[:72]):
    x,z,a,sl,tw=q[i];t=g.vyr(x,z,8,154).point(lambda v:min(255,int((v/255)**.7*255)));d=ImageDraw.Draw(t);k=154/16;a=np.radians(a);u=np.array([np.cos(a),np.sin(a)]);n=np.array([-u[1],u[0]]);P=[(77+k*v[0],77+k*v[1]) for v in (u*2.15+n*.9,u*2.15-n*.9,-u*2.15-n*.9,-u*2.15+n*.9)];d.polygon(P,outline=(255,60,60));d.rectangle((0,0,153,10),fill=0);d.text((1,0),f'{i} {x:.0f},{z:.0f} {sl*100:.0f}% {tw*100:.0f}',fill=(255,255,0));im.paste(t,(j%12*156,j//12*156))
im.save('sikm.png');print(len(I),'terén pod',np.round(c[I,6],1).tolist())
