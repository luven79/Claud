"""Opravy cest a povrchů podle ortofota (r68): spoj u hřiště, dvůr u OD, dvůr −577,−856, cyklostezka u mostu Dlouhé."""
import json,numpy as np
from PIL import Image,ImageDraw
Z='/home/user/Claud/zlin3d/';S=json.load(open(Z+'zlin_sirky.json'));D=json.load(open(Z+'zlin.json'))['r'];R,ZB,PP=json.loads(json.loads(open('rds2.txt').read()[5:]))
c5=np.array(D[4005][3]).reshape(-1,2);o5=np.array(next(e for e in S['ox'] if e[0]==4005)[5][0]).reshape(-1,2);k=int(np.argmin(np.hypot(*(o5-[191.6,-51.2]).T)));l=int(np.argmin(np.hypot(*(o5-[240.7,-85.3]).T)))
N={980:[[242.5,-1056.9,247.6,-1054.6,251.2,-1050.4,254.4,-1045.6,256,-1041.4,256.5,-1037.7],[256.5,-1037.7,248,-1035.3,240,-1033.3,234.2,-1031.5]],978:[[256.5,-1037.7,258.4,-1038.6,264,-1039.6,270.4,-1041.2,276.8,-1041.6]+D[978][3][4:]],
 3997:[],3998:[],3999:[],4000:[],4005:[np.vstack([o5[:k+1],[[211,-50.6]]]).ravel().tolist(),np.vstack([[[232,-85]],o5[l:]]).ravel().tolist()]}
S['ox']=[e for e in S['ox'] if e[0] not in N]
for i,p in N.items():
    S['ox'].append([i,D[i][3][0],D[i][3][1],0,0,p]);q=[r for r in R if r[0]==0 and abs(r[2][0]-D[i][3][0])+abs(r[2][1]-D[i][3][1])+abs(r[2][-1]-D[i][3][-1])<.6]
    print(i,'rds2',len(q))
    for r in q:R.remove(r)
    for v in p:R.append([0,2.2,v])
R=[r for r in R if not(r[0]==0 and len(r[2])<9 and (abs(r[2][0]-318)+abs(r[2][1]+501.4)<.1 or r[2][:2]==[225,-468]))]
R+=[[0,2.2,[224.8,-467.8,227.2,-469.6,229.9,-471.4]],[0,2.6,[336.6,-507.8,339.6,-508.3,346.2,-510,350.3,-511.4]]]
json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'),ensure_ascii=False);open('rds2.txt','w').write('EVAL '+json.dumps(json.dumps([R,ZB,PP],separators=(',',':'))))
P=Z+'zlin_povrch.png';im=Image.open(P);A=np.array(im);M=Image.new('L',(im.width*4,400*0+1));n=0
for q,k in(([[215,-95],[231,-95],[231,-42],[227,-38],[219,-38],[212,-50]],11),([[-606,-840],[-606,-853],[-603,-858],[-596,-862],[-586,-863.5],[-558,-863],[-552,-858],[-556,-840],[-566.5,-840],[-566.5,-853.5],[-590,-853.8],[-596,-851.5],[-599.5,-846],[-599.7,-840]],11),([[-3217,1070],[-3212,1077],[-3215,1080],[-3233,1064],[-3230,1061]],1)):
    q=np.array(q,float);a=q.min(0)-4;m=Image.new('L',(int((q[:,0].max()-a[0]+4)*4),int((q[:,1].max()-a[1]+4)*4)));ImageDraw.Draw(m).polygon([tuple(v) for v in (q-a)*4],fill=1);m=np.array(m)
    for r in range(int((a[1]+6800)//2),int((q[:,1].max()+6800)//2)+2):
        for c in range(int((a[0]+3500)//2),int((q[:,0].max()+3500)//2)+2):
            x=c*2+1-3500;z=r*2+1-6800;u,v=int((x-a[0])*4),int((z-a[1])*4)
            if 0<=v<m.shape[0] and 0<=u<m.shape[1] and m[v,u] and 4<=A[r,c]<=10:A[r,c]=k;n+=1
o=Image.fromarray(A,'P');o.putpalette(im.getpalette());o.save(P,optimize=True);print('buněk',n)
