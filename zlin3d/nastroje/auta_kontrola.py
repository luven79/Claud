# vybraná auta na ortofotu; python3 autav2.py soubor.png x z půlšířka
import sys,json,math,os
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';x,z,w=map(float,sys.argv[2:5]);s=1000/w;im=Image.new('RGB',(2000,1100))
for a in range(int((x-w)//250),int((x+w)//250)+1):
    for b in range(int((z-w*.55)//250),int((z+w*.55)//250)+1):
        f=S+f'hi/{a}_{b}.jpg'
        if os.path.exists(f):im.paste(Image.open(f).convert('RGB').resize((int(250*s)+1,)*2),(int((a*250-x+w)*s),int((b*250-z+w*.55)*s)))
d=ImageDraw.Draw(im);J=json.load(open(S+'zlin_auta.json'));A=J['a'];P=['#c8ccd0','#ffffff','#000000','#8d939a','#ff2020','#3060ff','#e6e4dc','#5d6670']
for i in range(0,len(A),4):
    X,Y=(A[i]/10-x+w)*s,(A[i+1]/10-z+w*.55)*s
    if not(0<X<2000 and 0<Y<1100):continue
    t=math.radians(A[i+2]);c,q=math.cos(t),math.sin(t);p=[(X+(c*u*2.1-q*v*.85)*s,Y+(q*u*2.1+c*v*.85)*s) for u,v in((1,1),(1,-1),(-1,-1),(-1,1),(1,1))];d.line(p,fill='#ffff00',width=2);d.ellipse((X-4,Y-4,X+4,Y+4),fill=P[A[i+3]],outline='#0f0')
G=json.load(open(S+'auta_dbg.json'))
for g in G:
    X,Y=(g[0]-x+w)*s,(g[1]-z+w*.55)*s
    if 0<X<2000 and 0<Y<1100:d.text((X+8,Y-5),f'{g[2]}{g[3]} {int(g[4]*100)} {int(g[6]*100) if len(g)>6 else 0}',fill='#0ff')
im.save(S+sys.argv[1])
