import numpy as np,sys
from PIL import Image,ImageDraw
from functools import lru_cache
@lru_cache(6)
def T(i,j):
    return Image.open((f'mal/ort/{i}_{j}.jpg' if i<0 else f'ort/{i}_{j}.jpg')).convert('RGB').resize((5000,5000)) if i<0 else Image.open(f'ort/{i}_{j}.jpg').convert('RGB').resize((5000,5000))
a=np.load('autch.npy');s=a[a[:,4]<0];s=s[np.lexsort((s[:,0]//12500,s[:,1]//12500))];n0,n1=int(sys.argv[1]),int(sys.argv[2]);s=s[n0:n1]
C=18;w=104;o=Image.new('RGB',(C*w,((len(s)+C-1)//C)*w))
for n,(x,z,t,b,_) in enumerate(s):
    x/=10;z/=10;x-=.0;i,j=int((x+3500)//1250),int((z+6800)//1250);t4=T(i,j);u,v=(x+3500-i*1250)*4,(z+6800-j*1250)*4
    c=t4.crop((int(u)-26,int(v)-26,int(u)+26,int(v)+26)).resize((w-2,w-2));d=ImageDraw.Draw(c);r=np.radians(t);q=[(x1*np.cos(r)-y1*np.sin(r),x1*np.sin(r)+y1*np.cos(r)) for x1,y1 in((2.2,.9),(2.2,-.9),(-2.2,-.9),(-2.2,.9),(2.2,.9))]
    d.line([(51+k*7.85,51+l*7.85) for k,l in q],fill='red');d.text((2,2),str(n0+n),fill='yellow');o.paste(c,((n%C)*w,(n//C)*w))
o.save('s1.png');print(len(s))
