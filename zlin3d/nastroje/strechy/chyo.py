import json,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
O=json.load(open('chyu.json'));W={11266,1389,11797,1027,8109,7625,1163,1304,6706,3584,253,7620,7618,12685,7814,864,276,1122,1419,314};T=[];n=330
for s,i,pa,a,h,sd,r in O:
    if i not in W:continue
    q=np.array(r).reshape(-1,2);c=(q.min(0)+q.max(0))/2;R=np.abs(q-c).max()+6;g=(np.arange(n)+.5)/n*2*R-R;X,Z=np.meshgrid(c[0]+g,c[1]+g);C=np.nan_to_num(M.smp(X,Z)).astype(float);I=Image.fromarray((255*(np.clip(C,0,255)/255)**.55).astype('u1'));d=ImageDraw.Draw(I);p=[tuple(v) for v in (q-c+R)/(2*R)*n];d.line(p+p[:1],fill=(255,0,0));d.rectangle((0,0,210,11),fill=(0,0,0));d.text((1,0),f'{s}{i} {c[0]:.0f},{c[1]:.0f} h{h} a{a:.0f} R{R:.0f}',fill=(255,255,0));T.append(np.pad(np.array(I),((0,2),(0,2),(0,0))))
w=5
while len(T)%w:T.append(np.zeros_like(T[0]))
Image.fromarray(np.vstack([np.hstack(T[j:j+w]) for j in range(0,len(T),w)])).save('chyo.jpg',quality=88)
