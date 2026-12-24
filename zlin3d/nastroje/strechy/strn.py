# barva střech domů, které ji v datech nemají (ploché i šikmé); python3 strn.py w n -> strn/{w}.json [soubor, i, plocha, stará, nová, podíl světla]
import sys,json,math,numpy as np
NS={};exec(open('/tmp/claude-0/s/296628641854/scratchpad/chst0.py').read(),NS);dsm=NS['dsm']
from PIL import Image,ImageFile
from shapely.geometry import Polygon
from shapely import contains_xy,STRtree
from shapely.ops import unary_union
ImageFile.LOAD_TRUNCATED_IMAGES=True
import os
w,n=int(sys.argv[1]),int(sys.argv[2]);Z='/home/user/Claud/zlin3d/'
G=NS['G'];GW=np.hstack([np.load('mal/dmr2w.npy')-224.4413,G]);gr=lambda x,z:GW[np.clip(((z+6800)/2).astype(int),0,GW.shape[0]-1),np.clip(((x+7250)/2).astype(int),0,GW.shape[1]-1)]
V=np.array(Image.open(Z+'zlin_vysky.png').convert('RGB'))
E0=json.load(open(Z+'zlin_doplnky.json'));OV=set(E0['r'][::4]);IT=[]
for i,b in enumerate(json.load(open(Z+'zlin.json'))['b'][:15000]):
    c=V[1422+i//375,376+i%375]
    if not c[0] and i not in OV and b[1]<50 and len(b[4][0])>=8:IT.append(('b',i,b[4][0],[int(v) for v in c]))
for f in('domy','doplnky','zapad'):
    for i,e in enumerate(json.load(open(Z+f'zlin_{f}.json'))['n']):
        if (len(e)<6 or not e[5]) and len(e[0])>=6 and not isinstance(e[0][0],list):IT.append((f,i,[v/10 for v in e[0]],[0,0,0]))
def rc(e,g=.4):
    a=math.radians(e[4]/10);c,s=math.cos(a),math.sin(a);W,H=e[2]/20+g,e[3]/20+g;return Polygon([(e[0]/10+u*c-v*s,e[1]/10+u*s+v*c) for u,v in((-W,-H),(W,-H),(W,H),(-W,H))])
SO=[rc(e) for e in json.load(open(Z+'zlin_doplnky.json'))['p']];TS=STRtree(SO)
IT=[t for t in IT if (int(t[2][0]//250)+60)%n==w];IT.sort(key=lambda t:(t[2][0]//250,t[2][1]//250));C={}
def til(a,b):
    if (a,b) not in C:
        if len(C)>12:C.pop(next(iter(C)))
        f=f'hi/{a}_{b}.jpg';C[a,b]=np.asarray(Image.open(f).convert('RGB').resize((1000,1000),Image.BOX)) if os.path.exists(f) and os.path.getsize(f)>30000 else None
    return C[a,b]
out=[]
for f,i,r,old in IT:
    P=Polygon(np.array(r,float).reshape(-1,2));P=P if P.is_valid else P.buffer(0)
    if P.area<12:continue
    q=P.buffer(-1. if P.area>45 else -.6)
    if q.is_empty or q.area<4:continue
    st=.5 if P.area<1500 else 1.;x0,z0,x1,z1=q.bounds;X,Y=np.meshgrid(np.arange(x0,x1,st),np.arange(z0,z1,st));m=contains_xy(q,X.ravel(),Y.ravel());X,Y=X.ravel()[m],Y.ravel()[m]
    if len(X)<16:continue
    h=dsm(X-.75,Y+.35)
    if np.isnan(h).mean()>.2:continue
    sl=np.maximum(np.abs(dsm(X+.25,Y+.35)-dsm(X-1.75,Y+.35)),np.abs(dsm(X-.75,Y+1.35)-dsm(X-.75,Y-.65)))/2
    pit=np.nanmedian(sl)>=.16
    md=np.nanmedian(h);ht=md-np.nanmedian(gr(X,Y));
    if ht<1.6:continue
    k=(sl<(1.3 if pit else .25))&(h>md-(3 if pit else 6))
    for t in TS.query(q):k&=~contains_xy(SO[int(t)],X,Y)
    az,el=(140,45) if Y[0]<-6000 else (118,36);t=math.tan(math.radians(el));lit=np.ones(len(X),bool)
    for d_a in(-7,7):
        sx,sz=math.sin(math.radians(az+d_a)),-math.cos(math.radians(az+d_a))
        for d in(1.5,3,4.5,6,8,10,13,16,20,25,30,36,43):lit&=~(dsm(X-.75+sx*d,Y+.35+sz*d)>h+d*t-.5)
    if pit:   # jen strany přivrácené ke slunci
        gx=(dsm(X+.25,Y+.35)-dsm(X-1.75,Y+.35))/2;gz=(dsm(X-.75,Y+1.35)-dsm(X-.75,Y-.65))/2;sx,sz=math.sin(math.radians(az)),-math.cos(math.radians(az))
        ns=(-gx*sx*math.cos(math.radians(el))-gz*sz*math.cos(math.radians(el))+math.sin(math.radians(el)))/np.sqrt(1+gx*gx+gz*gz);lit&=ns>.5
    k2=k&lit
    if k2.sum()<max(8,.06*len(X)):continue
    xx,yy=X[k2]+.13*ht,Y[k2]+.065*ht;A=np.floor(xx/250).astype(int);B=np.floor(yy/250).astype(int);cs=[]
    for a,b in set(zip(A.tolist(),B.tolist())):
        im=til(a,b)
        if im is None:continue
        s=(A==a)&(B==b);cs.append(im[np.clip(((yy[s]-b*250)*4).astype(int),0,999),np.clip(((xx[s]-a*250)*4).astype(int),0,999)])
    if not cs:continue
    cs=np.concatenate(cs).astype(float)
    if len(cs)<10:continue
    g=cs[:,1]*2-cs[:,0]-cs[:,2]                  # stromy přes střechu
    if (g>24).mean()<.6:cs=cs[g<=24]
    if len(cs)<10:continue
    lu=cs.mean(1);H=np.histogram(lu,np.arange(0,261,5))[0].astype(float);H=np.convolve(H,[1,2,3,3,3,2,1],'same');pk=np.argmax(H)*5+2.5;cs=cs[np.abs(lu-pk)<=14];rel=len(cs)/len(lu)   # převládající odstín (bez světlých lemů a vzduchotechniky)
    out.append([f,i,round(P.area),old,[int(v) for v in np.median(cs,0)],round(float(k2.mean()),2),round(rel*100),round(P.centroid.x),round(P.centroid.y),bool(pit)])
json.dump(out,open(f'strn/{w}.json','w'));print(w,len(out))
