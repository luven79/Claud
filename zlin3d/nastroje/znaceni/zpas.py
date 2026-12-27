"""Narovnané pásy podél nové osy s měřítkem a dnešním značením: zpas.py id … -> zpas_N.jpg (nahoře snímek, dole snímek + značení)"""
import json,sys,math,numpy as np
from PIL import Image,ImageDraw
import sirs as s, autg_f as g
C={c[0]:c for c in json.loads(json.loads(open('cst68.txt').read()[5:]))}
def osa(k):
    q=np.array(C[k][4],'f8').reshape(-1,2);D=np.hypot(*np.diff(q,axis=0).T);q=q[np.r_[True,D>.02]];D=np.hypot(*np.diff(q,axis=0).T);c=np.r_[0,np.cumsum(D)];return q,c
def bod(k,t,o):
    q,c=osa(k);t=np.atleast_1d(np.asarray(t,'f8'));o=np.broadcast_to(np.asarray(o,'f8'),t.shape);f=lambda a:np.c_[np.interp(a,c,q[:,0]),np.interp(a,c,q[:,1])]
    u=f(np.minimum(t+2,c[-1]))-f(np.maximum(t-2,0));u/=np.hypot(*u.T)[:,None];return f(t)+np.c_[-u[:,1],u[:,0]]*o[:,None],u
if __name__=='__main__':
    F=json.load(open('/home/user/Claud/zlin3d/zlin_znaceni.json'));K=12;H=9;J=[]
    for k in map(int,sys.argv[1:]):
        L=osa(k)[1][-1];J+=[(k,a,min(a+95,L)) for a in np.arange(0,max(L-8,1),90)]
    LL=[np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20 for l in F['l']]+[np.cumsum(np.array(l,float).reshape(-1,2),0)/20 for l in F['p']]
    for X,Z,L,w,A in np.array(F['r'],float).reshape(-1,5):u=np.array([math.cos(A/1000),math.sin(A/1000)])*L/40;LL.append(np.array([[X/20,Z/20]-u,[X/20,Z/20]+u]))
    for n in range(0,len(J),4):
        im=Image.new('RGB',(1180,4*2*(2*H*K+6)));d=ImageDraw.Draw(im)
        for j,(k,a,b) in enumerate(J[n:n+4]):
            t=np.arange(a,b,1/K);o=np.arange(-H,H,1/K);P,u=bod(k,t,0);N=np.c_[-u[:,1],u[:,0]];R=np.zeros((len(o),len(t),3),'f4')
            for q in range(0,len(t),200):
                x=P[q:q+200];e=(x.min(0)+x.max(0))/2;r=max(x.max(0)-x.min(0))/2+11;px=int(r*24);I=np.asarray(g.vyr(e[0],e[1],r,px),'f4');W=x[None]+N[None,q:q+200]*o[:,None,None];i=np.clip(((W-(e-r))*12).astype(int),0,px-1);R[:,q:q+200]=I[i[...,1],i[...,0]]
            t0=Image.fromarray((255*np.clip(((R/255)**.55-.2)/.7,0,1)).astype('u1'));y0=j*2*(2*H*K+6);im.paste(t0,(24,y0));y1=y0+2*H*K+6;im.paste(t0,(24,y1))
            for yy in(y0,y1):
                for m in range(-H,H+1):
                    if m%2==0:d.text((2,yy+(m+H)*K-5),str(m),fill=(255,255,0))
                for m in range(int(math.ceil(a/5)*5),int(b)+1,5):
                    x=24+(m-a)*K;d.line((x,yy,x,yy+(12 if m%10==0 else 6)),fill=(255,0,255));d.line((x,yy+2*H*K-8,x,yy+2*H*K),fill=(255,0,255))
                    if m%10==0:d.text((x+2,yy),str(m),fill=(255,255,0))
            d.text((60,y0+2*H*K-12),f'{k} {C[k][3]} w{C[k][2]}'.encode('ascii','ignore').decode(),fill=(0,255,0))
            for l in LL:
                if abs(l[:,0]-P[:,0].mean()).min()>70 or abs(l[:,1]-P[:,1].mean()).min()>70:continue
                D=l[:,None]-P[None,::3];i=(D**2).sum(2).argmin(1);of=(D[np.arange(len(l)),i]*N[::3][i]).sum(1);al=t[::3][i]
                if (abs(of)<H).any():d.line([(24+(x-a)*K,y1+(v+H)*K) for x,v in zip(al,of)],fill=(255,0,0),width=2)
        im.save(f'zpas_{n//4}.jpg',quality=86);print(n//4,J[n:n+4])
