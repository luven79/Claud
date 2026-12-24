# stojící auta z ortofota (0,25 m) a rozdílu DMP − DMR: natočená šablona 4,4 × 1,8 m; python3 auta.py a b … (dlaždice 250 m) -> auta/{a}_{b}.json
exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read())
import sys
GW=np.hstack([np.load(S+'mal/dmr2w.npy')-224.4413,G]);gr=lambda x,z:GW[np.clip(((np.asarray(z)+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((np.asarray(x)+7250)/2).astype(int),0,GW.shape[1]-1)]
from PIL import Image
from scipy import ndimage as NDI
from scipy.signal import fftconvolve
POV=np.hstack([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))]);os.makedirs(S+'auta',exist_ok=True)
D_=json.load(open(Z+'zlin.json'));BUI=[]
for b in D_['b']:
    if b[1]<99:
        q=Polygon(np.array(b[4][0]).reshape(-1,2));BUI.append(q if q.is_valid else q.buffer(0))
for o in json.load(open(Z+'zlin_domy.json'))['n']+json.load(open(Z+'zlin_zapad.json'))['n']:
    r=o[0] if isinstance(o[0][0],(int,float)) else o[0][0];q=Polygon(np.array(r).reshape(-1,2)/10);BUI.append(q if q.is_valid else q.buffer(0))
BTR=STRtree(BUI);PX=.25;M=16;NA=24
def templ(ang):
    n=15;g=np.arange(-n,n+1)*PX;X,Y=np.meshgrid(g,g);u=X*math.cos(ang)+Y*math.sin(ang);v=-X*math.sin(ang)+Y*math.cos(ang);u,v=abs(u),abs(v)
    ins=((u<2.1)&(v<.8)).astype(float);sid=((u<1.9)&(v>1.05)&(v<1.35)).astype(float);end=((u>2.45)&(u<2.85)&(v<.7)).astype(float)
    return ins/ins.sum(),sid/sid.sum(),end/end.sum()
TP=[templ(k*math.pi/NA) for k in range(NA)]
import scipy.fft as SF
_n=int((250+2*M)/PX);_m=SF.next_fast_len(_n+30,True);FT=lambda t:SF.rfft2(t.astype(np.float32),(_m,_m))
def half(ang):   # jednotlivé strany a konce zvlášť – světlé auto musí být ohraničené ze všech stran
    n=15;g=np.arange(-n,n+1)*PX;X,Y=np.meshgrid(g,g);u=X*math.cos(ang)+Y*math.sin(ang);v=-X*math.sin(ang)+Y*math.cos(ang);o=[((abs(u)<1.75)&(abs(v)<.7)).astype(float)]
    for sg in(1,-1):o.append(((abs(u)<1.6)&(v*sg>1.1)&(v*sg<1.4)).astype(float))
    for sg in(1,-1):o.append(((u*sg>2.45)&(u*sg<3.0)&(abs(v)<.7)).astype(float))
    return [FT(t/t.sum()) for t in o]
