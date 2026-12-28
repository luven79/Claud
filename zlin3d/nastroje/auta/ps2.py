"""výřezy podezřelých aut: vlevo snímek, vpravo snímek s obrysem auta; zesvětlené"""
import json,numpy as np,pickle,functools,sys
from PIL import Image,ImageDraw
A=np.array(json.load(open('/home/user/Claud/zlin3d/zlin_auta.json'))['a'],float).reshape(-1,4);S=pickle.load(open('ps1.pkl','rb'))
rel,rb,par,main=S['rel'],S['rb'],S['par'],S['main']
g1=np.flatnonzero(S['a1']);g2=np.flatnonzero(main&~S['a1']&(rb<9)&(rel>10)&(rel<80)&(par<2));g3=np.flatnonzero(main&~S['a1']&(rb<1.5)&(rel>=80)&(par<2))
g4=np.flatnonzero(~main&(rb<2.2)&(rel>14)&(rel<78)&(par==0))
g5=np.setdiff1d(np.flatnonzero(S['a3']),np.r_[g1,g2,g3,g4])
print([len(g) for g in(g1,g2,g3,g4,g5)])
@functools.lru_cache(12)
def dl(a,b):return Image.open(f'hi/{a}_{b}.jpg').convert('RGB')
def cut(x,z,r=9,px=132):
    o=Image.new('RGB',(px,px));k=px/(2*r)
    for a in range(int((x-r)//250),int((x+r)//250)+1):
        for b in range(int((z-r)//250),int((z+r)//250)+1):
            try:im=dl(a,b)
            except Exception:continue
            W,H=im.size;x0,x1=max(x-r,a*250),min(x+r,a*250+250);z0,z1=max(z-r,b*250),min(z+r,b*250+250)
            c=im.crop([int(v) for v in((x0-a*250)*W/250,(z0-b*250)*H/250,(x1-a*250)*W/250,(z1-b*250)*H/250)]).resize((max(1,round((x1-x0)*k)),max(1,round((z1-z0)*k))),3);o.paste(c,(round((x0-x+r)*k),round((z0-z+r)*k)))
    v=np.asarray(o,'f4')/255;m=v.mean();return Image.fromarray((np.clip(v**(np.log(.48)/np.log(np.clip(m,.05,.9))),0,1)*255).astype('u1')),k
def list_(ix,out,nc=7,nr=11):
    ix=sorted(ix,key=lambda i:(A[i,0]//2500,A[i,1]//2500))
    for p in range(0,len(ix),nc*nr):
        s=ix[p:p+nc*nr];o=Image.new('RGB',(nc*270,((len(s)+nc-1)//nc)*136));d=ImageDraw.Draw(o)
        for n,i in enumerate(s):
            x,z,t=A[i,0]/10,A[i,1]/10,np.radians(A[i,2]);im,k=cut(x,z);X,Y=n%nc*270,n//nc*136;o.paste(im,(X,Y));o.paste(im,(X+134,Y));c,sn=np.cos(t),np.sin(t)
            d.polygon([(X+134+66+(c*u-sn*v)*k,Y+66+(sn*u+c*v)*k) for u,v in((2.15,.88),(2.15,-.88),(-2.15,-.88),(-2.15,.88))],outline=(255,0,255));d.text((X+2,Y+1),str(i),fill=(255,255,0),stroke_width=1,stroke_fill=0)
        o.save(f'{out}_{p//(nc*nr)}.jpg',quality=86);print(out,p//(nc*nr),len(s))
if __name__=='__main__':
    list_(np.r_[g1,g2,g3],'pA');list_(g4,'pB');list_(g5,'pC')
