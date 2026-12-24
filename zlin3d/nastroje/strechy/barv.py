exec(open('/tmp/claude-0/s/296628641854/scratchpad/stin.py').read().split("M=json.load")[0])
from shapely.geometry import Point
from shapely import contains_xy
M=json.load(open(S+'mrc.json'));P0=json.load(open('/home/user/Claud/zlin3d/zlin_doplnky.json'))['r'];cur={P0[k]:P0[k+1:k+4] for k in range(0,len(P0),4)}
def cen(m):
    p=m[5];return int(min(p[::2])//250),int(min(p[1::2])//250)
out=[]
for i,r,g,b,h,p in sorted(M,key=cen):
    r,g,b=cur.get(i,[r,g,b])
    if r+g+b<30:continue
    P=Polygon(np.array(p).reshape(-1,2))
    if not P.is_valid:P=P.buffer(0)
    Q=P.buffer(-1)
    if P.area<25 or Q.is_empty:continue
    x0,z0,x1,z1=Q.bounds;d=max(.25,(P.area/1200)**.5);X,Z=np.meshgrid(np.arange(x0,x1,d),np.arange(z0,z1,d));X=X.ravel();Z=Z.ravel();k=contains_xy(Q,X,Z)
    V=[c for c in(px(x+.12*(h or 5),z+.06*(h or 5)) for x,z in zip(X[k],Z[k])) if c is not None]
    if len(V)<25:continue
    V=np.array(V,float);L=V@[.3,.59,.11];s=(L>85)&(V[:,2]-V[:,0]<30);gr=(V[:,1]>V[:,0]+6)&(V[:,1]>V[:,2]+14)
    if gr.mean()<.5:s&=~gr
    if s.mean()<.35:continue
    W=V[s];c=np.median(W,0);w=np.abs(W-c).max(1);out.append([i,round(P.centroid.x),round(P.centroid.y),[r,g,b],c.astype(int).tolist(),round(float(s.mean()),2),round(float((w<30).mean()),2),round(P.area)])
json.dump(out,open(S+'barv.json','w'));print(len(out))
def ch(c):m=max(c);return((c[0]-c[1])/m,(c[1]-c[2])/m)
D=[]
for o in out:
    a,b=ch(o[3]),ch(o[4]);e=abs(a[0]-b[0])+abs(a[1]-b[1]);l=(sum(o[4])+1)/(sum(o[3])+1)
    if e>.16 or not .62<l<1.6:D.append([round(e,2),round(l,2)]+o)
D.sort(reverse=True);print(len(D));[print(x) for x in D[:12]];print([x for x in D if abs(x[3]-2125)<20 and abs(x[4]-1648)<20]);json.dump(D,open(S+'barvd.json','w'))
