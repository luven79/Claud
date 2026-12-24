import json,sys,os,math
from PIL import Image,ImageDraw,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
S='/tmp/claude-0/s/296628641854/scratchpad/';a0,a1=map(int,sys.argv[1:3]);L=json.load(open(S+(sys.argv[3] if len(sys.argv)>3 else 'chybi.json')))[a0:a1]
C=190;N=10;o=Image.new('RGB',(C*N,(C+0)*math.ceil(len(L)/N)));d=ImageDraw.Draw(o)
for k,(a,x,z,h,*_) in enumerate(L):
    w=max(30,min(90,math.sqrt(a)*2.2));f=Image.new('RGB',(400,400));s=400/w
    for i in range(math.floor((x-w/2)/250),math.floor((x+w/2)/250)+1):
        for j in range(math.floor((z-w/2)/250),math.floor((z+w/2)/250)+1):
            p=S+f'hi/{i}_{j}.jpg'
            if os.path.exists(p):
                im=Image.open(p).convert('RGB');q=im.size[0]/250;bx=[max(0,(x-w/2-i*250)*q),max(0,(z-w/2-j*250)*q),min(250*q,(x+w/2-i*250)*q),min(250*q,(z+w/2-j*250)*q)]
                t=im.crop([int(v) for v in bx]);t=t.resize((max(1,int(t.size[0]/q*s)),max(1,int(t.size[1]/q*s))));f.paste(t,(int((max(x-w/2,i*250)-(x-w/2))*s),int((max(z-w/2,j*250)-(z-w/2))*s)))
            else:
                p=S+f'ort/{int((x+3500)//1250)}_{int((z+6800)//1250)}.jpg';im=Image.open(p).convert('RGB');ax=(x+3500)%1250*2;az=(z+6800)%1250*2;f=im.crop([int(ax-w),int(az-w),int(ax+w),int(az+w)]).resize((400,400))
    if _ and k is not None:
        g=ImageDraw.Draw(f);r=_[0][0];g.polygon([((r[q]/10-x+w/2)*400/w,(r[q+1]/10-z+w/2)*400/w) for q in range(0,len(r),2)],outline=(255,60,255),width=4)
    f=f.resize((C-3,C-3));px,py=k%N*C,k//N*C;o.paste(f,(px,py));m=C//2;d.line((px+m-5,py+m,px+m+5,py+m),fill=(255,255,0));d.line((px+m,py+m-5,px+m,py+m+5),fill=(255,255,0));d.text((px+3,py+2),f'{a0+k} {x:.0f},{z:.0f} h{h}',fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
o.save(S+'m1.png')
