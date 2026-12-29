"""znk.py out pul x,z … – ortofoto a přes něj vše, co je v zlin_znaceni.json (r červeně, l žlutě, p modře)"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
q=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));o,h=sys.argv[1],float(sys.argv[2]);S=int(sys.argv[3]);W=int(sys.argv[4]);P=[tuple(map(float,a.split(','))) for a in sys.argv[5:]];k=S/2/h;Rr=np.array(q['r']).reshape(-1,5);R=[]
def vyr(x,z,n,kresli=True):
    g=(np.arange(S)+.5)/k-h;X,Z=np.meshgrid(x+g,z+g);c=np.nan_to_num(M.smp(X,Z));I=Image.fromarray(np.clip(255*(c/255)**.52,0,255).astype('u1'));d=ImageDraw.Draw(I);T=lambda a,b:((a-x+h)*k,(b-z+h)*k)
    if kresli:
        for t in Rr[(abs(Rr[:,0]/20-x)<h+4)&(abs(Rr[:,1]/20-z)<h+4)]:
            u,v=np.cos(t[4]/1000)*t[2]/40,np.sin(t[4]/1000)*t[2]/40;d.line([T(t[0]/20-u,t[1]/20-v),T(t[0]/20+u,t[1]/20+v)],fill=(255,0,0))
        for l in q['l']:
            if abs(l[1]/20-x)>h+60 or abs(l[2]/20-z)>h+60:continue
            a,b=l[1]/20,l[2]/20;V=[T(a,b)]
            for j in range(3,len(l),2):a+=l[j]/20;b+=l[j+1]/20;V.append(T(a,b))
            d.line(V,fill=(255,255,0))
        for p in q['p']:
            if abs(p[0]/20-x)>h+9 or abs(p[1]/20-z)>h+9:continue
            a=b=0;V=[]
            for j in range(0,len(p),2):a+=p[j]/20;b+=p[j+1]/20;V.append(T(a,b))
            d.polygon(V,outline=(0,120,255))
    d.text((2,2),f'{n} {x:.0f},{z:.0f}',fill=(0,255,255));return np.pad(np.array(I),((0,2),(0,2),(0,0)))
if __name__=='__main__':
    for n,(x,z) in enumerate(P):R.append(vyr(x,z,n))
    while len(R)%W:R.append(np.zeros_like(R[0]))
    Image.fromarray(np.vstack([np.hstack(R[a:a+W]) for a in range(0,len(R),W)])).save(o,quality=88)
