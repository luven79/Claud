"""osy73w.py out.jpg id[:t0] … – narovnané pruhy: žlutá = model, fialová = změřený okraj; mřížka po 2 m"""
import sys,numpy as np
from PIL import Image,ImageDraw
from osy73s import P,D,geo
import osy73m as M
def pas(L,out,NW=None):
    M.init();H=150;o=Image.new('RGB',(1500,len(L)*(H+6)));d=ImageDraw.Draw(o)
    for j,q in enumerate(L):
        k=int(q[0]);t,A,B=D[k];Lm=t[-1];g=np.isfinite(A);t0=float(q[1]) if len(q)>1 else max(.5,min((t[g][len(t[g])//2] if g.any() else Lm/2)-50,Lm-100));tt=np.arange(max(.5,t0),min(t0+100,Lm),.15)
        c,n=geo(k,tt);of=np.arange(-7.5,7.5,.1);im=np.nan_to_num(M.smp(c[:,0,None]+n[:,0,None]*of,c[:,1,None]+n[:,1,None]*of)).transpose(1,0,2);v=im.mean(-1,keepdims=True);im=(np.clip((im/255)**.65,0,1)*255).astype('u1')
        X=lambda t_:(t_-tt[0])*15;Y=lambda s:j*(H+6)+H/2+s*10;o.paste(Image.fromarray(im).resize((int(len(tt)*2.25),H)),(0,j*(H+6)));w=(P[k][2] or 5)/2
        for s in(-w,w):
            for x in range(0,int(len(tt)*2.25),18):d.line((x,Y(s),x+8,Y(s)),fill=(255,230,0))
        for i in np.flatnonzero(g&(t>=tt[0])&(t<tt[-1])):
            for s in(A[i],B[i]):d.rectangle((X(t[i])-2,Y(s)-1,X(t[i])+2,Y(s)+1),fill=(255,0,255))
        if NW and k in NW:
            for a,b in zip(NW[k],NW[k][1:]):
                if b[0]>tt[0] and a[0]<tt[-1]:
                    for z in(1,2):d.line((X(a[0]),Y(a[z]),X(b[0]),Y(b[z])),fill=(0,255,255))
        d.text((3,j*(H+6)+2),f'{k} {P[k][1]} {(P[k][3] or "").encode("ascii","ignore").decode()} w{P[k][2]} {c[len(c)//2].round()}',fill=(0,255,0))
    o.save(out,quality=88)
if __name__=='__main__':pas([a.split(':') for a in sys.argv[2:]],sys.argv[1])
