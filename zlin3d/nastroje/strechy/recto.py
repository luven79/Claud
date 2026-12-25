"""recto.py x z uhel_rad šířka výška out: ortofoto otočené do os budovy (10 px/m), mřížka po 10 m; u doprava, v dolů"""
import sys,os,math,numpy as np
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/'
def orto(x0,z0,x1,z1):
    im=Image.new('RGB',(int((x1-x0)*8),int((z1-z0)*8)))
    for i in range(int(x0//250),int(x1//250)+1):
        for j in range(int(z0//250),int(z1//250)+1):
            f=S+f'hi/{i}_{j}.jpg'
            if os.path.exists(f):
                t=Image.open(f).convert('RGB');t=t.resize((2000,2000)) if t.size[0]!=2000 else t;im.paste(t,(int((i*250-x0)*8),int((j*250-z0)*8)))
    return im
def rec(cx,cz,a,w,h,k=10):
    r=math.hypot(w,h)/2+2;im=np.asarray(orto(cx-r,cz-r,cx+r,cz+r));U,V=np.meshgrid((np.arange(int(w*k))+.5)/k-w/2,(np.arange(int(h*k))+.5)/k-h/2)
    X=cx+U*math.cos(a)-V*math.sin(a);Z=cz+U*math.sin(a)+V*math.cos(a);return im[np.clip(((Z-cz+r)*8).astype(int),0,im.shape[0]-1),np.clip(((X-cx+r)*8).astype(int),0,im.shape[1]-1)]
if __name__=='__main__':
    x,z,a,w,h=map(float,sys.argv[1:6]);A=rec(x,z,a,w,h);im=Image.fromarray(A);d=ImageDraw.Draw(im)
    for u in range(-int(w/2)//10*10,int(w/2)+1,10):d.line([((u+w/2)*10,0),((u+w/2)*10,h*10)],fill='#f0f' if u%50 else '#f00');d.text(((u+w/2)*10+2,2),str(u),fill='#f00')
    for v in range(-int(h/2)//10*10,int(h/2)+1,10):d.line([(0,(v+h/2)*10),(w*10,(v+h/2)*10)],fill='#f0f' if v%50 else '#f00');d.text((2,(v+h/2)*10+2),str(v),fill='#f00')
    im.save(S+sys.argv[6]);print(im.size)
