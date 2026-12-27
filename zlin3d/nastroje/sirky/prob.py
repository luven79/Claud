# prob.py sv/X typ [od] : dvojice ortofoto | povrchy modelu pro nálezy z rez_S.npy
import sys,numpy as np,json,math
import autg_f as g
_a=sys.argv[:];sys.argv=[_a[0],_a[1],'cst.txt'];exec(open('rez.py').read().split("print('chodník'")[0])
sys.argv=_a;from PIL import Image,ImageDraw
S=np.load('rez_S.npy');y=int(sys.argv[2]);od=int(sys.argv[3]) if len(sys.argv)>3 else 0;S=S[S[:,2]==y];c=[]
for r in S:
    for v in c:
        if math.hypot(v[0][0]-r[0],v[0][1]-r[1])<18:v.append(r);break
    else:c.append([r])
c.sort(key=lambda v:-len(v));print(len(c),'míst');C=[(np.mean([r[0]+r[5]*3 for r in v]),np.mean([r[1]+r[6]*3 for r in v]),len(v)*2,int(v[0][4])) for v in c]
json.dump(C,open(f'prob{y}.json','w'));C=C[od:od+42];s=150;R=11;im=Image.new('RGB',(14*s-0,6*s));COL=np.array([[0,0,0],[110,110,115],[240,205,120],[255,255,255],[60,140,50],[150,70,60]],'u1')
t=(np.arange(s)+.5)/s*2*R-R
for j,(x,z,n,i) in enumerate(C):
    a=g.vyr(x,z,R,s).point(lambda v:min(255,int((v/255)**.7*255)));X,Z=np.meshgrid(x+t,z+t);b=Image.fromarray(COL[cls[M.body(X.ravel(),Z.ravel())]].reshape(s,s,3));d=ImageDraw.Draw(a);d.rectangle((0,0,112,10),fill=0);d.text((1,0),f'{j+od} {x:.0f},{z:.0f} #{i}',fill=(255,255,0));q=j//7;p=j%7
    im.paste(a,(p*2*s,q*s));im.paste(b,(p*2*s+s-2,q*s))
im.save(f'pb{y}.png')
