import json,re,numpy as np
from PIL import Image,ImageDraw
import osy73m as M;M.init()
s=open('t.hri79').read();i=s.index('[[');L=json.loads(s[i:s.rindex(']]')+2].replace('\\"','"'));json.dump(L,open('hri79.json','w'))
N=[q for q in L if q[1]!='tennis' and q[4][0][0]>-7250];print(len(L),len(N));O=[]
for q in N:
    P=np.array(q[4]);c=P.mean(0);h=np.abs(P-c).max()+4;n=230;g=(np.arange(n)+.5)/n*2*h-h;X,Z=np.meshgrid(c[0]+g,c[1]+g);C=np.nan_to_num(M.smp(X,Z)).astype(float)
    A=255*(np.clip(C,0,255)/255)**.6;I=Image.fromarray(A.astype('u1'));d=ImageDraw.Draw(I);p=[tuple((v-c+h)/(2*h)*n) for v in P]
    for k in range(4):
        a,b=np.array(p[k]),np.array(p[(k+1)%4]);d.line([tuple(a),tuple(a+(b-a)*.12)],fill=(255,0,0));d.line([tuple(b),tuple(b+(a-b)*.12)],fill=(255,0,0))
    d.rectangle((0,0,130,11),fill=(0,0,0));d.text((2,0),f'{q[0]} {q[1][:6]} {q[2][:5]} {q[5]:.0f}x{q[6]:.0f}',fill=(255,255,0));O.append(np.pad(np.array(I),((0,2),(0,2),(0,0))))
w=8;print(len(O))
for k in range(0,len(O),64):
    o=O[k:k+64]
    while len(o)%w:o.append(np.zeros_like(o[0]))
    Image.fromarray(np.vstack([np.hstack(o[j:j+w]) for j in range(0,len(o),w)])).save(f'hrk{k//64}.jpg',quality=88)
