import json,os,random,numpy as np,sys
from PIL import Image,ImageDraw
exec(open('/tmp/claude-0/s/296628641854/scratchpad/stin.py').read().split("M=json.load")[0])
M={m[0]:m for m in json.load(open(S+'mrc.json'))};D=json.load(open(S+'barvd.json'));D=[d for d in D if d[8]>=.7];random.seed(int(sys.argv[1]));print(len(D));L=[[d[2],*d[6],f'{d[7]} {d[0]}',d[3],d[4],d[5]] for d in random.sample(D,min(80,len(D)))]
W=Image.new('RGB',(10*184,8*184))
for n,o in enumerate(L):
    x,z=o[5],o[6];im=Image.new('RGB',(180,180));a,b=int((x-12)//250),int((z-12)//250)
    for u in(0,1):
        for v in(0,1):
            t=tile(a+u,b+v)
            if t is not None:
                T=Image.fromarray(t).crop((int((x-12-(a+u)*250)*8),int((z-12-(b+v)*250)*8),int((x+12-(a+u)*250)*8),int((z+12-(b+v)*250)*8)));m=Image.new('L',(2000,2000),255).crop((int((x-12-(a+u)*250)*8),int((z-12-(b+v)*250)*8),int((x+12-(a+u)*250)*8),int((z+12-(b+v)*250)*8)));im.paste(T.resize((180,180)),(0,0),m.resize((180,180)))
    d=ImageDraw.Draw(im);p=M[o[0]][5];h=M[o[0]][4] or 5;d.polygon([((p[j]+.12*h-x+12)*7.5,(p[j+1]+.06*h-z+12)*7.5) for j in range(0,len(p),2)],outline=(255,255,0))
    d.rectangle((0,0,34,34),fill=tuple(o[1:4]));d.rectangle((36,0,60,34),fill=tuple(o[7]));d.text((64,2),str(o[0])+' '+o[4],fill=(255,255,0));W.paste(im,(n%10*184,n//10*184))
W.save(S+'z1.png')
