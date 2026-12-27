"""Zbylé zelené skvrny ve stínu domu, obklopené asfaltem a stěnou domu -> stinb.npy"""
import json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from chst0 import dsm
Z='/home/user/Claud/zlin3d/';F=np.concatenate([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))],1)
D=json.load(open(Z+'zlin.json'));rg=lambda f:[[v/10 for v in o[0]] for o in json.load(open(Z+f+'.json'))['n']]
im=Image.new('L',(5625,5000));d=ImageDraw.Draw(im)
for b in [b[4][0] for b in D['b']]+rg('zlin_domy')+rg('zlin_doplnky')+rg('zlin_zapad'):
    if len(b)>5:d.polygon([((x+7250)/2,(z+6800)/2) for x,z in zip(b[::2],b[1::2])],fill=1)
rd=Image.new('L',(5625,5000));d=ImageDraw.Draw(rd)
for p in json.loads(json.loads(open('cst.txt').read()[5:])):
    if p[1] in('residential','tertiary','secondary','primary','unclassified','service'):q=np.array(p[4],'f8').reshape(-1,2);d.line([((x+7250)/2,(z+6800)/2) for x,z in q],fill=1,width=max(1,round(p[2]/2)))
B=np.asarray(im)>0;R=np.asarray(rd)>0;q=np.load('stinz.npz');gr=(F>=4)&(F<=10)&~B;m=gr&(q['s']<215)&(q['p']<.62);m=nd.binary_opening(m,np.ones((1,2)))|nd.binary_opening(m,np.ones((2,1)))
y,x=np.nonzero(m&nd.binary_dilation(F==11,iterations=12));m[:]=False;X=x*2-7249.;Y=y*2-6799.;G=np.asarray(np.load('t5/G0.npy',mmap_mode='r'));o=np.lexsort((X//250,Y//250));h=np.empty(len(X));h[o]=dsm(X[o],Y[o]);h-=nd.map_coordinates(G,[(Y+6800)/2-.5,(X+7250)/2-.5],order=1);k=(h<.8)|(q['p'][y,x]<.12);m[y[k],x[k]]=True
L,n=nd.label(m);sl=nd.find_objects(L);out=np.zeros_like(m);W=B|R|(F==11);c=0
for i,s in enumerate(sl):
    s=tuple(slice(max(0,a.start-1),a.stop+1) for a in s);w=L[s]==i+1;a=w.sum()
    if a<2 or a>200:continue
    ob=nd.binary_dilation(w)&~w
    if W[s][ob].mean()>.62 and (F[s]==11)[ob].mean()>.15:out[s]|=w;c+=1
np.save('stinb.npy',out);np.save('stinm2.npy',np.load('stinm.npy'));print('skvrn',c,'m2',int(out.sum()*4))
