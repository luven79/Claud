# barvy střech odečtené ve stínu → znovu z osluněné části střechy na ortofotu
import json,os,sys,numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon
S='/tmp/claude-0/s/296628641854/scratchpad/'
C={}
def tile(a,b):
    if (a,b) not in C:
        if len(C)>40:C.clear()
        f=f'{S}hi/{a}_{b}.jpg';C[a,b]=np.array(Image.open(f).convert('RGB').resize((2000,2000))) if os.path.exists(f) else None
    return C[a,b]
def px(x,z):
    a,b=int(x//250),int(z//250);t=tile(a,b)
    if t is None:return None
    return t[min(1999,int((z-b*250)*8)),min(1999,int((x-a*250)*8))]
M=json.load(open(S+'mrc.json'));out=[];st={'slunce':0,'stin':0,'modra':0,'nic':0}
for i,r,g,b,h,p in M:
    if not(r+g+b>30 and b-r>12 and b>g+2 and .3*r+.59*g+.11*b<115):continue
    P=Polygon(np.array(p).reshape(-1,2))
    if not P.is_valid:P=P.buffer(0)
    Q=P.buffer(-.8)
    if Q.is_empty:Q=P.buffer(-.3)
    if Q.is_empty:st['nic']+=1;continue
    from shapely.prepared import prep
    from shapely.geometry import Point
    q=prep(Q);x0,z0,x1,z1=Q.bounds;d=max(.25,(P.area/1500)**.5);V=[]
    for x in np.arange(x0,x1,d):
        for z in np.arange(z0,z1,d):
            if q.contains(Point(x,z)):
                c=px(x+.12*(h or 5),z+.06*(h or 5))
                if c is not None:V.append(c)
    if len(V)<12:st['nic']+=1;continue
    V=np.array(V,float);L=V@[.3,.59,.11]
    # slunce = světlé body, které nejsou namodralé; modrá zůstane jen když je modrý i světlý povrch
    s=(L>88)&(V[:,2]-V[:,0]<14)
    if s.sum()>=max(10,.12*len(V)):
        W=V[s];l=L[s];W=W[l>=np.percentile(l,25)];c=np.median(W,0);k='slunce'
    elif np.median(L)<88 and ((L>88).mean()<.12):
        m=np.median(V,0);k='stin'
        if P.area>60:t=max(56,min(80,(m@[.3,.59,.11])*1.25));c=np.array([t*.98,t,t*1.05])
        else:c=m*[2.35,1.95,1.6];c[2]=min(c[2],c[0]+8);c[1]=min(c[1],max(c[0],c[2])+2)
    else:c=np.array([r,g,b],float);k='modra';c[2]=min(c[2],c[0]+22)
    c=np.clip(c,0,235).round().astype(int);st[k]+=1;out.append([i,*map(int,c),k,round(P.centroid.x),round(P.centroid.y),[r,g,b]])
print(st,len(out));json.dump(out,open(S+'stin.json','w'))
for k in('slunce','stin','modra'):print(k,[o for o in out if o[4]==k][:6])
