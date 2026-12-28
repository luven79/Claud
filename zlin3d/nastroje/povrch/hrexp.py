"""hrexp.py [zapis] – maska zeleně → zlin_trava.png (RGB bajty: počet, bitmapa dlaždic 352×313, dlaždice 32 m po 0,5 m) a mapy povrchů po 2 m"""
import numpy as np,json,sys,re,cv2,io
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
M=np.load('hrM.npy');R=np.load('hrR5.npy',mmap_mode='r')[::4,::4]>0;B=np.load('hrB.npy')>0;O=np.load('hrOb.npy');N=np.load('hrPn.npy')
H=set(map(int,re.search(r'HRTR=new Set\(\[([\d, ]+)\]',open('r55.html').read()).group(1).split(',')))
G=json.load(open(Z+'zlin.json'))['g']                         # hřiště a pískoviště se do terénu kreslí přes mapu
for n,q_ in enumerate(G):
    cl,r=q_[0],q_[1]
    if n in H or cl not in('pitch','playground'):continue
    cv2.fillPoly(M,[np.round((np.array(q).reshape(-1,2)+[7250,6800])*2*16).astype(np.int32) for q in r],1 if cl=='pitch' else 0,shift=4)
h=M.reshape(5000,4,5625,4);mn,mx=h.min((1,3)),h.max((1,3));E=mn!=mx;E[1:]|=mx[1:]!=mx[:-1];E[:,1:]|=mx[:,1:]!=mx[:,:-1];E&=~R&~B&O
E=np.pad(E,((0,8),(0,7)));n=E[:5008,:5632].reshape(313,16,352,16).sum((1,3));n[-1]=0;n[:,-1]=0
D=n>=5;K=np.argwhere(D);print('dlaždic',len(K))
M2=np.pad(M,((0,32),(0,28)));bits=np.packbits(M2[:20032,:22528].reshape(313,64,352,64).transpose(0,2,1,3)[D],axis=2)   # (n,64,8)
W=768;pad=-len(K)%W;b=np.concatenate([bits,np.zeros((pad,64,8),'u1')]).reshape(-1,W,64,8).transpose(0,2,1,3).reshape(-1,W*8)
hd=np.zeros(3*W*8,'u1');hd[:4]=np.frombuffer(np.uint32(len(K)).tobytes(),'u1');q=np.packbits(D.ravel());hd[4:4+len(q)]=q
a=np.vstack([hd.reshape(3,-1),b]).reshape(-1,W*8//3,3);im=Image.fromarray(a);f=io.BytesIO();im.save(f,'PNG',optimize=True);print(a.shape,len(f.getvalue())/1e6,'MB')
if 'zapis' in sys.argv:
    open(Z+'zlin_trava.png','wb').write(f.getvalue())
    for fn,P in(('zlin_povrch.png',N[:,1875:]),('zlin_zapad_povrch.png',N[:,:1875])):
        o=Image.open('zaloha72/'+fn);n=Image.frombytes('P',o.size,P.astype('u1').tobytes());n.putpalette(o.getpalette());n.save(Z+fn,optimize=True);print(fn,(np.array(Image.open(Z+fn))!=np.array(o)).sum())
