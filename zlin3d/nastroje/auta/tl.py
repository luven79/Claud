import json,numpy as np
for v in('r88','r55'):
    d=json.loads(json.loads(open(f'cerp/tl_{v}.txt').read()[5:]));q=np.array(d[1]);print(v,d[0],len(q),*[('napříč>'+str(k),int((abs(q[:,2])>k).sum())) for k in(6,8,10,12,15,20)],*[('podél>'+str(k),int((abs(q[:,3])>k).sum())) for k in(12,16,20,25)])
i=np.where((abs(q[:,2])>12)|(abs(q[:,3])>22))[0];print(len(i),[tuple(float(v) for v in q[k]) for k in i] if len(i)<90 else '')
