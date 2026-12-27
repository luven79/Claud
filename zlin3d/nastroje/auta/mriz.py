# výřezy ortofota se sítí po 1 m (popis po 2 m): python3 mriz.py out.jpg "x z r …"
import sys;src=open('autg_f.py').read();exec(src[:src.index('def vyr')].replace("L=np.load('autsel.npy').astype(int);q=np.load('autch.npy')",""));exec(src[src.index('def vyr'):src.index('    return im')+13])
a=list(map(float,sys.argv[2].split()));n=len(a)//3;P=800;o=Image.new('RGB',(P*2+8,(P+8)*((n+1)//2)))
for i in range(n):
    x,z,r=a[3*i:3*i+3];im=vyr(x,z,r,P);im=Image.eval(im,lambda v:min(255,int((v/255)**.75*255)));d=ImageDraw.Draw(im);k=P/2/r
    for v in range(math.ceil(x-r),int(x+r)+1):
        if v%2==0:d.line([((v-x+r)*k,0),((v-x+r)*k,P)],fill=(255,255,0) if v%10==0 else (150,150,60));d.text(((v-x+r)*k+1,0),str(v),fill=(255,255,0))
    for v in range(math.ceil(z-r),int(z+r)+1):
        if v%2==0:d.line([(0,(v-z+r)*k),(P,(v-z+r)*k)],fill=(255,255,0) if v%10==0 else (150,150,60));d.text((0,(v-z+r)*k),str(v),fill=(255,255,0))
    o.paste(im,((i%2)*(P+8),(i//2)*(P+8)))
o.save(sys.argv[1],quality=90)
