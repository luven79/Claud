# přichycení auta na obrys na ortofotu: největší kontrast podél obvodu obdélníku 4,3 x 1,8 m
import numpy as np,json,math
from multiprocessing import Pool
from scipy import ndimage as nd
import autg_f as g
F="1 2 9 16 18 20 22 25 26 27 28 35 38 48 50 53 58 59 60 61 70 72 73 74 76 77 79 80 86 87 91 92 95 98 101 102 103 104 105 106 107 108 109 111 120 121 122 123 124 126 127 131 133 134 135 136 142 147 148 155 156 159 160 161 162 165 166 170 175 176 179 182 183 184 185 186 188 189 191 194 198 200 202 204 206 207 217 221 222 224 225 227 238 258 259 260 262 263 264 285 289 297 299 303 307 310 314 320 325 327 336 354 357 369 370 375 377 393 399 412 413 418 420 428 431 433 450 452 477 495 497 507 520 522 523 525 526 528 529 530 531 532 533 535 537 538 539 540 542 543 544 545 547 553 554 560 562"
F=set(map(int,F.split()));L=np.load('autsel.npy').astype(int);q=np.load('autch.npy')
def sn(n):
    i=L[n];x,z,a=q[i,:3];R=6.;k=14
    im=np.asarray(g.vyr(x,z,R,int(2*R*k)),'f4');im=np.log(im+12);im=np.stack([nd.gaussian_filter(im[...,c],1.6) for c in range(3)],-1)
    b=None
    for da in(0,-10,10,-20,20,-45,45,90):
        t=math.radians(a+da);c,s=math.cos(t),math.sin(t);U=np.linspace(-1.8,1.8,9);V=np.linspace(-.6,.6,4);G,H=np.meshgrid(np.arange(-2.4,2.41,.2),np.arange(-2.4,2.41,.15));u0=G.ravel()[:,None];v0=H.ravel()[:,None]
        def S(u,v):
            X=(R+c*(u0+u)-s*(v0+v))*k;Y=(R+s*(u0+u)+c*(v0+v))*k;return im[np.clip(Y.astype(int),0,im.shape[0]-1),np.clip(X.astype(int),0,im.shape[1]-1)]
        o=U*0;e=V*0;m=np.array([np.median(abs(A-B).mean(-1),1) for A,B in((S(U,o+1.15),S(U,o+.65)),(S(U,o-1.15),S(U,o-.65)),(S(e+2.4,V),S(e+1.9,V)),(S(e-2.4,V),S(e-1.9,V)))])
        sc=np.minimum(m,.45).mean(0)+.5*np.minimum(m[0],m[1])-.012*(u0[:,0]**2+v0[:,0]**2)-(.05 if da else 0)-(.05 if abs(da)>20 else 0);w=int(np.argmax(sc));uu,vv=float(u0[w,0]),float(v0[w,0])
        if b is None or sc[w]>b[0]:b=(float(sc[w]),x+c*uu-s*vv,z+s*uu+c*vv,(a+da)%180,uu,vv,da)
    return n,b
if __name__=='__main__':
    K=[n for n in range(len(L)) if n not in F]
    with Pool(4) as p:r=p.map(sn,K,chunksize=8)
    json.dump([[int(n),*map(float,b)] for n,b in r],open('autsn.json','w'));b=np.array([b for _,b in r]);print(len(F),len(K),np.percentile(b[:,0],[5,25,50,75]),np.median(b[:,4:6],0))
