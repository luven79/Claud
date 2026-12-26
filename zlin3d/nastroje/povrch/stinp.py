# stinp.py [zapis] : zpevněné plochy ve stínu, vedené v mapě povrchů jako tráva (podrobné ortofoto: stín asfaltu je modrý, stín trávy zelený)
import json,sys,re,os,numpy as np
from PIL import Image,ImageFile
from multiprocessing import Pool
from scipy import ndimage as nd
ImageFile.LOAD_TRUNCATED_IMAGES=True
Z='/home/user/Claud/zlin3d/'
def bl(f):
    a,b=map(int,re.findall(r'-?\d+',f)[:2])
    try:t=np.asarray(Image.open('hi/'+f).convert('RGB').resize((2000,2000))).astype('f4')
    except Exception:return None
    s=t.sum(2);g=(2*t[...,1]-t[...,0]-t[...,2])/(s+1);q=t[...,2]-t[...,1];m=lambda v:v.reshape(125,16,125,16).mean((1,3)).astype('f4')
    return a,b,m((g>.04).astype('f4')),m(s),m(((q>0)&(g<.02)).astype('f4'))
if __name__=='__main__':
    if not os.path.exists('stinp.npz'):
        G=np.full((5000,5625),np.nan,'f4');S=G.copy();B=G.copy()
        with Pool(4) as p:
            for r in p.imap_unordered(bl,[f for f in os.listdir('hi') if re.match(r'-?\d+_-?\d+\.jpg$',f)],8):
                if r is None:continue
                a,b,g,s,q=r;i=(b*250+6800)//2;j=(a*250+7250)//2;i1,j1=max(i,0),max(j,0);i2,j2=min(i+125,5000),min(j+125,5625)
                if i2<=i1 or j2<=j1:continue
                for M,v in((G,g),(S,s),(B,q)):M[i1:i2,j1:j2]=v[i1-i:i2-i,j1-j:j2-j]
        np.savez('stinp.npz',G=G,S=S,B=B)
    d=np.load('stinp.npz');G,S,B=d['G'],d['S'],d['B'];P=np.concatenate([np.asarray(Image.open(Z+'zlin_zapad_povrch.png')),np.asarray(Image.open(Z+'zlin_povrch.png'))],1)
    print('pokryto',np.isfinite(G).mean().round(2),'třídy',dict(zip(*[q.tolist() for q in np.unique(P,return_counts=True)])))
    zl=(P>=4)&(P<=9)&np.isfinite(G);st=(S<260);k=zl&(G<.12)&(B>.6)&(S>70)
    print('zelené buňky',zl.sum(),'kandidáti',k.sum(),'z toho ve stínu',(k&st).sum())
    zp=np.isin(P,[1,3]);dz=nd.distance_transform_edt(~zp)
    for a,b in((0,1.5),(1.5,3),(3,6),(6,12),(12,30),(30,999)):m=zl&(dz>a)&(dz<=b);print('od zpevněné',a*2,b*2,'m: podíl kandidátů',round(float(k[m].mean()),3),int(k[m].sum()))
    np.save('stinp_k.npy',k)
