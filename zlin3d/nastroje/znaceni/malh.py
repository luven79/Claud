import json,numpy as np,cv2
import osy73m as M;M.init()
t=[l for l in open('gd80.txt') if l.startswith('EVAL ')][0][5:].strip();j=json.loads(t);j=json.loads(j) if isinstance(j,str) else j
O=[];K=[]
for i,sp,sf,A,h,mal,hro,r in j:
    if not A or h is None and False:continue
    sm=max(A[:2])<14 or min(A[:2])<8 or A[2]<.8
    if not sm or mal:continue
    p=np.array(r).reshape(-1,2);c=(p.min(0)+p.max(0))/2;hf=max(np.ptp(p,0).max()/2+4,10);n=230;g=(np.arange(n)+.5)*2*hf/n-hf;X,Z=np.meshgrid(c[0]+g,c[1]+g);I=np.nan_to_num(M.smp(X,Z)).astype(float);
    if I.sum()==0:continue
    m=np.zeros((n,n),'u1');cv2.fillPoly(m,[np.round((p-c+hf)/(2*hf)*n).astype(np.int32)],1);q=I[m>0];col=np.median(q[q.sum(1)>np.percentile(q.sum(1),40)],0) if len(q) else [0,0,0]
    C=(255*(np.clip(I,0,255)/255)**.55).astype('u1')[...,::-1].copy();cv2.polylines(C,[np.round((p-c+hf)/(2*hf)*n).astype(np.int32)],True,(0,0,255),1);cv2.putText(C,f'{i} {sp or ""} {sf or ""}'[:30],(2,12),0,.38,(0,255,255),1);cv2.putText(C,f'{c[0]:.0f} {c[1]:.0f} {A[0]}x{A[1]} {"null" if h is None else ""}',(2,226),0,.38,(0,255,255),1);O.append(C);K.append([i,sp,sf,A,c.round(1).tolist(),[int(v) for v in col],r])
json.dump(K,open('malh.json','w'));print(len(O));w=8
while len(O)%w:O.append(np.zeros_like(O[0]))
R=[np.hstack(O[k:k+w]) for k in range(0,len(O),w)]
for k in range(0,len(R),8):cv2.imwrite(f'malh_{k//8}.jpg',np.vstack(R[k:k+8]))
