# skutečné nástavby (strojovny, schodiště, vyšší části) na plochých střechách: laser 1 m proti vykreslené rovině střechy
import os,json,math,numpy as np,collections
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S='/tmp/claude-0/s/296628641854/scratchpad/'
t=[l for l in open(S+'strev2.txt') if l.startswith('EVAL ')][0][5:].strip();j=json.loads(t);j=json.loads(j) if isinstance(j,str) else j
Y={a[0]:a[2] for a in j[0]};B=j[1];T={};C=collections.Counter()
def win(x0,z0,w,h):
    o=np.full((h,w),np.nan,'f4')
    for a in range((x0+3500)//1250,(x0+w+3499)//1250+1):
        for b in range((z0+6800)//1250,(z0+h+6799)//1250+1):
            if not(-4<=a<6 and 0<=b<8) or not os.path.exists(S+('mal/' if a<0 else '')+f'dsm/{a}_{b}.npy'):continue
            if (a,b) not in T:T[(a,b)]=np.load(S+('mal/' if a<0 else '')+f'dsm/{a}_{b}.npy')/100
            X0,Z0=a*1250-3500,b*1250-6800;u0,u1=max(x0,X0),min(x0+w,X0+1250);v0,v1=max(z0,Z0),min(z0+h,Z0+1250)
            if u0<u1 and v0<v1:o[v0-z0:v1-z0,u0-x0:u1-x0]=T[(a,b)][v0-Z0:v1-Z0,u0-X0:u1-X0]
    return o
out=[];ok=[]
for i,st,rings in B:
    if i not in Y:continue
    r=rings[0];xs,zs=r[::2],r[1::2];x0,z0=math.floor(min(xs))-1,math.floor(min(zs))-1;w,h=math.ceil(max(xs))-x0+2,math.ceil(max(zs))-z0+2
    if w>400 or h>400:continue
    d=win(x0,z0,w,h);im=Image.new('1',(w*4,h*4));dr=ImageDraw.Draw(im)
    for n,q in enumerate(rings):dr.polygon([((a-x0)*4,(b-z0)*4) for a,b in zip(q[::2],q[1::2])],fill=1-min(n,1))
    M=np.array(im).reshape(h,4,w,4).mean((1,3))>.6
    if M.sum()<60 or np.isnan(d[M]).any():C['mimo']+=1;continue
    y=Y[i];v=d[M];flat=(np.abs(v-y)<.8).mean()
    if flat<.38:C['nesedí']+=1;continue
    fl=v[v<y+1.3];md=np.median(fl)
    if (np.abs(fl-md)<.3).mean()<.55:C['šikmá střecha']+=1;continue
    y=float(md) if abs(md-y)<.8 else y
    # hlavní směr budovy
    k=max(range(len(xs)),key=lambda k:math.hypot(xs[k]-xs[k-1],zs[k]-zs[k-1]));an=math.atan2(zs[k]-zs[k-1],xs[k]-xs[k-1]);c,s=math.cos(an),math.sin(an)
    E=nd.binary_erosion(M);hi=M&(d>y+1.3);lab,n=nd.label(hi);C['měřeno']+=1;ok.append(i)
    for q in range(1,n+1):
        K=lab==q;a=int(K.sum())
        if a<6 or a>.55*M.sum():continue
        if (K&E).sum()<a*.45:C['okraj']+=1;continue
        g=d[K];top=float(np.percentile(g,70))-y
        if top<1.5 or top>14 or np.abs(g-np.percentile(g,70)).mean()>1.1+.08*top:C['hrbolaté']+=1;continue
        rin=nd.binary_dilation(K,iterations=2)&M&~nd.binary_dilation(K)&~hi
        if rin.sum()<4 or np.median(d[rin])-y>.28*top or np.abs(d[rin]-np.median(d[rin])).mean()>.45:C['hřeben']+=1;continue
        # strom vedle domu: výška pokračuje i mimo půdorys
        ring=nd.binary_dilation(K,iterations=2)&~M
        if ring.sum()>3 and (d[ring]>y+.8).mean()>.35:C['strom/soused']+=1;continue
        zz,xx=np.nonzero(K);px,pz=xx+x0+.5,zz+z0+.5;u=px*c+pz*s;t2=-px*s+pz*c
        u0,u1=np.percentile(u,3)-.45,np.percentile(u,97)+.45;v0,v1=np.percentile(t2,3)-.45,np.percentile(t2,97)+.45
        L,W=u1-u0,v1-v0
        if a<.5*L*W:C['nepravidelné']+=1;continue
        if L<1.8 or W<1.8:continue
        uc,vc=(u0+u1)/2,(v0+v1)/2;X,Z=uc*c-vc*s,uc*s+vc*c;out.append([round(X,1),round(Z,1),round(an,3),round(L,1),round(W,1),round(top,1),i,st]);C['nástavba']+=1
print(C);print(collections.Counter(o[7] for o in out).most_common(14));out=[o for o in out if o[6] not in(19243,16533,31293)]
# barva vršku z detailního ortofota
H={}
for o in out:
    x,z,an,l,w=o[:5];a,b=int(x//250),int(z//250);f=S+f'hi/{a}_{b}.jpg';o.append(None)
    if not os.path.exists(f):continue
    if (a,b) not in H:
        try:H[(a,b)]=np.asarray(Image.open(f).convert('RGB').resize((1000,1000),Image.BOX)).astype(int)
        except Exception:H[(a,b)]=None
    if H[(a,b)] is None:continue
    r=max(1,int(min(l,w)*1.1));q=H[(a,b)];u,v=int((x+1.6-a*250)*4),int((z+.8-b*250)*4);k=q[max(0,v-r):v+r,max(0,u-r):u+r].reshape(-1,3)
    if len(k)<9:continue
    k=k[k.sum(1)>=np.percentile(k.sum(1),40)];c=np.median(k,0);o[-1]='#%02x%02x%02x'%tuple(int(min(235,t)*.82) for t in c)
print('barev',sum(o[-1] is not None for o in out));json.dump([out,ok],open(S+'nastavby.json','w'))
print(sorted(out,key=lambda o:-o[3]*o[4])[:15])
