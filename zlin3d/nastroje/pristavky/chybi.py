import numpy as np,json,os
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/';Z='/home/user/Claud/zlin3d/'
G=np.load(S+'dmr2.npy')-224.4413
D=json.load(open(Z+'zlin.json'))['b'];n=[o for f in('domy','zapad','doplnky') for o in json.load(open(Z+'zlin_'+f+'.json'))['n']]
ST=json.load(open(S+'strev.json'));vid={b[1] for b in ST}
im=Image.new('L',(7500,10000));dr=ImageDraw.Draw(im)
for i,b in enumerate(D+[[0,0,'',None,[[v/10 for v in o[0]]]] for o in n]):
    r=b[4][0];dr.polygon([(r[k]+3500,r[k+1]+6800) for k in range(0,len(r),2)],fill=1,outline=1)
B=nd.binary_dilation(np.asarray(im)>0,iterations=2)
L=np.array(Image.open(Z+'zlin_lesy.png'))>0
out=[]
for i in range(6):
    for j in range(8):
        d=np.load(S+f'dsm/{i}_{j}.npy')/100.;g=np.repeat(np.repeat(G[j*625:(j+1)*625,i*625:(i+1)*625],2,0),2,1);h=d-g
        o=np.asarray(Image.open(S+f'ort/{i}_{j}.jpg').convert('RGB').resize((1250,1250),Image.BOX)).astype(int);gr=2*o[...,1]-o[...,0]-o[...,2]
        gm=nd.uniform_filter(gr.astype('f4'),3)
        m=(h>2.6)&(h<60)&~B[j*1250:(j+1)*1250,i*1250:(i+1)*1250]&~np.repeat(np.repeat(L[j*125:(j+1)*125,i*125:(i+1)*125],10,0),10,1)
        # rovný povrch (střecha, ne koruna) a nezelený
        rough=nd.generic_gradient_magnitude(h.astype('f4'),nd.sobel)/8;fl=nd.uniform_filter((rough<.35).astype('f4'),3)>.6
        m&=fl&(gm<9);m=nd.binary_opening(m,iterations=1);l,c=nd.label(m)
        for q,sl in enumerate(nd.find_objects(l)):
            a=(l[sl]==q+1).sum()
            if a<18:continue
            zz,xx=np.nonzero(l[sl]==q+1);hh=np.median(h[sl][l[sl]==q+1])
            out.append((int(a),round(float(xx.mean()+sl[1].start+i*1250-3500),1),round(float(zz.mean()+sl[0].start+j*1250-6800),1),round(float(hh),1)))
out.sort(reverse=True);json.dump(out,open(S+'chybi.json','w'));print(len(out),out[:60])
