"""tpl.py out s0 s1 h0 h1 k – pruh W s plochami av/v (červeně, číslo), silnicemi (azurově), čarami (žlutě) z aktuálních dat"""
import sys
from tw1 import *
import cv2,os
DIR=os.environ.get('DATA','/home/user/Claud/zlin3d/')
from scipy.spatial import cKDTree
def so(A,g):
    g=np.asarray(g,float).reshape(-1,2);s=np.arange(-30,A.Q[-1]+30,.25)
    if not hasattr(A,'T'):A.s=s;x=np.interp(s,A.Q,A.X);z=np.interp(s,A.Q,A.Z);m=(s>=0)&(s<=A.Q[-1]);A.s=s[m];A.p=np.c_[x,z][m];A.T=cKDTree(A.p);a,b=A.bod(A.s,0*A.s+1);A.n=np.c_[a,b]-A.p
    d,i=A.T.query(g);w=g-A.p[i];return A.s[i],(w*A.n[i]).sum(1),d
def pruh(f,A,s0,s1,h0,h1,k,rows=1,mark=1):
    M.init();S=json.load(open(DIR+'zlin_sirky.json'));N=json.load(open(DIR+'zlin_znaceni.json'));out=[];L=(s1-s0)/rows
    for r in range(rows):
        a=s0+r*L;SS,OO=np.meshgrid(a+np.arange(0,L,1/k),np.arange(h1,h0,-1/k));x,z=A.bod(SS,OO);im=zes(np.nan_to_num(M.smp(x,z)).astype('f4')).copy()
        U=lambda g:(lambda q:np.c_[(q[0]-a)*k,(h1-q[1])*k].astype(int))(so(A,g))
        def pl(g,c,w,cl=0,near=30):
            q=so(A,g);
            if (q[2]>near).all() or q[0].max()<a or q[0].min()>a+L:return None
            u=np.c_[(q[0]-a)*k,(h1-q[1])*k].astype(np.int32);cv2.polylines(im,[u],bool(cl),c,w,cv2.LINE_AA);return u
        for i,e in enumerate(S['av']):
            u=pl(e[1],(255,60,60),2,1)
            if u is not None:
                v=u[np.clip(len(u)//2,0,len(u)-1)];w=u[(u[:,0]>0)&(u[:,0]<L*k)&(u[:,1]>0)&(u[:,1]<(h1-h0)*k)]
                if len(w):cv2.putText(im,str(i),tuple(int(t) for t in w[len(w)//2]),0,.6,(255,255,255),2)
        for i,e in enumerate(S['v']):pl(e,(255,140,0),2,1)
        if mark:
            for q in S.get('dp',[]):pl(q[1],(255,0,255),2,1)
            for q in S.get('sv',[]):pl(q,(0,255,0),2)
            for q in N['p']:pl(np.cumsum(np.array(q,float).reshape(-1,2),0)/20,(0,255,255),1,1,24)
            rr=np.array(N['r'],float).reshape(-1,5);u,v=np.cos(rr[:,4]/1000)*rr[:,2]/40,np.sin(rr[:,4]/1000)*rr[:,2]/40;c=rr[:,:2]/20;ds,do,dd=so(A,c);near=(ds>a-5)&(ds<a+L+5)&(dd<26)
            for k_ in np.flatnonzero(near):pl([[c[k_,0]-u[k_],c[k_,1]-v[k_]],[c[k_,0]+u[k_],c[k_,1]+v[k_]]],(0,255,160),1)
            for l in N['l']:
                P=np.cumsum(np.array(l[1:],float).reshape(-1,2),0)/20
                pl(P,(255,255,0),1,0,24)
        for t in range(0,int(L),10):cv2.putText(im,str(int(a+t)),(int(t*k),12),0,.45,(0,255,0),1);cv2.line(im,(int(t*k),0),(int(t*k),8),(0,255,0),1)
        for o in range(int(h0)//4*4+4,int(h1),4):cv2.putText(im,str(o),(2,int((h1-o)*k)+4),0,.42,(0,255,255),1)
        out.append(im)
    cv2.imwrite(f,np.vstack(out)[...,::-1],[1,88])
if __name__=='__main__':
    a=sys.argv;pruh(a[1],ST if len(a)>8 else W,*map(float,a[2:7]),int(a[7]))