TF=[(FT(ti-.75*ts-.35*te),FT(ti-.7*ts-.3*te),half(k*math.pi/NA)) for k,(ti,ts,te) in enumerate(TP)]
def run(a,b,dbg=False):
    n=int((250+2*M)/PX);x0,y0=a*250-M,b*250-M;im=np.zeros((n,n,3))
    for i in(-1,0,1):
        for j in(-1,0,1):
            f=S+f'hi/{a+i}_{b+j}.jpg'
            if not os.path.exists(f):
                if i==j==0:return None
                continue
            t=np.array(Image.open(f).convert('RGB').resize((1000,1000),Image.BOX)).astype(float);ox=int((i*250+M)/PX);oy=int((j*250+M)/PX)
            xs,ys=max(0,ox),max(0,oy);xe,ye=min(n,ox+1000),min(n,oy+1000);im[ys:ye,xs:xe]=t[ys-oy:ye-oy,xs-ox:xe-ox]
    c=(np.arange(n)+.5)*PX;X,Y=np.meshgrid(x0+c,y0+c);Xs,Ys=X[::2,::2],Y[::2,::2]
    h=dsm(Xs-.75+.75,Ys)-gr(Xs,Ys);h=np.repeat(np.repeat(h,2,0),2,1);h=NDI.gaussian_filter(h,1.2)
    hb=NDI.percentile_filter(h[::8,::8],20,9);hb=np.clip(NDI.zoom(hb,8,order=1)[:n,:n],-.4,.4);h=h-hb
    ob=np.zeros((n,n),bool)
    for q in BTR.query(box(x0,y0,x0+n*PX,y0+n*PX)):
        p=BUI[q].buffer(.4);bx=p.bounds;i0,i1=int(max(0,(bx[0]-x0)/PX)),int(min(n,(bx[2]-x0)/PX+2));j0,j1=int(max(0,(bx[1]-y0)/PX)),int(min(n,(bx[3]-y0)/PX+2))
        if i1>i0 and j1>j0:ob[j0:j1,i0:i1]|=contains_xy(p,X[j0:j1,i0:i1],Y[j0:j1,i0:i1])
    ip=np.clip(((X+7250)/2).astype(int),0,POV.shape[1]-1);jp=np.clip(((Y+6800)/2).astype(int),0,POV.shape[0]-1);pc=POV[jp,ip]
    gy=im.mean(2);green=(2*im[...,1]-im[...,0]-im[...,2])/(gy+12)
    ground=(h<.22)&~ob&(green<.1)&(pc==1);W=NDI.gaussian_filter(ground.astype(float),16)+1e-4
    # stíny: jas asfaltu počítat i s malým okolím (stín domu má vlastní úroveň)
    W2=NDI.gaussian_filter(ground.astype(float),5)+1e-3
    asp=np.stack([(NDI.gaussian_filter(im[...,k]*ground,16)/W*.15+NDI.gaussian_filter(im[...,k]*ground,5)/W2)/1.15 for k in range(3)],2);l=asp.mean(2)+14
    d=(im-asp)/l[...,None];lum=d.mean(2);sat=np.abs(d-lum[...,None]).sum(2);D=np.clip(np.where(lum>0,lum,-lum*.7),0,.8)+np.clip(sat,0,.6)*.9
    D[ob]=0;hh=np.clip(h,0,1.3);hh[h>3.2]=0
    if dbg:return D,hh,ob,h
    ok=(h<2.9)&~ob&(NDI.gaussian_filter((pc==1).astype(float),10)>.3)&(green<.22)
    gy_,gx_=np.mgrid[-18:19,-18:19]*PX;rr=np.hypot(gx_,gy_);ann=((rr>2.6)&(rr<4.4)).astype(float);ann/=ann.sum()
    fre=fftconvolve(((h<.25)&~ob&(green<.12)).astype(float),ann,'same');tall=NDI.maximum_filter(((h>2.9)|ob).astype(np.uint8),footprint=rr[12:25,12:25]<1.1);ok&=(fre>.33)&(tall==0)
    BD=np.zeros((n,n));BH=np.zeros((n,n));best=np.full((n,n),-9.);ba=np.zeros((n,n),int)
    gfr=NDI.uniform_filter((green>.13).astype(np.float32),9);ok&=gfr<.4
    DL=np.clip(lum,0,.9)+np.clip(sat-.06,0,.7)*.9;DL[ob]=0;FL=FT(DL);lit=l>58;IV=lambda A:SF.irfft2(A,(_m,_m))[15:15+n,15:15+n]
    bl=np.full((n,n),-9.);bk=np.zeros((n,n),int)
    FD,FH=FT(D),FT(hh)
    for k,(ta,tb,hv) in enumerate(TF):
        q0,s1,s2,e1,e2=[IV(FL*t) for t in hv];rl=q0-.8*np.maximum(s1,s2)-.55*np.maximum(e1,e2);m=rl>bl;bl[m]=rl[m];bk[m]=k
        rd=SF.irfft2(FD*ta,(_m,_m))[15:15+n,15:15+n];rh=SF.irfft2(FH*tb,(_m,_m))[15:15+n,15:15+n];r=rd+.12*rh
        m=r>best;best[m]=r[m];ba[m]=k;BD[m]=rd[m];BH[m]=rh[m]
    BHm=NDI.maximum_filter(BH,footprint=rr[11:26,11:26]<1.7);best[~ok|(BD<.05)|(BHm<.07)]=-9;best+=np.where(best>-5,.35*np.clip(BHm,0,.5),0);BH=BHm;bl[~ok|~lit]=-9;us=(bl>.13)&(bl+.05>best);best=np.where(us,bl+.12,best);ba=np.where(us,bk,ba);BD=np.where(us,9.,BD);hin=NDI.uniform_filter(hh,7);out=[];cand=np.argwhere((best==NDI.maximum_filter(best,5))&(best>.10));sc=best[cand[:,0],cand[:,1]];o=np.argsort(-sc);P=[]
    for q in o:
        j,i=cand[q];x,y=X[j,i],Y[j,i];an=ba[j,i]*math.pi/NA;cx,cy=math.cos(an)*2.05,math.sin(an)*2.05;px_,py_=-math.sin(an)*.82,math.cos(an)*.82
        R=Polygon([(x+cx+px_,y+cy+py_),(x+cx-px_,y+cy-py_),(x-cx-px_,y-cy-py_),(x-cx+px_,y-cy+py_)])
        if any(R.intersects(t) and R.intersection(t).area>.6 for t in P if abs(t.centroid.x-x)<5 and abs(t.centroid.y-y)<5):continue
        P.append(R);u_,v_=np.meshgrid(np.linspace(-1.3,1.3,9),np.linspace(-.6,.6,5));jj=np.clip((j+(u_*math.sin(an)+v_*math.cos(an))/PX).round().astype(int),0,n-1);ii=np.clip((i+(u_*math.cos(an)-v_*math.sin(an))/PX).round().astype(int),0,n-1);s=(im[jj,ii]+3)/(asp[jj,ii]+3)*112;s=s.reshape(-1,3);s=s[np.argsort(s.sum(1))][22:36];out.append([round(float(x),1),round(float(y),1),round(an,2),round(float(sc[q]),2),round(float(hin[j,i]),2),round(float(BD[j,i]),2),*np.median(s,0).astype(int).tolist(),112])
    out=[e for e in out if a*250<=e[0]<a*250+250 and b*250<=e[1]<b*250+250];l0=np.where(W2>.02,l,np.nan);dk=[]
    for q in range(100):
        t=l0[M*4+q//10*100:M*4+q//10*100+100,M*4+q%10*100:M*4+q%10*100+100];t=t[np.isfinite(t)]
        if len(t) and np.median(t)<52:dk.append(q)
    json.dump({'a':out,'t':dk},open(S+f'auta/{a}_{b}.json','w'));return out,im,x0,y0
if __name__=='__main__':
    import glob
    w,n=int(sys.argv[1]),int(sys.argv[2]);Q=sorted(tuple(map(int,os.path.basename(f)[:-4].split('_')[:2])) for f in glob.glob(S+'hi/*.jpg'));Q=[q for k,q in enumerate(sorted(set(Q))) if k%n==w]
    for a,b in Q:
        if os.path.exists(S+f'auta/{a}_{b}.json'):continue
        s_=POV[max(0,int((b*250+6800)/2)):max(0,int((b*250+7050)/2)),max(0,int((a*250+7250)/2)):max(0,int((a*250+7500)/2))]
        if not s_.size or (s_==1).mean()<.012:json.dump({'a':[],'t':[]},open(S+f'auta/{a}_{b}.json','w'));continue
        r=run(a,b)
    print('hotovo',w)
