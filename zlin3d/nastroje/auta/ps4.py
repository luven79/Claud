import pickle,numpy as np,json,sys
from multiprocessing import Pool
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ps2 import cut,A
from PIL import Image,ImageDraw
D=pickle.load(open('ps3.pkl','rb'));R=D['R'];j=D['j']
def rohy(d,X,Y,k,q,c,ho=(0,0)):
    t=np.radians(q[2]);co,sn=np.cos(t),np.sin(t);f=lambda u,v:(X+66+(ho[0]+co*u-sn*v)*k,Y+66+(ho[1]+sn*u+co*v)*k)
    for u in(2.15,-2.15):
        for v in(.88,-.88):d.line((f(u,v),f(u-np.sign(u)*.9,v)),fill=c);d.line((f(u,v),f(u,v-np.sign(v)*.45)),fill=c)
def list1(a):
    s,out,nov=a;nc=14;o=Image.new('RGB',(nc*134,((len(s)+nc-1)//nc)*134));d=ImageDraw.Draw(o)
    for n,i in enumerate(s):
        x,z=A[i,0]/10,A[i,1]/10;im,k=cut(x,z,8);X,Y=n%nc*134,n//nc*134;o.paste(im,(X,Y));rohy(d,X,Y,k,A[i],(255,0,255))
        if nov:r=R[j[i]];rohy(d,X,Y,k,r,(0,255,255),(r[0]-x,r[1]-z))
        d.text((X+2,Y+1),str(i),fill=(255,255,0),stroke_width=1,stroke_fill=0)
    o.save(out,quality=84)
def listy(ix,jm,nov=0,m=154):
    ix=sorted(ix,key=lambda i:(A[i,0]//2500,A[i,1]//2500,A[i,0]//250));W=[(ix[p:p+m],f'{jm}_{p//m}.jpg',nov) for p in range(0,len(ix),m)]
    with Pool(4) as po:po.map(list1,W,chunksize=1)
    print(jm,len(W),len(ix))
if __name__=='__main__':
    n=np.arange(len(A));s=np.flatnonzero(D['sn']&(D['da']>12));listy(s[::4],'qS',1);listy(np.flatnonzero(D['nf']&(n<22500)),'qN')
