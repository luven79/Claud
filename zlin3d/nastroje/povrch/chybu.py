"""Asfaltové pruhy šířky 3–9 m bez osy silnice v mapě = chybějící ulice a příjezdy."""
import json,numpy as np,autg_f as g
from PIL import Image,ImageDraw
from scipy import ndimage as nd
Z='/home/user/Claud/zlin3d/';F=np.concatenate([np.array(Image.open(Z+'zlin_zapad_povrch.png')),np.array(Image.open(Z+'zlin_povrch.png'))],1)
C=json.loads(json.loads(open('cst.txt').read()[5:]));im=Image.new('L',(5625,5000));d=ImageDraw.Draw(im)
for p in C:
    if p[1]=='rail':continue
    q=np.array(p[4],'f8').reshape(-1,2);d.line([((x+7250)/2,(z+6800)/2) for x,z in q],fill=1,width=max(1,round(p[2]/2)))
S=json.load(open(Z+'zlin_sirky.json'))
for k in('av','pp'):
    for r in S.get(k,[]):
        r=r[1] if isinstance(r[1],list) else r;r=[v for v in r if isinstance(v,(int,float))]
        if len(r)>5:d.polygon([((x+7250)/2,(z+6800)/2) for x,z in zip(r[::2],r[1::2])],fill=1)
H=(F==11)|(F==1)|(F==3);R=np.asarray(im)>0;A=(F==11)&~nd.binary_dilation(R,iterations=3);w=nd.distance_transform_edt(H|R)*2
M=A&(w<=5.5);L,n=nd.label(nd.binary_dilation(A,iterations=1)&(F==11)&~nd.binary_dilation(R,iterations=1),np.ones((3,3)));out=[]
for i,s in enumerate(nd.find_objects(L)):
    m=L[s]==i+1;a=m.sum()*4
    if a<200:continue
    y,x=np.nonzero(m);dt=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]*2;W=2*np.percentile(dt[dt>=np.percentile(dt,70)],50);ln=a/W
    if 3<=W<=10 and ln>35 and ln/W>5:out.append((round(ln),round(W,1),int(np.median(x))*2+s[1].start*2-7249,int(np.median(y))*2+s[0].start*2-6799,i+1))
out.sort(reverse=True);print(len(out),out[:60]);np.save('chl.npy',L);json.dump(out,open('chybu.json','w'))
Q=[o for o in out if o[3]>-5000][:32];s=300;im=Image.new('RGB',(8*s,4*s))
for j,(ln,W,x,z,i) in enumerate(Q):
    y_,x_=np.nonzero(L==i);cx=(x_.min()+x_.max())-7249;cz=(y_.min()+y_.max())-6799;Rr=max(np.ptp(x_),np.ptp(y_))+12;t=g.vyr(cx,cz,Rr,s-2);D=ImageDraw.Draw(t);kk=(s-2)/(2*Rr)
    for a,b in zip(x_[::2],y_[::2]):X=(a*2-7249-cx+Rr)*kk;Y=(b*2-6799-cz+Rr)*kk;D.point((X,Y),fill=(255,40,40));D.point((X+1,Y),fill=(255,40,40))
    for p in C:
        if p[1] in('rail','footway','path','steps'):continue
        q=np.array(p[4],'f8').reshape(-1,2)
        if q[:,0].max()<cx-Rr or q[:,0].min()>cx+Rr or q[:,1].max()<cz-Rr or q[:,1].min()>cz+Rr:continue
        D.line([((x-cx+Rr)*kk,(z-cz+Rr)*kk) for x,z in q],fill=(255,220,0))
    D.rectangle((0,0,130,10),fill=0);D.text((1,0),f'{j} {x},{z} {ln}m š{W}',fill=(255,255,0));im.paste(t,(j%8*s,j//8*s))
im.save('chybu.png')
