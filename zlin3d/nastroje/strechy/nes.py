import json,subprocess,sys
from PIL import Image,ImageDraw
D={q[0]:q for q in json.loads(json.loads(open('dum59.txt').read()[5:]))};L=json.load(open('nestoji.json'))
vid={14743,14780,14741,14768,12599,7675,6285,14429,14680,6496,9635,13785};L=[t for t in L if t[0] not in vid][:48]
W=Image.new('RGB',(8*230,6*245));d2=ImageDraw.Draw(W)
for k,t in enumerate(L):
    x,z=t[5],t[6];s=11 if t[2]<60 else 16;p=220/(2*s);subprocess.run(['python3','orez.py',str(x-s),str(z-s),str(x+s),str(z+s),str(p),'5000'],capture_output=True);im=Image.open('orez.png');d=ImageDraw.Draw(im);r=D[t[0]][1][0];d.line([((r[j%len(r)]-x+s)*p,(r[(j+1)%len(r)]-z+s)*p) for j in range(0,len(r)+2,2)],fill=(255,0,0),width=2);W.paste(im,(k%8*230,k//8*245+14));d2.text((k%8*230,k//8*245),f'{t[0]} {t[2]}m2 h{t[3]}',fill=(255,255,0))
W.save('xx.png')
