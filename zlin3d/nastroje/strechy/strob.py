"""Přehled budov: ortofoto | laser | model (výška nad terénem) | rozdíl. python3 strob.py vystup.png id id …"""
import sys,json,pickle,os,numpy as np
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load(S+'t5/G0.npy')
F=os.environ.get('STRV','strv4_55')
if not os.path.exists(S+F+'.pkl'):
    j=json.loads(open(S+F+'.txt').read()[5:]);j=json.loads(j) if isinstance(j,str) else j;pickle.dump({r[0]:(r[1],np.array(r[2],'i4').reshape(-1,3)) for r in j[1]},open(S+F+'.pkl','wb'))
M=pickle.load(open(S+F+'.pkl','rb'));A={o[0]:o for o in json.load(open(S+'vys55.json'))}
exec(open(S+'stin.py').read().split("M=json.load")[0])
def crop(x,z,H,px):
    im=Image.new('RGB',(px,px));a,b=int((x-H)//250),int((z-H)//250)
    for u in range(int(H*2//250)+2):
        for v in range(int(H*2//250)+2):
            t=tile(a+u,b+v)
            if t is None:continue
            bx=tuple(int(q*8) for q in(x-H-(a+u)*250,z-H-(b+v)*250,x+H-(a+u)*250,z+H-(b+v)*250));im.paste(Image.fromarray(t).crop(bx).resize((px,px)),(0,0),Image.new('L',(2000,2000),255).crop(bx).resize((px,px)))
    return im
PAL=np.array([[30,30,60],[40,60,160],[30,140,200],[40,190,120],[150,210,60],[240,220,50],[245,150,40],[220,60,40],[150,20,80],[250,250,250]],float)
def col(h,hm):
    t=np.clip(h/hm,0,1)*(len(PAL)-1.001);k=t.astype(int);return (PAL[k]+(PAL[k+1]-PAL[k])*(t-k)[...,None]).astype('u1')
ids=[int(v) for v in sys.argv[2:]];PX=230;W=Image.new('RGB',(2*(4*PX+8),(len(ids)+1)//2*(PX+14)))
for n,i in enumerate(ids):
    st,a=M[i];x0,z0=a[:,0].min(),a[:,1].min();x1,z1=a[:,0].max()+1,a[:,1].max()+1;x=(x0+x1)/2;z=(z0+z1)/2;H=int(max(x1-x0,z1-z0)/2+5);X,Z=np.meshgrid(np.arange(int(x)-H,int(x)+H),np.arange(int(z)-H,int(z)+H))
    g=G0[np.clip(((Z+6800)//2),0,G0.shape[0]-1),np.clip(((X+7250)//2),0,G0.shape[1]-1)];gm=np.median(g[H-5:H+5,H-5:H+5]);v=np.asarray(dsm(X+.5,Z+.5),float)-gm;m=np.full(X.shape,np.nan);m[a[:,1]-Z[0,0],a[:,0]-X[0,0]]=a[:,2]/10-gm
    hm=max(6,np.nanpercentile(np.where(np.isnan(m),np.nan,v),98),np.nanpercentile(m,98))*1.05;d=m-v;dc=np.zeros(m.shape+(3,),'u1')+90;ok=np.isfinite(d);t=np.clip(d/4,-1,1);dc[ok]=np.stack([255*np.clip(1+t,0,1),255*(1-abs(t)),255*np.clip(1-t,0,1)],-1)[ok]
    P=[crop(int(x),int(z),H,PX),Image.fromarray(col(np.nan_to_num(v),hm)).resize((PX,PX),0),Image.fromarray(np.where(np.isnan(m)[...,None],60,col(np.nan_to_num(m),hm)).astype('u1')).resize((PX,PX),0),Image.fromarray(dc).resize((PX,PX),0)]
    ox=(n%2)*(4*PX+8);oy=n//2*(PX+14);dr=ImageDraw.Draw(W)
    for k,q in enumerate(P):W.paste(q,(ox+k*PX,oy+14))
    o=A.get(i,[0]*11);dr.text((ox+2,oy+1),f'{i} {st} {int(x)},{int(z)} {o[2]}m2 posun {o[3]} laser {o[7]} model {o[8]} (max {hm:.0f})',fill=(255,255,255))
W.save(sys.argv[1])
