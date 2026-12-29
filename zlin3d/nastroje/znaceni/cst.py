"""cst.py i j | vse – pravidelné řady čar stání na ortofotu (dl4, 0,25 m): hřebenový filtr délky 4,5 m, řetězy ≥4 rovnoběžných čar s roztečí 2,2–3,4 m"""
import numpy as np,cv2,json,sys,os
from multiprocessing import Pool
cv2.setNumThreads(1)
D=np.load('dl4.npy',mmap_mode='r');Ix=[tuple(q) for q in np.load('dl4_i.npy').tolist()];ID={q:n for n,q in enumerate(Ix)}
M=np.load('hrM.npy',mmap_mode='r');B=np.load('skB.npy',mmap_mode='r');KM=np.load('cstK.npy',mmap_mode='r');NT=48;KL=9
def ker():
    o=[]
    for t in range(NT):
        a=np.pi*t/NT;u=np.array([np.cos(a),np.sin(a)]);y,x=np.mgrid[-12:13,-12:13];s=x*u[0]+y*u[1];n=-x*u[1]+y*u[0]
        wl=np.clip(KL+.5-abs(s),0,1);c=np.clip(1.0-abs(n),0,1)*wl;b=(np.clip(1-abs(abs(n)-3),0,1))*wl;o.append((c/c.sum()-b/b.sum()).astype('f4'))
    return o
KK=ker()
def okno(i,j,p=48):
    S=1000+2*p;im=np.zeros((S,S,3),'u1')
    for a in(-1,0,1):
        for b in(-1,0,1):
            n=ID.get((i+a,j+b))
            if n is None:continue
            x0=a*1000+p;y0=b*1000+p;X0,X1=max(0,x0),min(S,x0+1000);Y0,Y1=max(0,y0),min(S,y0+1000)
            im[Y0:Y1,X0:X1]=D[n][Y0-y0:Y1-y0,X0-x0:X1-x0]
    return im
