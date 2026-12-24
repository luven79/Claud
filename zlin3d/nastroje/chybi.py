# stavby, které vidí laser a nejsou zelené, ale v modelu chybí
import sys
S='/tmp/claude-0/s/296628641854/scratchpad/';h=open(S+'zahrady.py').read();h=h[:h.index("PA=[]")]+"PA=[]\n"+h[h.index("W=json.load"):h.index("# hrany pozemků")]+h[h.index("_c={}"):h.index("OF=np.arange")]+"\ngreen=lambda v:(2*v[...,1]-v[...,0]-v[...,2]>9)\n";exec(h)
from PIL import ImageDraw
MO=json.load(open(Z+'zlin_mosty.json'))
x0,z0,x1,z1=[int(v) for v in BX.bounds];wi,he=x1-x0,z1-z0
def rast(P):
    im=Image.new('L',(wi,he));d=ImageDraw.Draw(im)
    for q in P:
        for g in getattr(q,'geoms',[q]):
            if g.geom_type=='Polygon':d.polygon([(x-x0,y-z0) for x,y in g.exterior.coords],fill=1)
    return np.asarray(im)>0
xx,yy=np.meshgrid(np.arange(wi)+x0+.5,np.arange(he)+z0+.5);hh=H(xx,yy)-GR(xx,yy);gm=np.ones((he,wi),'f4')
for a in range(x0//250,(x1-1)//250+1):
    for b in range(z0//250,(z1-1)//250+1):
        v=tile(a,b)
        if v is None:continue
        X,Y=max(x0,a*250),max(z0,b*250);X2,Y2=min(x1,a*250+250),min(z1,b*250+250);q=v[(Y-b*250)*8:(Y2-b*250)*8,(X-a*250)*8:(X2-a*250)*8]
        dark=q.sum(-1)<150;gm[Y-z0:Y2-z0,X-x0:X2-x0]=(green(q)|dark).reshape(Y2-Y,8,X2-X,8).mean((1,3))
G=np.hypot(*np.gradient(nd.median_filter(hh,3)))
ok=(hh>2.6)&(nd.uniform_filter(gm,3)<.38)&(G<1.3)&~rast([b.buffer(1.6) for b in BU])&~rast([r.buffer(3) for r in RD]);ok=nd.binary_opening(ok,iterations=1);lb,n=nd.label(ok);R=[]
for k,sl in enumerate(nd.find_objects(lb)):
    m=lb[sl]==k+1;A=int(m.sum())
    if A<30:continue
    fi=A/((sl[0].stop-sl[0].start)*(sl[1].stop-sl[1].start));R.append((A,sl[1].start+x0+(sl[1].stop-sl[1].start)//2,sl[0].start+z0+(sl[0].stop-sl[0].start)//2,round(float(np.median(hh[sl][m])),1),round(fi,2)))
R.sort(reverse=True);print(len(R));print(R[:70])
