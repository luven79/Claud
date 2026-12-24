# kontrolní arch: výřez ortofota s půdorysem + vypočtená barva
import json,glob,sys,math
from PIL import Image,ImageDraw
import os
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
A=sorted([e for f in glob.glob(S+'strn/?.json') for e in json.load(open(f))],key=lambda e:-e[2])
B=json.load(open(Z+'zlin.json'))['b'];F={f:json.load(open(Z+f'zlin_{f}.json'))['n'] for f in('domy','doplnky','zapad')}
a0,a1=int(sys.argv[1]),int(sys.argv[2]);W,H=150,130;nc=13;L=A[a0:a1];im=Image.new('RGB',(W*nc,H*math.ceil(len(L)/nc)))
C={}
def til(a,b):
    if (a,b) not in C:
        f=S+f'hi/{a}_{b}.jpg';C[a,b]=Image.open(f).convert('RGB').resize((2000,2000)) if os.path.exists(f) else Image.new('RGB',(2000,2000))
    return C[a,b]
for k,(f,i,ar,old,new,lit,sd,x,z,pit) in enumerate(L):
    r=B[i][4][0] if f=='b' else [v/10 for v in F[f][i][0]];hw=max(8,max(max(r[::2])-min(r[::2]),max(r[1::2])-min(r[1::2]))/2+3)
    cx,cz=(max(r[::2])+min(r[::2]))/2,(max(r[1::2])+min(r[1::2]))/2;t=Image.new('RGB',(int(hw*16),int(hw*16)))
    for a in range(math.floor((cx-hw)/250),math.floor((cx+hw)/250)+1):
        for b in range(math.floor((cz-hw)/250),math.floor((cz+hw)/250)+1):t.paste(til(a,b),(round((a*250-cx+hw)*8),round((b*250-cz+hw)*8)))
    d=ImageDraw.Draw(t);P=[((r[j]-cx+hw)*8,(r[j+1]-cz+hw)*8) for j in range(0,len(r),2)];d.line(P+P[:1],fill=(255,255,0),width=max(1,int(hw/12)))
    q=(k%nc*W,k//nc*H);im.paste(t.resize((116,116)),q);dr=ImageDraw.Draw(im);dr.rectangle([q[0]+117,q[1],q[0]+W-3,q[1]+115],fill=tuple(new));dr.text((q[0],q[1]+117),f'{f[0]}{i} {lit} {sd}',fill=(255,255,255))
im.save(S+'m1.png')
