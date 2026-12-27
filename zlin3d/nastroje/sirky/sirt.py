"""List ulic narovnaných podél osy (ortofoto, x = podél, y = napříč, 8 px/m) s navrženými okraji: python3 sirt.py id id …"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
import sirs as s, autg_f as g
def pas(k,kr=.5,mx=90):
    X,u,t,L=s.osa(s.C[k],kr);a=max(0,(len(X)-int(mx/kr))//2);X=X[a:a+int(mx/kr)];u=u[a:a+int(mx/kr)];n=np.c_[-u[:,1],u[:,0]];O=np.arange(-10,10.01,.2);R=np.zeros((len(O),len(X),3),'f4')
    for b in range(0,len(X),40):
        x=X[b:b+40];c=(x.min(0)+x.max(0))/2;r=max(x.max(0)-x.min(0))/2+11;px=int(r*16);im=np.asarray(g.vyr(c[0],c[1],r,px),'f4');P=x[None]+n[None,b:b+40]*O[:,None,None];i=np.clip(((P-(c-r))*8).astype(int),0,px-1);R[:,b:b+40]=im[i[...,1],i[...,0]]
    return R,O
if __name__=='__main__':
    ks=list(map(int,sys.argv[1:]));o=Image.new('RGB',(1640,len(ks)*205));d=ImageDraw.Draw(o)
    for j,k in enumerate(ks):
        R,O=pas(k);l=R.mean(2);m=np.median(l/np.median(l[(abs(O)<1.8)],0).clip(8),1);im=Image.fromarray((255*(R/255)**.6).clip(0,255).astype('u1')).resize((R.shape[1]*8,202));o.paste(im,(0,j*205))
        e=s.C[k][2]/2
        for v in(-e,e):y=j*205+(v+10)*10.1;d.line((0,y,1440,y),fill=(255,220,0))
        for i in range(len(O)-1):d.line((1450+(m[i]-.5)*120,j*205+(O[i]+10)*10.1,1450+(m[i+1]-.5)*120,j*205+(O[i+1]+10)*10.1),fill=(0,255,255))
        d.line((1510,j*205,1510,j*205+202),fill=(90,90,90));d.text((4,j*205+3),f'{k} {s.C[k][3]} {s.C[k][2]}',fill=(0,255,0))
    o.save('sirt.jpg',quality=88)
