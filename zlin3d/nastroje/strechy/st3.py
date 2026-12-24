import json,numpy as np,sys
src=open('strev.py').read().split("bad=[]")[0];exec(src)
G=np.load('dmr2.npy')-224.4413;Rm={i:(top,med,A) for i,top,med,A in R}
from PIL import Image as I2,ImageDraw as ID
def meas(i):
    r=P[i];xs,zs=r[::2],r[1::2];x0,z0=int(min(xs))-1,int(min(zs))-1;w,h=int(max(xs))-x0+2,int(max(zs))-z0+2
    im=I2.new('1',(w,h));ID.Draw(im).polygon([(x-x0,z-z0) for x,z in zip(xs,zs)],fill=1);v=[];g=[]
    for b,a in zip(*np.nonzero(np.array(im))):
        d=dsm(a+x0,b+z0)
        if d is not None:v.append(d[(b+z0+6800)%1250,(a+x0+3500)%1250]);g.append(G[(b+z0+6800)//2,(a+x0+3500)//2])
    if not v:return [0,0,0,0,0]
    return [round(float(q),1) for q in (np.percentile(v,10),np.percentile(v,50),np.percentile(v,88),np.percentile(v,98),np.median(g))]
if __name__=='__main__':
    print('i  model top/med | laser p10 p50 p88 p98 | terén | styl')
    for i in map(int,sys.argv[1].split(',')):
        b=D[i] if i<len(D) else None;print(i,Rm[i],meas(i),K[i],b and (b[0],b[3],b[5:]))
