"""Kontrola nových os: pásy podél nové osy (celá délka po 100 m), žlutě nové okraje"""
import json,sys,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw
import sirs as s, sirt, osy68 as o68
N={int(k):v for k,v in json.load(open('osy68.json')).items()};L=[]
for k,(l,w) in N.items():
    p=list(s.C[k]);p[4]=l;p[2]=w;s.C[k]=p;q=np.array(l).reshape(-1,2);D=np.hypot(*np.diff(q,axis=0).T).sum();L+=[(k,a,D) for a in np.arange(0,max(D-15,1),110)]
def pas(k,a):
    kr=.5;X,u,t,_=s.osa(s.C[k],kr);i=int(a/kr);X=X[i:i+220];u=u[i:i+220];n=np.c_[-u[:,1],u[:,0]];O=np.arange(-9,9.01,.2);R=np.zeros((len(O),len(X),3),'f4')
    for b in range(0,len(X),40):
        x=X[b:b+40];c=(x.min(0)+x.max(0))/2;r=max(x.max(0)-x.min(0))/2+11;px=int(r*16);im=np.asarray(sirt.g.vyr(c[0],c[1],r,px),'f4');P=x[None]+n[None,b:b+40]*O[:,None,None];i=np.clip(((P-(c-r))*8).astype(int),0,px-1);R[:,b:b+40]=im[i[...,1],i[...,0]]
    return R
def li(i):
    o=Image.new('RGB',(1560,16*114));d=ImageDraw.Draw(o)
    for j,(k,a,D) in enumerate(L[i*16:i*16+16]):
        R=pas(k,a);W=int(R.shape[1]*7);im=Image.fromarray((255*np.clip(((R/255)**.6-.18)/.75,0,1)).astype('u1')).resize((W,110));o.paste(im,(0,j*114));w=s.C[k][2]/2
        for v in(-w,w):
            y=j*114+(v+9)*6.1
            for x in range(0,W,36):d.line((x,y,x+7,y),fill=(255,230,0))
        d.text((3,j*114+1),f'{k} {s.C[k][3] or ""} w{s.C[k][2]} {a:.0f}/{D:.0f}'.encode('ascii','ignore').decode(),fill=(0,255,0))
    o.save(f'osyp_{i}.jpg',quality=84)
if __name__=='__main__':
    n=(len(L)+15)//16;print(len(L),n)
    with Pool(4) as P:P.map(li,range(n))
