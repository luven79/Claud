"""narovnaný pruh západní části T. Bati; s = metry od (-303.6,213.8) na západ, o = kolmo (+ sever); ST = Štefánikova od (-530,368) na východ (+ jih)"""
import json,sys,numpy as np,osy73m as M
from PIL import Image,ImageDraw
P={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))}
class Osa:
    def __init__(self,ids,n=25):
        g=[]
        for i,r in ids:
            a=np.array(P[i][4],float).reshape(-1,2);a=a[::-1] if r else a
            if g and np.hypot(*(a[0]-g[-1]))>1.5:print('mezera',i,a[0],g[-1])
            g+=list(a if not g else a[1:])
        g=np.array(g);t=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))];q=np.arange(0,t[-1],1.);x=np.interp(q,t,g[:,0]);z=np.interp(q,t,g[:,1]);k=np.ones(n)/n;h=n//2
        f=lambda v:np.convolve(np.r_[2*v[0]-v[h:0:-1],v,2*v[-1]-v[-2:-h-2:-1]],k,'valid')
        self.Q,self.X,self.Z=q,f(x),f(z)
    def bod(self,s,o):
        s=np.asarray(s,float);x=np.interp(s,self.Q,self.X);z=np.interp(s,self.Q,self.Z);a=np.interp(s+1,self.Q,self.X)-np.interp(s-1,self.Q,self.X);b=np.interp(s+1,self.Q,self.Z)-np.interp(s-1,self.Q,self.Z);l=np.hypot(a,b);return x-b/l*o,z+a/l*o
W=Osa([(2394,0),(2538,1),(2863,0),(2838,0),(2792,1),(3255,1),(3241,0),(3186,0)]);ST=Osa([(2421,0)])
def zes(im):
    import cv2
    v=im.mean(2);b=cv2.GaussianBlur(v,(0,0),14);g=np.clip(105/np.maximum(b,18),.8,3.2)[...,None];return np.clip(im*g,0,255).astype('u1')
def list_(A,s0s,h0,h1,k,L,f):
    H=int((h1-h0)*k)+4;o=Image.new('RGB',(int(L*k),len(s0s)*H));d=ImageDraw.Draw(o)
    for j,s0 in enumerate(s0s):
        S,O=np.meshgrid(s0+np.arange(0,L,1/k),np.arange(h1,h0,-1/k));x,z=A.bod(S,O);y=j*H;o.paste(Image.fromarray(zes(np.nan_to_num(M.smp(x,z)).astype('f4'))),(0,y))
        for t in range(0,int(L),10):d.line((t*k,y,t*k,y+9),fill=(255,255,0),width=2);d.text((t*k+3,y),str(s0+t),fill=(255,255,0),stroke_width=1,stroke_fill=0)
        for q in range(int(h0)//2*2+2,int(h1),2):Y=y+(h1-q)*k;d.line((0,Y,10,Y),fill=(0,255,255));d.text((12,Y-5),str(q),fill=(0,255,255),stroke_width=1,stroke_fill=0);d.line((L*k-10,Y,L*k,Y),fill=(0,255,255))
    o.save(f,quality=90)
if __name__=='__main__':
    M.init();print(W.Q[-1],ST.Q[-1])
    list_(W,[0,90,180],-22,18,16,100,'tw_0.jpg');list_(W,[250,330,410],-24,18,16,100,'tw_1.jpg');list_(W,[500,590,680,770],-14,14,16,100,'tw_2.jpg');list_(W,[860,950,1040,1130],-14,14,16,100,'tw_3.jpg');list_(W,[1220,1310,1400,1490,1580],-14,14,16,100,'tw_4.jpg')
    list_(ST,[0,90,180],-22,14,16,100,'tw_5.jpg')
