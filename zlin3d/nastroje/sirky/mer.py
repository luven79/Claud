"""Pásy ulic s metrovým měřítkem k ručnímu odečtu okrajů: mer.py -> mer_N.jpg (10 pásů), mer_id.json"""
import json,sys,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw
import sirs as s
from sirt import pas
N0=len(json.load(open('/home/user/Claud/zlin3d/zlin.json'))['r'])
def l1(a):
    i,ks=a;o=Image.new('RGB',(1500,len(ks)*184));d=ImageDraw.Draw(o)
    for j,k in enumerate(ks):
        y0=j*184;R,O=pas(k,.5,100);W=int(R.shape[1]*7.3);v=(R/255)**.6;im=Image.fromarray((255*np.clip((v-.18)/.75,0,1)).astype('u1')).resize((W,180));o.paste(im,(34,y0));e=s.C[k][2]/2
        for m in range(-10,11,1):
            y=y0+(m+10)*9;d.line((22 if m%5 else 12,y,34,y),fill=(255,255,255));
            if m%2==0:
                for x in range(150,34+W,250):d.line((x,y,x+(14 if m%5==0 else 7),y),fill=(255,0,255) if m%5==0 else (0,255,255))
        for m in(-10,-5,0,5):d.text((0,y0+(m+10)*9-(5 if m>-10 else 0)),str(m),fill=(255,255,0))
        for t in(-e,e):
            y=y0+(t+10)*9
            for x in range(34,34+W,60):d.line((x,y,x+6,y),fill=(255,230,0))
        d.text((44,y0+1),f'{k} {(s.C[k][3] or "")} {s.C[k][2]:.1f}'.encode('ascii','ignore').decode(),fill=(0,255,0))
    o.save(f'mer_{i}.jpg',quality=85)
if __name__=='__main__':
    from collections import defaultdict as dd
    e=dd(float)
    for q in s.U:
        if q[0]>=2:e[q[2]]+=q[1]*min(q[0],4)
    K=[k for k in s.K if k<N0 and s.dl(s.C[k])>=float(sys.argv[1])];K.sort(key=lambda k:-e[k]);print(len(K));json.dump(K,open('mer_id.json','w'))
    with Pool(4) as P:P.map(l1,[(i//10,K[i:i+10]) for i in range(0,len(K),10)])
