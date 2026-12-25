"""Vzorek navržených dělení: ortofoto | laser | dnešní model | návrh"""
import sys,json,random,math,numpy as np
_a=sys.argv;sys.argv=['x','/dev/null.png']
src=open('/tmp/claude-0/s/296628641854/scratchpad/strob.py').read();exec(src[:src.index("ids=[int")]);import cleny as CL
sys.argv=_a
R={r[0]:r for r in json.load(open(S+'cleny.json'))};D_={q[0]:q for q in json.loads(json.loads(open(S+'dum55.txt').read()[5:]))}
if _a[2]=='n':
    random.seed(int(_a[3]));st=_a[4].split(',');c=[i for i,r in R.items() if r[1]==(_a[6] if len(_a)>6 else 'díly') and (st==['*'] or D_[i][2] in st) and r[2][8]>float(_a[5])];ids=random.sample(c,min(16,len(c)));print(len(c))
else:ids=[int(v) for v in _a[2:]]
PX=230;W=Image.new('RGB',(2*(4*PX+8),(len(ids)+1)//2*(PX+14)))
for n,i in enumerate(ids):
    st,a=M[i];x0,z0=a[:,0].min(),a[:,1].min();x1,z1=a[:,0].max()+1,a[:,1].max()+1;x=(x0+x1)/2;z=(z0+z1)/2;H=int(max(x1-x0,z1-z0)/2+5);X,Z=np.meshgrid(np.arange(int(x)-H,int(x)+H),np.arange(int(z)-H,int(z)+H))
    gm=float(np.median(CL.gr(a[:,0],a[:,1])));v=np.asarray(dsm(X+.5,Z+.5),float)-gm;m=np.full(X.shape,np.nan);m[a[:,1]-Z[0,0],a[:,0]-X[0,0]]=a[:,2]/10-gm
    r=R.get(i,[i,'-',None]);y=np.full(X.size,np.nan);e=r[2]
    if r[1]=='díly':
        G=[]
        for rg,h,K in e[11]:
            P=CL.Polygon(np.array(rg[0]).reshape(-1,2)/10,[np.array(q).reshape(-1,2)/10 for q in rg[1:]]).buffer(0);G.append((P,h/10,[[*[t/100 for t in q[:4]],q[4],q[5],q[6]/100,q[7]/1000] for q in K[1:]] if K else [],K[0] if K else 0,0))
        y=CL.vysky(G,X.ravel()+.5,Z.ravel()+.5)-gm
    elif r[1]=='posun':y=m.ravel()-e[2]
    y=y.reshape(X.shape);hm=max(6,np.nanpercentile(np.where(np.isnan(m),np.nan,v),98),np.nanpercentile(m,98))*1.05
    f=lambda q:Image.fromarray(np.where(np.isnan(q)[...,None],60,col(np.nan_to_num(q),hm)).astype('u1')).resize((PX,PX),0)
    ox=(n%2)*(4*PX+8);oy=n//2*(PX+14);dr=ImageDraw.Draw(W)
    for k,q in enumerate([crop(int(x),int(z),H,PX),f(v),f(m),f(y)]):W.paste(q,(ox+k*PX,oy+14))
    dr.text((ox+2,oy+1),f'{i} {st} {int(x)},{int(z)} {r[1]} {e[:10] if e else ""} max {hm:.0f}',fill=(255,255,255))
W.save(_a[1])
