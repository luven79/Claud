"""List výřezů ortofota s osami cest modelu (chodník bíle, příjezd modře, ulice žlutě) a obrysy aut (červeně na chodníku). python3 chau.py out.jpg P sloupců "x z r …" """
import sys,json,math,numpy as np
from PIL import Image,ImageDraw
src=open('autg_f.py').read();exec(src[:src.index('def vyr')].replace("L=np.load('autsel.npy').astype(int);q=np.load('autch.npy')",""));exec(src[src.index('def vyr'):src.index('    return im')]+'    return im')
J=json.loads(json.loads(open('cst.txt').read()[5:]));A=np.load('autch.npy')
P,N=int(sys.argv[2]),int(sys.argv[3]);a=list(map(float,sys.argv[4].split()));n=len(a)//3;o=Image.new('RGB',((P+6)*N,(P+6)*((n+N-1)//N)))
PRN=json.load(open('pruh69.json'))
LL=[(p,np.array(p[4],float).reshape(-1,2)) for p in J]
for i in range(n):
    x,z,r=a[3*i:3*i+3];im=vyr(x,z,r,P);im=Image.eval(im,lambda v:min(255,int((v/255)**.75*255)));d=ImageDraw.Draw(im);k=P/2/r;g=lambda X,Z:((X-x+r)*k,(Z-z+r)*k)
    for p,l in LL:
        if l[:,0].max()<x-r or l[:,0].min()>x+r or l[:,1].max()<z-r or l[:,1].min()>z+r:continue
        c=[(255,255,255),(80,160,255),(255,230,0)][0 if p[1] in('foot','path','footway','steps','cycle') else 1 if p[1] in('service','track','lane') else 2]
        for s in(-1,1):
            q=[]
            for j in range(len(l)):
                t=l[min(j+1,len(l)-1)]-l[max(j-1,0)];h=math.hypot(*t) or 1;q.append(g(l[j][0]-t[1]/h*s*p[2]/2,l[j][1]+t[0]/h*s*p[2]/2))
            d.line(q,fill=c,width=2)
        m=[j for j in range(len(l)) if abs(l[j][0]-x)<r*.9 and abs(l[j][1]-z)<r*.9]
        if m:d.text(g(*l[m[len(m)//2]]),str(p[0]),fill=(0,255,0))
    for q in A[(abs(A[:,0]-x)<r)&(abs(A[:,1]-z)<r)]:
        t=math.radians(q[2]);b=[g(q[0]+math.cos(t)*u-math.sin(t)*v,q[1]+math.sin(t)*u+math.cos(t)*v) for u,v in((-2.1,-.9),(2.1,-.9),(2.1,.9),(-2.1,.9),(-2.1,-.9))];d.line(b,fill=(255,40,40) if q[4]>.3 else (255,140,220),width=2)
    for _,rr in PRN:
        q=[g(rr[j],rr[j+1]) for j in range(0,len(rr),2)]
        if any(0<=u<=P and 0<=v<=P for u,v in q):d.line(q+q[:1],fill=(0,255,120),width=2)
    d.text((4,4),f'{i} ({x:.0f},{z:.0f})',fill=(255,255,0));o.paste(im,((i%N)*(P+6),(i//N)*(P+6)))
o.save(sys.argv[1],quality=90)
