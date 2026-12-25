import json,math,sys
from PIL import Image,ImageDraw
from recto import orto,S
R=[r for r in json.loads(json.loads(open(S+'rc.txt').read()[5:])) if r[0]<35100];R.sort(key=lambda r:-r[2]);a,b=int(sys.argv[1]),int(sys.argv[2])
D={q[0]:q for q in json.loads(json.loads(open(S+'dum55.txt').read()[5:]))}
N=6;C=310;L=R[a:b];W=Image.new('RGB',(N*C,((len(L)+N-1)//N)*C));d=ImageDraw.Draw(W)
P=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))['p']
for k,r in enumerate(L):
    p=D[r[0]][1][0] if r[0] in D else [r[4],r[5]]*4;xs,zs=p[::2],p[1::2];m=max(max(xs)-min(xs),max(zs)-min(zs))/2+4;cx,cz=(max(xs)+min(xs))/2,(max(zs)+min(zs))/2
    im=orto(cx-m,cz-m,cx+m,cz+m).resize((C-4,C-4));X,Y=(k%N)*C,(k//N)*C;W.paste(im,(X,Y));s=(C-4)/(2*m);d.polygon([(X+(x-cx+m)*s,Y+(z-cz+m)*s) for x,z in zip(xs,zs)],outline='#0f0')
    for q in P:
        x,z=q[0]/10,q[1]/10
        if abs(x-cx)<m and abs(z-cz)<m:
            A=math.radians(q[4]/10);c,t=math.cos(A),math.sin(A);w,h=q[2]/20,q[3]/20;d.polygon([(X+(x+u*c-v*t-cx+m)*s,Y+(z+u*t+v*c-cz+m)*s) for u,v in((-w,-h),(w,-h),(w,h),(-w,h))],outline='#f0f')
    d.text((X+3,Y+3),f'{r[0]} {r[1]}',fill='#ff0',stroke_width=2,stroke_fill='#000')
W.save(S+'s4.png');print(W.size)