def dl(q):
    i,j=q;p=48;im=okno(i,j,p);x0=i*250-p/4;z0=j*250-p/4;S=im.shape[0]
    zi=((z0+6800)*2+np.arange(S)/2).astype(int);xi=((x0+7250)*2+np.arange(S)/2).astype(int);ok=(zi>=0)&(zi<20000);ox=(xi>=0)&(xi<22500)
    P=np.zeros((S,S),'u1');P[np.ix_(ok,ox)]=((M[zi[ok][:,None],xi[ox][None]]==0)&(B[zi[ok][:,None],xi[ox][None]]==0)).astype('u1')
    P2=np.zeros((S,S),'u1');P2[np.ix_(ok,ox)]=KM[zi[ok][:,None],xi[ox][None]]
    if (P&P2).sum()<900:return []
    g=im.astype('f4').mean(2);lg=np.log(g+8);sd=np.sqrt(np.maximum(cv2.blur(lg*lg,(41,41))-cv2.blur(lg,(41,41))**2,1e-4))
    R=np.full((S,S),-9,'f4');T=np.zeros((S,S),'u1')
    for t,k in enumerate(KK):
        r=cv2.filter2D(lg,-1,k);m=r>R;R[m]=r[m];T[m]=t
    pk=(R>=cv2.dilate(R,np.ones((5,5))))&(R>.03)&(R<.5)&(P2>0)&(cv2.erode(cv2.dilate(P,np.ones((13,13),'u1')),np.ones((13,13),'u1'))>0)&(g<235)
    y,x=np.nonzero(pk)
    if len(y)<4:return []
    r=R[y,x];t=T[y,x];bl=(x//250)*8+(y//250);o=np.argsort(-r);cn={};oo=[]
    for k in o:
        b_=int(bl[k]);cn[b_]=cn.get(b_,0)+1
        if cn[b_]<=700:oo.append(k)
    o=np.array(oo);x,y,r,t=x[o].astype(float),y[o].astype(float),r[o],t[o]
    # potlačit body na téže čáře
    a=np.pi*t/NT;ux,uy=np.cos(a),np.sin(a);keep=np.ones(len(x),bool);C={}
    for k in range(len(x)):
        c=(int(x[k]//16),int(y[k]//16));hit=False
        for q1 in(-1,0,1):
            for q2 in(-1,0,1):
                for m in C.get((c[0]+q1,c[1]+q2),()):
                    dx,dy=x[k]-x[m],y[k]-y[m]
                    dt=abs(int(t[k])-int(t[m]));dt=min(dt,NT-dt)
                    if dt<=5 and abs(-dx*uy[m]+dy*ux[m])<2.6 and abs(dx*ux[m]+dy*uy[m])<13:hit=True;break
                if hit:break
            if hit:break
        if hit:keep[k]=False
        else:C.setdefault(c,[]).append(k)
    x,y,r,t,ux,uy=(v[keep] for v in(x,y,r,t,ux,uy));n=len(x)
    # řetězy
    G={}
    for k in range(n):G.setdefault((int(x[k]//16),int(y[k]//16)),[]).append(k)
    def nej(px,py,tk,tol=1.7):
        b=None;c=(int(px//16),int(py//16))
        for q1 in(-1,0,1):
            for q2 in(-1,0,1):
                for m in G.get((c[0]+q1,c[1]+q2),()):
                    dt=abs(int(t[m])-tk);dt=min(dt,NT-dt)
                    if dt>1:continue
                    dn=abs(-(px-x[m])*uy[m]+(py-y[m])*ux[m]);ds=abs((px-x[m])*ux[m]+(py-y[m])*uy[m])
                    if dn<tol and ds<7 and (b is None or dn<b[0]):b=(dn,m)
        return b
    used=np.zeros(n,bool);out=[]
    for k in np.argsort(-r):
        if used[k]:continue
        best=None
        for st in np.arange(8.8,13.7,.35):                       # rozteč kolmo na čáru, px
            for sh in(0,-.58,.58,-1,1,-.36,.36):                   # šikmá stání
                L=[(0,int(k))];mi=0
                for sg in(1,-1):
                    cx,cy=x[k],y[k];q=0;ms=0
                    while ms<4 and q<60:
                        q+=1;px=cx+sg*(-uy[k]*st+ux[k]*st*sh);py=cy+sg*(ux[k]*st+uy[k]*st*sh);h=nej(px,py,int(t[k]))
                        if h is None or used[h[1]]:ms+=1;cx,cy=px,py
                        else:
                            if ms:mi+=ms
                            ms=0;L.append((sg*q,h[1]));cx,cy=x[h[1]],y[h[1]]
                if len(L)<4:continue
                sc=len(L)-.5*mi
                if best is None or sc>best[0]:best=(sc,L,st,sh,mi)
        if best and best[0]>=3.6:
            L=best[1];I=[m for _,m in L];used[I]=True
            # přímost řady a pravidelnost
            I=np.array(I);w=np.array([a for a,_ in L]);A=np.c_[w,np.ones(len(w))];ex=x[I]-A@np.linalg.lstsq(A,x[I],rcond=None)[0];ey=y[I]-A@np.linalg.lstsq(A,y[I],rcond=None)[0]
            en=np.abs(-ex*uy[k]+ey*ux[k]);rm=float(en.mean())
            out.append([round(x0+(x[I].mean())/4,1),round(z0+y[I].mean()/4,1),len(I),round(best[2]/4,2),best[3],best[4],round(rm/4,2),round(float(r[I].mean()),3),[[round(x0+x[m]/4,2),round(z0+y[m]/4,2),round(float(ux[m]),3),round(float(uy[m]),3),round(float(r[m]),3)] for m in I]])
    return [o for o in out if i*250<=o[0]<i*250+250 and j*250<=o[1]<j*250+250]
if __name__=='__main__':
    if sys.argv[1]!='vse':
        import time;t=time.time();R=dl((int(sys.argv[1]),int(sys.argv[2])));print(time.time()-t)
        for o in sorted(R,key=lambda o:-o[2]):print(*o[:8])
    else:
        K=[q for q in Ix if -7260<=q[0]*250<4000];R=[]
        with Pool(4) as p:
            for n,o in enumerate(p.imap_unordered(dl,K,chunksize=4)):R+=o
        json.dump(R,open('cst.json','w'));print(len(R),'řad',sum(o[2] for o in R),'čar')
