"""Zpevněný povrch (1, 11) na svahu mimo cesty: ve skutečnosti skoro vždy tráva ve stínu. python3 svpov.py [zapis]"""
import json,sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
import autg_f as g
Z='/home/user/Claud/zlin3d/';A=np.array(Image.open(Z+'zlin_povrch.png'));B=np.array(Image.open(Z+'zlin_zapad_povrch.png'));T=np.concatenate([B,A],1)
G=np.load('t5/G0.npy')[:5000,:5625];f=nd.uniform_filter(G,3);dz,dx=np.gradient(f,2.);sl=np.hypot(dx,dz)
C=json.loads(json.loads(open('cst.txt').read()[5:]));K=2;im=Image.new('L',(5625*K,5000*K));d=ImageDraw.Draw(im)
P=lambda l:[((x+7250)/2*K,(z+6800)/2*K) for x,z in zip(l[::2],l[1::2])]
for p in C:
    if p[1]!='rail':d.line(P(p[4]),fill=1,width=max(1,round((p[2]+2.5)/2*K)),joint='curve')
Q=json.load(open(Z+'zlin.json'));S=json.load(open(Z+'zlin_sirky.json'))
for l in S['av']:
    try:d.polygon(P(l if isinstance(l[0],(int,float)) else l[-1]),fill=1)
    except Exception:pass
for q in S['pp']:d.polygon(P(q[1]),fill=1)
for b in Q['b']:
    for r in b[4][:1]:d.polygon(P(r),fill=1)
R=nd.maximum_filter(np.asarray(im).reshape(5000,K,5625,K).max((1,3)),1)>0
M=np.isin(T,(1,11))&(sl>.24)&~R;M=nd.binary_opening(M,np.ones((2,2)));l,n=nd.label(M);a=nd.sum(M,l,range(1,n+1))*4;I=np.flatnonzero(a>=28);I=I[np.argsort(-a[I])]
print('shluků',len(I),'plocha',int(a[I].sum()));cm=nd.center_of_mass(M,l,I+1);L=[(c[1]*2-7250+1,c[0]*2-6800+1,int(a[i])) for i,c in zip(I,cm)]
np.save('svp_l.npy',np.where(np.isin(l,I+1),l,0));json.dump([[int(i+1),*map(float,q)] for i,q in zip(I,L)],open('svp.json','w'));print(L[:12])
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 0;o=Image.new('RGB',(1680,1120));M8=np.isin(l,I+1)
    for k,(x,z,ar) in enumerate(L[n:n+24]):
        t=g.vyr(x,z,24,276).point(lambda v:min(255,int((v/255)**.6*255)));e=ImageDraw.Draw(t);s=276/48;i0=int((x-24+7250)/2);j0=int((z-24+6800)/2)
        for j in range(j0,j0+25):
            for i in range(i0,i0+25):
                if M8[j,i]:X=(i*2-7250-x+24)*s;Y=(j*2-6800-z+24)*s;e.rectangle((X,Y,X+2*s,Y+2*s),outline=(255,0,0))
        e.text((3,3),f'{n+k} {x:.0f},{z:.0f} {ar}',fill=(255,255,0));o.paste(t,(k%6*280,k//6*280))
    o.save('svp.jpg',quality=88)
