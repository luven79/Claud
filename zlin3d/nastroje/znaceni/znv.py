"""znv.py out.jpg x0,z0,w,h[,K] … – ortofoto zblízka a přes něj značení z zlin_znaceni.json (azurové obrysy)"""
import sys,json,numpy as np,osy73m as M
from PIL import Image,ImageDraw
def main(out,R):
    M.init();N=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));L=[]
    for l in N['l']:
        x,z=l[1]/20,l[2]/20;P=[(x,z)]
        for k in range(3,len(l),2):x+=l[k]/20;z+=l[k+1]/20;P.append((x,z))
        L.append(P)
    r=np.array(N['r'],float).reshape(-1,5);ims=[]
    for q in R:
        x0,z0,w,h=q[:4];K=int(q[4]) if len(q)>4 else 16;X,Z=np.meshgrid(x0+np.arange(0,w,1/K),z0+np.arange(0,h,1/K));im=np.nan_to_num(M.smp(X,Z));im=(np.clip((im/255)**.7,0,1)*255).astype('u1');I=Image.fromarray(im);J=I.copy();d=ImageDraw.Draw(J);f=lambda p:((p[0]-x0)*K,(p[1]-z0)*K)
        for P in L:
            if any(x0<=a<=x0+w and z0<=b<=z0+h for a,b in P):d.line([f(p) for p in P],fill=(0,255,255),width=2)
        for a in r[(abs(r[:,0]/20-x0-w/2)<w/2+5)&(abs(r[:,1]/20-z0-h/2)<h/2+5)]:
            X_,Z_,l,wd=a[0]/20,a[1]/20,a[2]/40,a[3]/200;c,s=np.cos(a[4]/1000),np.sin(a[4]/1000);d.polygon([f((X_+c*u*l-s*v*wd,Z_+s*u*l+c*v*wd)) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],outline=(255,60,255))
        for p in N['p']:
            x=z=0;P=[]
            for k in range(0,len(p),2):x+=p[k]/20;z+=p[k+1]/20;P.append((x,z))
            if x0<=x<=x0+w and z0<=z<=z0+h:d.polygon([f(q) for q in P],outline=(255,255,0))
        for D in(I,J):
            e=ImageDraw.Draw(D)
            for a in range(int(np.ceil(x0/10)*10),int(x0+w),10):e.line(((a-x0)*K,0,(a-x0)*K,12),fill=(0,255,0));e.text(((a-x0)*K+2,2),str(a),fill=(0,255,0))
            for a in range(int(np.ceil(z0/5)*5),int(z0+h),5):e.line((0,(a-z0)*K,14,(a-z0)*K),fill=(255,255,0));e.text((2,(a-z0)*K+1),str(a),fill=(255,255,0))
        ims+=[I,J] if len(q)<6 else [J]
    W=max(i.width for i in ims);o=Image.new('RGB',(W,sum(i.height+4 for i in ims)));y=0
    for i in ims:o.paste(i,(0,y));y+=i.height+4
    o.save(out,quality=88)
if __name__=='__main__':main(sys.argv[1],[[float(v) if i<4 else int(v) for i,v in enumerate(a.split(','))] for a in sys.argv[2:]])
