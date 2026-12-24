# narovnaná průčelí: z panoramatu v plném rozlišení, 40 px/m, od 1 m pod terénem po 10 m
import json,numpy as np,subprocess,os,sys
from PIL import Image,ImageDraw
import concurrent.futures as F
P='/tmp/claude-0/s/296628641854/scratchpad/'
Z={r[0]:r for r in json.load(open(P+'foto/zarov.json'))};L={l[0]:l for l in json.load(open(P+'foto/seznam.json'))};S={x['id']:x for x in json.load(open(P+'foto/vse.json'))}
W=json.load(open(P+'foto/pruceli.json'));os.makedirs(P+'foto/hd',exist_ok=True);os.makedirs(P+'foto/w',exist_ok=True)
G=np.load(P+'dmr2.npy',mmap_mode='r')
def gy(x,z):
    try:v=G[int((z+6800)/2),int((x+3500)/2)];return float(v)-224.44
    except Exception:return None
def get(k):
    o=P+f'foto/hd/{k:03d}.jpg'
    if not os.path.exists(o) or os.path.getsize(o)<1e5:subprocess.run(['curl','-sL','-m','60','-o',o,S[L[k][5]]['assets']['hd']['href']])
    return k
def rect(k,a,b,y0,y1,px=40,ex=.6):
    im=np.asarray(Image.open(P+f'foto/hd/{k:03d}.jpg').convert('RGB'));H,Wd=im.shape[:2];r=Z[k];a=np.array(a);b=np.array(b);Lg=np.hypot(*(b-a));t=(b-a)/Lg
    s=np.arange(-ex,Lg+ex,1/px);y=np.arange(y1,y0,-1/px);cy=gy(r[1],r[2])+r[3]
    X=a[0]+t[0]*s-r[1];Zz=a[1]+t[1]*s-r[2];az=np.degrees(np.arctan2(X,-Zz));d=np.hypot(X,Zz)
    u=(((az-r[4]+180)%360)/360*Wd)[None,:].repeat(len(y),0);v=(90-np.degrees(np.arctan2(y[:,None]-cy,d[None,:])))/180*H
    return im[np.clip(v.astype(int),0,H-1),np.clip(u.astype(int),0,Wd-1)]
if __name__=='__main__':
    ks=sorted({w[2] for w in W})
    with F.ThreadPoolExecutor(6) as ex:list(ex.map(get,ks))
    n=0
    for w in W:
        i,j,k,a,b,nn,d,Lg=w[:8];m=[(a[0]+b[0])/2,(a[1]+b[1])/2];g=gy(m[0]+nn[0]*1.5,m[1]+nn[1]*1.5)
        # pohled zvenku: a vlevo
        t=np.array(b)-np.array(a)
        if nn[0]*-t[1]+nn[1]*t[0]<0:a,b=b,a
        q=rect(k,a,b,g-1,g+10);Image.fromarray(q).save(P+f'foto/w/{i}_{j}.jpg',quality=88);n+=1
    print(n,'stěn')
