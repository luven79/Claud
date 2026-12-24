# asfalt × tráva ve stínu: učení na silnicích a na trávnících z mapy
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';R='/home/user/Claud/zlin3d/';D=json.load(open(R+'zlin.json'));C=json.load(open(S+'cesty.json'));B=[b[4][0] for b in D['b']]
XA=[];XB=[]
for i,j in((2,4),(2,5),(3,5),(1,5),(3,4),(1,6),(4,4),(2,3)):
    O=np.asarray(Image.open(S+f'ort/{i}_{j}.jpg').convert('RGB')).astype('f4');x0,z0=-3500+i*1250,-6800+j*1250;o=nd.uniform_filter(O,(5,5,1));s=o.sum(2);v=nd.uniform_filter(O.sum(2)**2,5)-nd.uniform_filter(O.sum(2),5)**2;v=np.sqrt(np.maximum(v,0))
    def ras(f):
        im=Image.new('L',(2500,2500));d=ImageDraw.Draw(im);f(d,lambda r:[((r[k]-x0)*2,(r[k+1]-z0)*2) for k in range(0,len(r),2)]);return np.asarray(im)>0
    rd=ras(lambda d,p:[d.line(p(c[3]),fill=1,width=max(1,int(c[1]*1.1))) for c in C if c[0] in('residential','tertiary','primary','service')])
    gr=ras(lambda d,p:[d.polygon(p(g[1][0]),fill=1) for g in D['g'] if g[0] in('grass','village_green')])&~ras(lambda d,p:[d.line(p(c[3]),fill=1,width=int(c[1]*2+5)) for c in C])
    bl=nd.binary_dilation(ras(lambda d,p:[d.polygon(p(b),fill=1) for b in B]),iterations=6);gr=nd.binary_erosion(gr,iterations=4)
    F=np.stack([(o[...,1]-o[...,2])/s,(o[...,1]-o[...,0])/s,(o[...,0]-o[...,2])/s,s/170,v/s],-1);dk=s<170
    for m,X in((rd&dk&~bl,XA),(gr&dk&~bl,XB)):
        q=F[m];X.append(q[np.random.default_rng(0).choice(len(q),min(len(q),20000),replace=False)])
A=np.concatenate(XA);B2=np.concatenate(XB);print(len(A),len(B2));
for k,n in enumerate(('g-b','g-r','r-b','s','v')):print(n,np.percentile(A[:,k],[10,50,90]).round(3),np.percentile(B2[:,k],[10,50,90]).round(3))
X=np.concatenate([A,B2]);y=np.r_[np.zeros(len(A)),np.ones(len(B2))];mu,sd=X.mean(0),X.std(0);Z=(X-mu)/sd;Z=np.c_[Z,Z**2,np.ones(len(Z))];w=np.zeros(Z.shape[1]);wt=np.where(y>0,len(y)/len(B2)/2,len(y)/len(A)/2)
for _ in range(25):
    p=1/(1+np.exp(-Z@w));H=(Z*(wt*p*(1-p))[:,None]).T@Z+np.eye(len(w));w+=np.linalg.solve(H,Z.T@(wt*(y-p))-w)
p=1/(1+np.exp(-Z@w));print('tráva správně',(p[y>0]>.5).mean().round(3),'asfalt správně',(p[y==0]<.5).mean().round(3),'jisté',((p>.75)|(p<.25)).mean().round(3));json.dump([mu.tolist(),sd.tolist(),w.tolist()],open(S+'stmu.json','w'))
