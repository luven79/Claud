import json,numpy as np,osy73m as M
from PIL import Image,ImageDraw
M.init();L=json.load(open('autz84.json'));Q=[1,11,14,19,30,33,38,45,50,51,52,54,56,58,60,64,66,73,75,79,80,81,82,98,100,101,102,103,112,119,122,124,130,132,133,135,146,148,149,152,153,159,168,170,174,178,179,180,183,186,187,193,195,202,205,209,214,215,217,220,224,225,226,236,246,257,259,268]
Q+=[q for q,l in enumerate(L) if l[0] in(24421,25025) and q not in Q]
S=180;N=10;o=Image.new('RGB',(N*(S+3),7*(S+3)))
for n,q in enumerate(Q):
    k,x,z,a,g=L[q];s=.075;u=(np.arange(S)-S/2+.5)*s;X,Z=np.meshgrid(x+u,z+u);c=np.clip(255*(np.nan_to_num(np.asarray(M.smp(X,Z),float))/255)**.5,0,255).astype('u1');im=Image.fromarray(c);d=ImageDraw.Draw(im);d.rectangle((0,0,26,11),fill=0);d.text((2,0),str(q),fill=(255,255,0));o.paste(im,(n%N*(S+3),n//N*(S+3)))
o.save('am84.jpg',quality=88);print(len(Q),[(q,L[q][0]) for q in Q if L[q][0] in(24421,25025)])
