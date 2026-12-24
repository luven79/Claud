import json,sys,numpy as np
from PIL import Image,ImageDraw
P='/tmp/claude-0/s/296628641854/scratchpad/'
N=json.load(open('/home/user/Claud/zlin3d/zlin_domy.json'))['n'];Z={r[0]:r for r in json.load(open(P+'foto/zarov.json'))}
def view(cx,cz,r,S=950):
    o=Image.new('RGB',(4*r,4*r));x0,z0=cx-r,cz-r
    for i in range(int((x0+3500)//1250),int((x0+2*r+3500)//1250)+1):
        for j in range(int((z0+6800)//1250),int((z0+2*r+6800)//1250)+1):
            try:t=Image.open(P+f'ort/{i}_{j}.jpg')
            except Exception:continue
            k=t.width/1250;o.paste(t.resize((2500,2500)) if t.width!=2500 else t,(int((i*1250-3500-x0+.75)*2),int((j*1250-6800-z0-.35)*2)))
    o=o.resize((S,S),3);d=ImageDraw.Draw(o);f=S/2/r;q=lambda x,z:((x-x0)*f,(z-z0)*f)
    for n,b in enumerate(N):
        a=np.array(b[0]).reshape(-1,2)/10
        if abs(a[0,0]-cx)>r+15 or abs(a[0,1]-cz)>r+15:continue
        L=[q(*p) for p in a];d.polygon(L,outline=(255,255,0));c=np.mean(L,0);d.text(c-[14,5],str(n+14730),fill=(255,60,60))
        for j,p in enumerate(L):e=L[(j+1)%len(L)];d.text(((p[0]+e[0])/2,(p[1]+e[1])/2),str(j),fill=(0,255,255))
    for k,z in Z.items():
        if abs(z[1]-cx)<r and abs(z[2]-cz)<r:
            u=q(z[1],z[2]);a=np.radians(z[4]);d.ellipse([u[0]-4,u[1]-4,u[0]+4,u[1]+4],fill=(255,0,255));d.line([u,(u[0]+22*np.sin(a),u[1]-22*np.cos(a))],fill=(255,0,255));d.text((u[0]+5,u[1]+4),str(k),fill=(255,200,255))
    return o
A=[tuple(map(float,t.split(':'))) for t in sys.argv[-1].split(',')]
o=Image.new('RGB',(1910,955*((len(A)+1)//2)))
for k,(n,r) in enumerate(A):z=Z[int(n)];o.paste(view(z[1],z[2],int(r)),(k%2*955,k//2*955))
o.save(P+'pudo.png')
