import re,json,pickle,numpy as np
from shapely.geometry import LineString,Point
s=open('/tmp/claude-0/s/296628641854/scratchpad/r55.html').read();i=s.index('JEZY=[');j=s.index(']]',i)
J=json.loads(re.sub(r'(?<![\d])\.(\d)',r'0.\1',s[i+5:j+2]));ZP=pickle.load(open('/tmp/claude-0/s/296628641854/scratchpad/reka84/zp.pkl','rb'));o=[]
for e in J:
    x0,z0,x1,z1,nx,nz=e;L=np.hypot(x1-x0,z1-z0);u=np.array([x1-x0,z1-z0])/L;m=np.array([(x0+x1)/2,(z0+z1)/2]);l=LineString([m-u*45,m+u*45]).intersection(ZP)
    g=[p for p in getattr(l,'geoms',[l]) if p.length>0];
    if not g or ZP.distance(Point(m))>6:print('mimo',e);o.append(e);continue
    p=min(g,key=lambda q:q.distance(Point(m)));c=list(p.coords);a,b=np.array(c[0]),np.array(c[-1])
    if (b-a)@u<0:a,b=b,a
    # hladina v modelu sahá k ose ~0,5 m od břehu; přesah 0,8 m do svahu
    a=a-u*.8;b=b+u*.8;print(np.round(m),'délka',round(L,1),'->',round(np.hypot(*(b-a)),1));o.append([round(float(v),1) for v in [*a,*b]]+[nx,nz])
json.dump(o,open('/tmp/claude-0/s/296628641854/scratchpad/reka84/jezy.json','w'),separators=(',',':'))
