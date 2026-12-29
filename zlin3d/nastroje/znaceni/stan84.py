"""stan84.py – slabé čáry stání: řada podél úzkého parkoviště (D.pk) nebo řady aut; hřeben s krokem 2,2–2,9 m se hledá v podélném profilu; list stq_N.jpg, stan84.json"""
import json,numpy as np,cv2,sys
import osy73m as M;M.init()
Z='/home/user/Claud/zlin3d/';D=json.load(open(Z+'zlin.json'))['pk'];S=np.array(json.load(open(Z+'zlin_znaceni.json'))['s']).reshape(-1,8)[:,:4]/20;SC=S[:,:2]+S[:,2:]/2
A=np.array(json.load(open(Z+'zlin_auta.json'))['a'],float).reshape(-1,4);AC=A[:,:2]/10
R=[]
def zkus(c,u,L,W,src):
    v=np.array([-u[1],u[0]]);best=None;n=int(L*8)+1;t=np.arange(n)/8-L/2
    if n<60:return
    for off in np.arange(-1.5,1.6,.5) if W>5.5 else (0,):
        ww=np.arange(-1.7,1.71,.2)+off;P=c+t[:,None,None]*u+ww[None,:,None]*v;I=M.smp(P[...,0],P[...,1])
        I=np.asarray(I,float);g=I.reshape(n,len(ww),-1).mean(2);g=np.log(g+8)
        k=13;pad=np.pad(g,((6,6),(0,0)),'edge');med=np.median(np.lib.stride_tricks.sliding_window_view(pad,k,0),-1);d=np.clip(g-med,-.12,.16)
        p=np.median(d,1)*.5+d.mean(1)*.5;car=np.zeros(n,bool);q=AC-c;a=q@u;b=q@v
        for s in a[(np.abs(b-off)<2.6)&(np.abs(a)<L/2+2)]:car|=np.abs(t-s)<1.25
        ok=~car
        if ok.sum()<40:continue
        p=p-p[ok].mean();sd=p[ok].std()+1e-4
        for st in np.arange(2.2,2.91,.025):
            for ph in np.arange(0,st,.125):
                x=np.arange(-L/2+ph,L/2+.01,st);i=np.round((x+L/2)*8).astype(int);i=i[(i>0)&(i<n-1)];i=i[ok[i]]
                if len(i)<4:continue
                h=np.maximum(np.maximum(p[i-1],p[i]),p[i+1]);s=(h.mean()-.6*sd)/sd*np.sqrt(len(i));fr=(h>.6*sd).mean()
                if best is None or s*fr>best[0]:best=(s*fr,st,ph,off,len(i),fr,h.mean())
    if best and best[0]>1.7 and best[5]>.72 and best[6]>.016:R.append([*best,*c,*u,L,W,src])
def ma(c,r):return (np.hypot(*(SC-c).T)<r).sum()
for n,p in enumerate(D):
    p=np.array(p,'f4').reshape(-1,2);(cx,cz),(w,h),a=cv2.minAreaRect(p);a=np.radians(a);u=np.array([np.cos(a),np.sin(a)])
    if w<h:w,h=h,w;u=np.array([-u[1],u[0]])
    ar=cv2.contourArea(p)
    if not(3.6<h<8 and w>9 and ar>.8*w*h):continue
    for k in range(max(1,round(w/40))):   # po úsecích do 40 m
        m=max(1,round(w/40));c=np.array([cx,cz])+u*((k+.5)/m-.5)*w
        if ma(c,min(w/m/2,12))>3:continue
        zkus(c,u,w/m,h,n)
print(len(R));json.dump([[float(x) for x in r] for r in R],open('stan84.json','w'))
R.sort(key=lambda r:-r[0]);H=int(sys.argv[1]) if len(sys.argv)>1 else 44
for s0 in range(0,len(R),H):
    rows=[]
    for q,r in enumerate(R[s0:s0+H]):
        s,st,ph,off,m,fr,am,cx,cz,ux,uz,L,W,n=r;u=np.array([ux,uz]);v=np.array([-uz,ux]);px=20;w=int(42*px);t=(np.arange(w)+.5)/px-21;o=(np.arange(int(8*px))+.5)/px-4+off;P=np.array([cx,cz])+t[None,:,None]*u+o[:,None,None]*v
        I=np.nan_to_num(np.asarray(M.smp(P[...,0],P[...,1]),float));I=np.clip(255*(I/255)**.5,0,255);k=I[np.abs(t)[None,:].repeat(len(o),0)<L/2];lo,hi=np.percentile(k,[2,99]);I=np.clip((I-lo)/(hi-lo)*255,0,255).astype('u1')[...,::-1].copy();J=I.copy()
        for x in np.arange(-L/2+ph,L/2+.01,st):cv2.line(J,(int((x+21)*px),int(1.4*px)),(int((x+21)*px),int(6.6*px)),(0,255,255),1)
        B=np.hstack([I,np.zeros((len(I),6,3),'u1'),J]);cv2.putText(B,f'{s0+q}: {cx:.0f},{cz:.0f} s{s:.1f} k{st:.2f} n{m:.0f}',(4,14),0,.5,(0,255,0),1);rows.append(B)
    h=len(rows);B=np.vstack([rows[i] if i<h else np.zeros_like(rows[0]) for i in range(H)]);cv2.imwrite(f'stq_{s0//H}.jpg',cv2.resize(B,None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA),[1,88])
