import json,subprocess,sys
from PIL import Image,ImageDraw
P=json.loads(json.loads(open('cst.txt').read()[5:]));O=json.load(open('skok.json'));cl=sys.argv[1].split(',');a,b=int(sys.argv[2]),int(sys.argv[3])
L=[o for o in O if o[1] in cl and o[3]>-7240][a:b];print(len([o for o in O if o[1] in cl and o[3]>-7240]))
S=300;W=Image.new('RGB',(6*(S+6),5*(S+20)));d2=ImageDraw.Draw(W)
for k,o in enumerate(L):
    x,z=o[3],o[4];s=15;p=S/(2*s);subprocess.run(['python3','orez.py',str(x-s),str(z-s),str(x+s),str(z+s),str(p),'5000'],capture_output=True,env={'G':'.65','PATH':'/usr/bin:/usr/local/bin'});im=Image.open('orez.png');d=ImageDraw.Draw(im)
    for r in P:
        l=r[4]
        if not any(abs(l[j]-x)<60 and abs(l[j+1]-z)<60 for j in range(0,len(l),2)):continue
        d.line([((l[j]-x+s)*p,(l[j+1]-z+s)*p) for j in range(0,len(l),2)],fill=(255,0,255) if r[1]=='steps' else (255,255,0) if r[5+0]==o[5] and 0 else (0,255,255),width=1)
    l=P[o[5]][4];d.line([((l[j]-x+s)*p,(l[j+1]-z+s)*p) for j in range(0,len(l),2)],fill=(255,0,0),width=2);d.ellipse([S/2-8,S/2-8,S/2+8,S/2+8],outline=(255,255,0))
    W.paste(im,(k%6*(S+6),k//6*(S+20)+14));d2.text((k%6*(S+6),k//6*(S+20)),f'{k+a}: {o[1]} skok {o[0]} ({x},{z}) #{o[5]}',fill=(255,255,0))
W.save('xx.png')
