"""narovnaný pruh T. Bati po ose modelu; s = metry od (-303.6,213.8), o = kolmo (+ jih)"""
import json,sys,numpy as np,osy73m as M
from PIL import Image,ImageDraw
P={p[0]:p for p in json.loads(json.loads(open('cst.txt').read()[5:]))}
def osa():
    G=[np.array(P[3647][4]).reshape(-1,2)[::-1]]+[np.array(P[i][4]).reshape(-1,2) for i in(3910,4016,4093,4262,4323,4579,4938)]
    g=[G[0][0]]
    for a in G:g+=list(a[1:])
    g=np.array(g);t=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))]
    # hladká osa
    q=np.arange(0,t[-1],1.);x=np.interp(q,t,g[:,0]);z=np.interp(q,t,g[:,1]);k=np.ones(15)/15
    pad=lambda v:np.r_[2*v[0]-v[7:0:-1],v,2*v[-1]-v[-2:-9:-1]]
    return q,np.convolve(pad(x),k,'valid'),np.convolve(pad(z),k,'valid')
Q,OX,OZ=osa()
def bod(s,o):
    s=np.asarray(s,float);x=np.interp(s,Q,OX);z=np.interp(s,Q,OZ);a=np.interp(s+1,Q,OX)-np.interp(s-1,Q,OX);b=np.interp(s+1,Q,OZ)-np.interp(s-1,Q,OZ);l=np.hypot(a,b);return x-b/l*o,z+a/l*o
def pruh(s0,L=100,k=18,h=13):
    s=s0+np.arange(0,L,1/k);o=np.arange(-h,h,1/k);S,O=np.meshgrid(s,o);x,z=bod(S,O);im=np.nan_to_num(M.smp(x,z)).astype('f4');return im
def zes(im):
    import cv2
    v=im.mean(2);b=cv2.GaussianBlur(v,(0,0),14);g=np.clip(105/np.maximum(b,18),.8,3.2)[...,None];return np.clip(im*g,0,255).astype('u1')
if __name__=='__main__':
    M.init();k=18;h=13;S=list(range(0,int(Q[-1])-20,100));n=4;print(Q[-1])
    for a in range(0,len(S),n):
        o=Image.new('RGB',(1800,n*(2*h*k+4)));d=ImageDraw.Draw(o)
        for j,s0 in enumerate(S[a:a+n]):
            y=j*(2*h*k+4);o.paste(Image.fromarray(zes(pruh(s0))),(0,y))
            for t in range(0,100,10):d.line((t*k,y,t*k,y+9),fill=(255,255,0),width=2);d.text((t*k+3,y),str(s0+t),fill=(255,255,0),stroke_width=1,stroke_fill=0)
            for q in range(-12,13,2):Y=y+(q+h)*k;d.line((0,Y,12,Y),fill=(0,255,255));d.text((14,Y-5),str(q),fill=(0,255,255),stroke_width=1,stroke_fill=0);d.line((1790,Y,1800,Y),fill=(0,255,255))
        o.save(f'tb1_{a//n}.jpg',quality=90)
