import numpy as np,autg_f as g,zpas
from PIL import Image,ImageDraw
W=[(3360,53,90,1.2,8.2),(3930,38,86,-3.2,6),(3370,2,30,-1,3),(3490,24,68,-5,3),(4985,17,42,-7,1.5),(4985,48,75,-4,8),(1270,24,60,-4,4),(1270,66,80,-5,2),(1270,130,176,-4,4),(3621,2,34,-7,1),(333,9,40,-7,3)]
K=26;im=Image.new('RGB',(1300,sum(int((w[4]-w[3])*K)+8 for w in W)));d=ImageDraw.Draw(im);y0=0
for k,a,b,c,e in W:
    t=np.arange(a,b,1/K);o=np.arange(c,e,1/K);P,u=zpas.bod(k,t,0);N=np.c_[-u[:,1],u[:,0]];R=np.zeros((len(o),len(t),3),'f4')
    for q in range(0,len(t),200):
        x=P[q:q+200];m=(x.min(0)+x.max(0))/2;r=max(x.max(0)-x.min(0))/2+10;px=int(r*2*K);I=np.asarray(g.vyr(m[0],m[1],r,px),'f4');X=x[None]+N[None,q:q+200]*o[:,None,None];i=np.clip(((X-(m-r))*K).astype(int),0,px-1);R[:,q:q+200]=I[i[...,1],i[...,0]]
    l=R.mean(2,keepdims=True);lo,hi=np.percentile(l,[3,99.7]);im.paste(Image.fromarray((255*np.clip((R-lo)/(hi-lo),0,1)**.8).astype('u1')),(0,y0))
    for m in range(int(a),int(b)):d.line((int((m-a)*K),y0,int((m-a)*K),y0+(10 if m%5==0 else 4)),fill=(255,0,255));
    for m in range(int(a)//5*5+5,int(b),5):d.text(((m-a)*K+2,y0),str(m),fill=(255,255,0))
    for m in range(int(np.ceil(c)),int(e)+1):d.line((0,y0+(m-c)*K,6,y0+(m-c)*K),fill=(255,0,255));d.text((8,y0+(m-c)*K-5),str(m),fill=(0,255,0))
    d.text((60,y0+12),str(k),fill=(0,255,0));y0+=int((e-c)*K)+8
im.save('zlup.jpg',quality=90);print(im.size)
