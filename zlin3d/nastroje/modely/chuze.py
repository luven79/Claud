"""chuze.py – matice kostí chůze (24 snímků) a postoje (25.) pro každou postavu; výstup zlin_lide.bin + atlasy webp"""
import json,struct,numpy as np,sys
from scipy.interpolate import CubicSpline
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/modely/';M=json.load(open(S+'meta.json'));G=open(S+'geo.bin','rb').read();NF=24
KO=['hips','spine','chest','neck','head','armL','foreL','handL','armR','foreR','handR','legL','shinL','footL','toeL','legR','shinR','footR','toeR'];ROD=[-1,0,1,2,3,2,5,6,2,8,9,0,11,12,13,0,15,16,17];IX={k:i for i,k in enumerate(KO)}
def kr(p):p=np.array(p,float);return CubicSpline(p[:,0]/100,p[:,1],bc_type='periodic')
KYC=kr([(0,27),(12,22),(30,4),(50,-11),(60,-3),(75,22),(88,30),(100,27)]);KOL=kr([(0,6),(13,17),(27,9),(40,6),(52,20),(63,46),(72,60),(84,34),(95,5),(100,6)]);KOT=kr([(0,1),(7,-5),(25,5),(45,10),(55,-2),(63,-16),(75,-2),(90,1),(100,1)]);PRS=kr([(0,8),(8,0),(35,0),(50,18),(60,26),(72,4),(88,6),(100,8)])
def rx(a):a=np.radians(a);c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):a=np.radians(a);c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):a=np.radians(a);c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def zar(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
DT=np.dtype([('p','<i2',3),('d','<i2'),('n','i1',4),('t','i1',4),('u','<u2',2),('b','u1',4),('w','u1',4)]);o=0;VY=[]
for m in M:
    J=np.array(m['J']);g=[]
    for nv,ni in m['v']:
        v=np.frombuffer(G,DT,nv,o);o+=nv*28;i=np.frombuffer(G,'<u2',ni,o);o+=ni*2+(2 if ni*2%4 else 0);g.append((v,i))
    v=g[0][0];P=v['p']/8000.;W=np.zeros((len(v),19));np.add.at(W,(np.arange(len(v))[:,None],v['b']),v['w']/255.);f=m['f'];Al={}
    for s,sg in(('L',1),('R',-1)):
        Al['arm'+s]=zar(J[IX['fore'+s]]-J[IX['arm'+s]],np.array([sg*(.10 if f else .15),-1,.03]));q=Al['arm'+s]@(J[IX['hand'+s]]-J[IX['fore'+s]]);Al['fore'+s]=zar(q,np.array([sg*.03,-1,.10]))
        L=J[IX['foot'+s]]-J[IX['leg'+s]];d=.055 if f else .075;Al['leg'+s]=zar(L,np.array([sg*d-J[IX['leg'+s]][0],L[1],L[2]*.3]))
    AF=[]
    for fr in range(NF+1):
        t=fr/NF;st=fr==NF;R=[np.eye(3)]*19
        kp=0 if st else 1;R[0]=ry(-5*np.cos(2*np.pi*t)*kp)@rz((2.5 if f else 1.6)*np.sin(2*np.pi*t)*kp);R[1]=ry(4*np.cos(2*np.pi*t)*kp)@rx(1.5);R[2]=ry(6*np.cos(2*np.pi*t)*kp);R[4]=ry(-5*np.cos(2*np.pi*t)*kp)@rx(-2)
        X=[None]*19;B=[None]*19
        for b in range(19):
            k=KO[b];s=k[-1];u=(t+(0 if s=='R' else .5))%1
            A=np.eye(3)
            if k[:3]=='arm':
                th=(-17*np.cos(2*np.pi*u)+3)*kp*(.95 if f else 1);r=rx(-th)@Al[k]
            elif k[:4]=='fore':
                a=Al['arm'+s];r=a.T@rx(-(14+10*max(0,-np.cos(2*np.pi*u))*kp))@Al[k]@a
            elif k[:3]=='leg':r=rx(-float(KYC(u))*.92 if not st else 0)@Al[k]
            elif k[:4]=='shin':a=Al['leg'+s];r=a.T@rx(float(KOL(u)) if not st else 2)@a
            elif k[:4]=='foot':a=Al['leg'+s];r=a.T@rx(-float(KOT(u)) if not st else -2)@a@ry((-4 if s=='R' else 4))
            elif k[:3]=='toe':a=Al['leg'+s];r=rx(-float(PRS(u)) if not st else 0)
            else:r=R[b]
            T=np.eye(4);T[:3,:3]=r;T[:3,3]=J[b]-r@J[b];X[b]=T if ROD[b]<0 else X[ROD[b]]@T
        AF.append(np.array(X))
    AF=np.array(AF);Q=np.c_[P,np.ones(len(P))];ls=np.flatnonzero(W[:,[13,14,17,18]].sum(1)>.6)[::3];mn=np.array([np.einsum('vb,bij,vj->vi',W[ls],a,Q[ls])[:,1].min() for a in AF])
    # výška boků: nejnižší bod boty na zemi, vyhlazeno
    y=mn[:NF];F=np.fft.rfft(y);F[5:]=0;y=np.fft.irfft(F,NF);AF[:NF,:,1,3]-=(y+.004)[:,None];AF[NF,:,1,3]-=mn[NF]
    an=J[IX['footR']];zz=np.array([(a[IX['footR']]@np.r_[an,1])[2] for a in AF[:NF]]);dz=-(np.roll(zz,-1)-zz)*NF;sl=float(np.mean(dz[2:12]));m['krok']=round(sl,3);print(m['f'],'dvojkrok',round(sl,2),'m, pokles',np.ptp(mn[:NF]).round(3));VY.append((g,AF[:,:,:3,:].astype('<f4')))
if __name__=='__main__':
    b=b'';H=[]
    for m,(g,A) in zip(M,VY):
        e=dict(k=m['krok'],f=m['f'],v=[])
        for v,i in g:
            q=np.zeros(len(v),dtype=[('p','<i2',3),('d','<i2'),('n','i1',4),('u','<u2',2),('b','u1',4),('w','u1',4)])
            for k_ in q.dtype.names:q[k_]=v[k_]
            v=q;e['v'].append([len(b),len(v),len(b)+len(v)*24,len(i)]);b+=v.tobytes()+i.tobytes()+(b'\0\0' if len(i)*2%4 else b'')
        e['a']=len(b);b+=A.tobytes();H.append(e)
    h=json.dumps(dict(nf=NF,nb=19,p=H),separators=(',',':')).encode();h+=b' '*(-len(h)%4);open(S+'zlin_lide.bin','wb').write(b'LIDE'+struct.pack('<I',len(h))+h+b)
    a=Image.open(S+'atlas.png');n=Image.open(S+'natlas.png');a.save(S+'zlin_lide.webp',quality=82,method=6);q=np.asarray(n.resize((1024,1536),Image.LANCZOS)).astype(float)/127.5-1;q[...,:2]*=1.6;q/=np.linalg.norm(q,axis=2,keepdims=True)+1e-6;n=Image.fromarray(np.clip((q+1)*127.5,0,255).astype('u1'));n.save(S+'zlin_lide_n.webp',quality=90,method=6);a.convert('RGB').resize((1024,1536)).save(S+'at.jpg')
    import os;print({f:os.path.getsize(S+f) for f in('zlin_lide.bin','zlin_lide.webp','zlin_lide_n.webp')})
