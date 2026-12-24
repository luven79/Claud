# fotka × render: pf.py r42.html "k:odchylka,..." -> pf.png (nahoře výřez panoramatu, dole render)
import json,sys,subprocess,numpy as np
from PIL import Image
P='/tmp/claude-0/s/296628641854/scratchpad/';F=sys.argv[-2];Q=[tuple(map(float,q.split(':'))) for q in sys.argv[-1].split(',')]
Z={r[0]:r for r in json.load(open(P+'foto/zarov.json'))};V=[];n=[]
for q in Q:
    k,da=q[0],q[1];r=Z[int(k)];a=np.radians(r[4]+da);a=(a+np.pi)%(2*np.pi)-np.pi;nm=f'pf{int(k)}_{int(da)%360}';n.append(nm);V.append([nm,round(r[1],1),round(r[2],1),round(-a,3),r[3],.08])
o=subprocess.run(['bash','sv.sh',F,json.dumps(V),'60']+n,cwd=P,capture_output=True,text=True).stdout;print(o[-600:])
R=Image.open(P+'x.png');print(R.size)
ims=[]
for q,nm in zip(Q,n):
    im=np.asarray(Image.open(P+f'foto/p/{int(q[0]):03d}.jpg').convert('RGB'));H,W=im.shape[:2]
    w,h=1100,int(1100*431/946);f=h/2/np.tan(np.radians(30));X,Y=np.meshgrid(np.arange(w)-w/2,h/2-np.arange(h));pt=.08
    fy=Y*np.cos(pt)+f*np.sin(pt);fz=f*np.cos(pt)-Y*np.sin(pt);az=np.degrees(np.arctan2(X,fz))+q[1];el=np.degrees(np.arctan2(fy,np.hypot(X,fz)))
    p=im[np.clip(((90-el)/180*H).astype(int),0,H-1),(((az+180)%360)/360*W).astype(int)%W];ims.append(Image.fromarray(p))
for a,nm in zip(ims,n):a.save(P+nm+'_f.png')
o=Image.new('RGB',(1100*2,(ims[0].height+4)*len(n)))
import glob,os
for j,(a,nm) in enumerate(zip(ims,n)):
    o.paste(a,(0,j*(a.height+4)))
    g=[x for x in glob.glob(P+nm+'.*g')]
    if g:b=Image.open(g[0]).convert('RGB');b=b.resize((1096,int(1096*b.height/b.width)));o.paste(b,(1104,j*(a.height+4)))
o.save(P+'pf.png');print(o.size)
