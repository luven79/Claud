import json,sys,numpy as np,sraf as S
from PIL import Image,ImageDraw
P=[(-1139.5,409),(-7168.3,2388.2),(-7158.8,2384.7),(-549.8,606),(-550.3,622),(-570.5,627.3),(-206,415.5),(-202,429.6),(-198.3,438.4),(230.5,483),(568,-645.3),(479,-593),(-848,-852),(-871,-850.8),(1587,-2487),(1590,-2482.5),(1593,-2468.7),(1598,-2465),(-995.5,-226),(-999,-227.5),(-381,174.5),(962.3,-602.5),(-355.5,105),(-70,748),(266,-428),(-766.5,-247),(-766,-243.5),(3620,413.5),(3627,424)]
k,n=map(int,sys.argv[1:]);O=[]
for i,(x,z) in list(enumerate(P))[k::n]:
    s,sc,a,lam=S.sraf(x,z,13.,rs=1.);q=[t for t in s if np.hypot((t[0]+t[2])/2-x,(t[1]+t[3])/2-z)<13]
    I,C=S.plocha(x,z,13.);A=np.clip(255*(C/255)**.52,0,255).astype('u1');im=Image.fromarray(A).resize((390,390));d=ImageDraw.Draw(im)
    for t in q:d.line([((t[0]-x+13)*15,(t[1]-z+13)*15),((t[2]-x+13)*15,(t[3]-z+13)*15)],fill=(255,0,0),width=2)
    d.ellipse([190,190,200,200],outline=(0,255,255));d.text((3,3),f'{i} {x:.0f},{z:.0f} l{lam:.2f}',fill=(255,255,0));O.append([200+i,float(lam),float(a),[[round(float(v),2) for v in t] for t in q]]);im.save(f'zeb/sb_{i:02d}.png')
json.dump(O,open(f'zeb/sg{k}.json','w'))
