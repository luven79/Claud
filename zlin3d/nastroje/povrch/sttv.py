"""sttv.py out od pocet [min r] – výřezy sporných ploch: zesvětlený snímek | maska (zelená tráva) s obrysem"""
import sys
a_=sys.argv;sys.argv=['x']
exec(open('hra78.py').read().split("def rozhod")[0])
L=sorted([o for o in json.load(open('stt/vse.json')) if o[0]==0],key=lambda o:-o[3])[int(a_[2]):int(a_[2])+int(a_[3])]
hr=np.load(a_[4] if len(a_)>4 else 'hrM.npy',mmap_mode='r');R=[]
for n,(q,X,Y,ar,l,v) in enumerate(L):
    r=max(16,min(40,int(ar**.5*1.3)));i,j=int(X//250),int(Y//250);C,ok,x,z=dlaz(i,j,90);c=int((X-i*250)*2+90),int((Y-j*250)*2+90);s=np.s_[max(0,c[1]-2*r):c[1]+2*r,max(0,c[0]-2*r):c[0]+2*r]
    I=np.clip(255*(C[s]/255)**.5,0,255).astype('u1');xs,zs=x[s],z[s];m=np.asarray(hr[np.clip(((zs[:,0]+6800)*2).astype(int),0,19999)][:,np.clip(((xs[0]+7250)*2).astype(int),0,22499)])
    D=I.copy();D[m>0]=(D[m>0]*.55+np.array([0,110,0])*.45).astype('u1');f=lambda A:cv2.resize(A,(300,300));o=np.hstack([f(I),f(D)]);cv2.putText(o,f'{int(a_[2])+n}: {X:.0f},{Y:.0f} {ar}m2 {l}',(4,14),0,.45,(255,255,0),1);R.append(o)
while len(R)%3:R.append(R[-1]*0)
Image.fromarray(np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)])).save(a_[1],quality=86)
