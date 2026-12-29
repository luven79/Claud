"""lupa.py out pul x,z … – silná zvětšenina s metrovou sítí (popisky v metrech modelu)"""
import sys,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
o,h=sys.argv[1],float(sys.argv[2]);P=[tuple(map(float,a.split(','))) for a in sys.argv[3:]];S=640;k=S/(2*h);R=[]
for n,(x,z) in enumerate(P):
    g=(np.arange(S)+.5)/k-h;X,Z=np.meshgrid(x+g,z+g);c=np.nan_to_num(M.smp(X,Z));A=np.clip(255*(c/255)**.55,0,255);lo,hi=np.percentile(A,1),np.percentile(A,99.7);A=np.clip((A-lo)/(hi-lo)*245,0,255).astype('u1');I=Image.fromarray(A);J=I.copy();d=ImageDraw.Draw(J);st=1 if h<=8 else 2 if h<=14 else 5
    for v in np.arange(np.ceil((x-h)/st)*st,x+h,st):q=(v-x+h)*k;d.line([(q,0),(q,S)],fill=(255,0,0));d.text((q+1,1),f'{v:.0f}',fill=(255,255,0))
    for v in np.arange(np.ceil((z-h)/st)*st,z+h,st):q=(v-z+h)*k;d.line([(0,q),(S,q)],fill=(255,0,0));d.text((1,q+1),f'{v:.0f}',fill=(255,255,0))
    I=Image.blend(I,J,.35);ImageDraw.Draw(I).text((300,16),str(n),fill=(0,255,255));R.append(np.pad(np.array(I),((0,3),(0,3),(0,0))))
w=min(3,len(R))
while len(R)%w:R.append(np.zeros_like(R[0]))
Image.fromarray(np.vstack([np.hstack(R[q:q+w]) for q in range(0,len(R),w)])).save(o,quality=88)
