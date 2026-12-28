"""lidebuild.py – 12 postav: díly → zjednodušení → společný atlas (barva + normály) → zlin_lide.bin; chůze jako matice kostí (24 snímků + stání).
Tělo, oblečení, vlasy, textury: MakeHuman, CC0. Chůze: vlastní křivky kloubů podle běžných hodnot lidské chůze."""
import sys,struct,json,math,warnings;warnings.filterwarnings('ignore')
S='/tmp/claude-0/s/296628641854/scratchpad/';sys.path[:0]=[S+'modely',S+'pymod']
from lide import *;import pymeshlab as pm
from PIL import Image,ImageFilter
from scipy.spatial import cKDTree
# pohlaví, věk, svaly, váha, výška, oblek, boty, vlasy, oči, barva vlasů(None=původní), barva svršku, výška m
L=[('male',1.15,.2,0,.3,'male_casualsuit01','shoes02','short02','brown',None,None,1.81),
('male',1.45,.1,.35,.1,'male_casualsuit05','shoes01','short01','blue',None,None,1.78),
('male',1.9,-.2,.3,-.1,'male_elegantsuit01','shoes04','short04','grey',(196,192,186),(120,112,100),1.74),
('male',1.05,.1,-.2,.4,'male_casualsuit06','shoes05','short03','brown',None,(150,162,150),1.84),
('male',1.35,.1,.5,0,'male_casualsuit03','shoes01','short02','bluegreen',(92,70,50),None,1.76),
('male',1.3,.4,.2,.1,'male_worksuit01','shoes02','short04','blue',(70,52,38),None,1.79),
('female',1.05,0,-.2,.2,'female_casualsuit01','shoes05','toigo_curled_under_bob','brown',(122,78,46),(196,120,120),1.69),
('female',1.3,0,0,.1,'male_casualsuit05','shoes02','long01','blue',None,None,1.68),
('female',1.35,0,.1,0,'female_elegantsuit01','shoes04','toigo_blunt_bob','green',(168,132,84),None,1.66),
('female',1.85,-.2,.45,-.2,'male_casualsuit02','shoes04','bob02','grey',(205,200,192),(150,140,165),1.62),
('female',1.2,0,-.1,.2,'toigo_female_suit','shoes04','toigo_inverted_bob_with_bangs','darkbrown',(58,42,34),None,1.71),
('female',1.15,0,0,.1,'male_casualsuit02','shoes05','bob02','brown',(96,62,40),(112,134,120),1.67)]
TW,TH=1024,512;TX=mh.A+'textures/';AT=Image.new('RGBA',(2*TW,6*TH),(128,128,128,255));NM=Image.new('RGB',(2*TW,6*TH),(128,128,255))
def mt(k,i):return [c for c in CAT[k] if c['id']==i][0]
def decim(X,T,uv3,n):
    if len(T)<=n:return X,T,uv3
    un,iv=np.unique(T,return_inverse=True);tt=iv.reshape(-1,3)+1;D=S+'modely/tmp/';import os;os.makedirs(D,exist_ok=True)
    if not os.path.exists(D+'t.png'):Image.new('RGB',(8,8)).save(D+'t.png');open(D+'t.mtl','w').write('newmtl m\nmap_Kd t.png\n')
    with open(D+'t.obj','w') as f:
        f.write('mtllib t.mtl\nusemtl m\n');f.write(''.join('v %.6f %.6f %.6f\n'%tuple(v) for v in X[un]));f.write(''.join('vt %.6f %.6f\n'%tuple(v) for v in uv3.reshape(-1,2)));f.write(''.join('f %d/%d %d/%d %d/%d\n'%(a,3*i+1,b,3*i+2,c,3*i+3) for i,(a,b,c) in enumerate(tt)))
    ms=pm.MeshSet();ms.load_new_mesh(D+'t.obj');ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=int(n),qualitythr=.4,extratcoordw=1.2,preserveboundary=True,boundaryweight=2,preservenormal=True);m=ms.current_mesh();return m.vertex_matrix(),m.face_matrix().astype(int),m.wedge_tex_coord_matrix().reshape(-1,3,2)
def nor(X,T):
    q=np.round(X,4);_,g=np.unique(q,axis=0,return_inverse=True);g=g.ravel();fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);N=np.zeros((g.max()+1,3))
    for k in range(3):np.add.at(N,g[T[:,k]],fn)
    N=N[g];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def svrsek(I,ob,barva):
    a=np.asarray(I.convert('RGB')).astype(float)
    if ob in('male_casualsuit02','male_casualsuit04','male_casualsuit06','female_casualsuit01'):
        # potisk na prsou pryč (nahradí se barvou látky v okolí), svršek přebarvit; kalhoty zůstanou
        h=a.shape[0];y0=int(h*.415);t=a[:y0];med=np.median(t.reshape(-1,3),0);lum=t.mean(-1);sh=np.clip(lum/med.mean(),.55,1.12);x=np.abs(t-med).sum(-1)>70;sh[x]=1.;c=np.array(barva if barva else med);a[:y0]=c*sh[...,None]
        if ob in('male_casualsuit02','female_casualsuit01'):
            x0=int(h*.755);t=a[y0:,x0:];lum=t.mean(-1);sh=np.clip(lum/med.mean(),.6,1.12);sh[np.abs(t-med).sum(-1)>70]=1.;a[y0:,x0:]=c*sh[...,None]
    elif barva:l=a.mean(-1,keepdims=True)/max(20,np.median(a.mean(-1)));a=np.array(barva)*np.clip(l,.4,1.6)*.8
    return Image.fromarray(np.clip(a,0,255).astype('u1'))
IX={k:i for i,k in enumerate(KO)};OUTV=[];OUTI=[];META=[]
for pi,(p,vek,sv,va,vy,ob,bo,vl,oc,bv,bs,cm) in enumerate(L):
    V=prsty(telo(p,vek,sv,va,vy));J=klouby(V);ox,oy=(pi%2)*TW,(pi//2)*TH;co=mt('outfits',ob);PART=[]
    def add(X,T,U,uv,W,box,img,crop,n1,n2,nm=None,druh=0):
        # box = kam v dlaždici (x,y,w,h), crop = výřez textury (u0,v0,u1,v1; v odshora)
        I=img.convert('RGBA');w,h=I.size;c=(int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h));AT.paste(I.crop(c).resize((box[2],box[3]),Image.LANCZOS),(ox+box[0],oy+box[1]))
        if nm:q=Image.open(TX+nm).convert('RGB');w,h=q.size;NM.paste(q.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h))).resize((box[2],box[3]),Image.LANCZOS),(ox+box[0],oy+box[1]))
        q=uv[U].copy();q[...,1]=1-q[...,1];q[...,0]=(ox+box[0]+np.clip((q[...,0]-crop[0])/(crop[2]-crop[0]),0,1)*box[2])/(2*TW);q[...,1]=(oy+box[1]+np.clip((q[...,1]-crop[1])/(crop[3]-crop[1]),0,1)*box[3])/(6*TH)
        PART.append((X,T,q,W,n1,n2,druh))
    X,T,U,uv,W,d1=dil(V,co['file'][8:-5])
    if ob in('female_elegantsuit01','toigo_female_suit'):
        # sukně: obě nohy ji táhnou plynule, ne každá svou polovinu
        a=W[:,11]+W[:,12];b=W[:,15]+W[:,16];g=a+b;q=np.clip(X[:,0]/1.5*.5+.5,0,1);q=.2+.6*q*q*(3-2*q);h=J[IX['hips']][1];sp=np.clip((h-X[:,1])/3.5,0,1)*.45;W=W.copy();W[:,[12,16]]=0;W[:,0]+=g*sp;W[:,11]=g*(1-sp)*q;W[:,15]=g*(1-sp)*(1-q)
    add(X,T,U,uv,W,(0,0,512,512),svrsek(Image.open(TX+co['material']['diffuse']),ob,bs),(0,0,1,1),3600,(1900 if ob=='toigo_female_suit' else 1300 if 'elegant' in ob or 'casualsuit05' in ob else 950),co['material'].get('normal'));LEM=X[np.unique(T)][:,1].min() if ob in('female_elegantsuit01','toigo_female_suit') else None
    cb=mt('shoes',bo);X,T,U,uv,W,d2=dil(V,cb['file'][8:-5]);add(X,T,U,uv,W,(768,384,128,128),Image.open(TX+cb['material']['diffuse']),(0,0,1,1),560,120)
    X,T,U,uv,W,_=dil(V,'body_'+p+('1605' if p=='female' else '1591'),np.r_[d1,d2]);vk='young' if vek<1.25 else 'middleage' if vek<1.7 else 'old';sk=Image.open(TX+f'skin_{vk}_caucasian_{p}.jpg');t=uv[U];t=np.dstack([t[...,0],1-t[...,1]])
    if LEM is not None:
        # tělo pod sukní se nekreslí (jinak stehno při kroku projde látkou)
        cy=X[T][...,1];wn=W[T[:,0]][:,[0,1,11,15,12,16]].sum(1)>.6;kp=~(wn&(cy.min(1)>LEM+.35));T=T[kp];U=U[kp];t=t[kp]
    hl=(t[...,0].min(1)>.62)&(t[...,1].min(1)>.15)&(t[...,1].max(1)<.87);ru=(t[...,1].min(1)>.83)&(t[...,0].max(1)<.84)&~hl
    add(X,T[hl],U[hl],uv,W,(512,0,256,512),sk,(.62,.15,1,.87),1100,300,druh=1);add(X,T[ru],U[ru],uv,W,(768,256,256,64),sk,(0,.83,.84,1),900,160,druh=1);zb=~hl&~ru
    if zb.any():add(X,T[zb],U[zb],uv,W,(896,320,128,192),sk,(0,0,.85,1),700,120,druh=1)
    X,T,U,uv,W,_=dil(V,'eyes_low-poly');add(X,T,U,uv,W,(768,320,64,64),Image.open(TX+'eyes_'+oc+'.png'),(0,0,1,1),120,24,druh=2)
    ch=mt('hair',vl);hi=Image.open(TX+ch['material']['diffuse']).convert('RGBA')
    if bv:a=np.asarray(hi).astype(float);l=a[...,:3].mean(-1,keepdims=True);m=np.median(l[a[...,3]>100]);a[...,:3]=np.clip(np.array(bv)*np.clip(l/m,.45,1.35),0,255);hi=Image.fromarray(a.astype('u1'))
    a=np.asarray(hi).astype(float);op=a[...,3]>60;bg=a[op][:,:3].mean(0);a[a[...,3]<20,:3]=bg;hi=Image.fromarray(a.astype('u1'));X,T,U,uv,W,_=dil(V,ch['file'][8:-5]);add(X,T,U,uv,W,(768,0,256,256),hi,(0,0,1,1),1700,(1500 if vl in("short01","bob02") else 900),druh=3)
    eb=dil(V,'eyebrows_eyebrow0'+('01' if p=='male' else '06'));ei=np.asarray(Image.open(TX+'eyebrows_eyebrow0'+('01' if p=='male' else '06')+'.png').convert('RGBA')).astype(float);ei[...,:3]=(np.array(bv)*.6 if bv else np.array((58,42,32)));add(*eb[:5],(832,320,64,64),Image.fromarray(ei.astype('u1')),(0,0,1,1),80,20,druh=3)
    vy0=min(q[0][q[1]].reshape(-1,3)[:,1].min() for q in PART);vy1=max(q[0][q[1]].reshape(-1,3)[:,1].max() for q in PART if q[6]==1);k=cm/(vy1-vy0);off=np.array([0,-vy0,0]);lod=[]
    for li in(0,1):
        VV=[];II=[];b=0
        for X,T,q,W,n1,n2,dr in PART:
            if not len(T) or (li and dr==2):continue
            N0=nor(X,T);x,t,u=decim(X,T,q,(n1,n2)[li]);tr=cKDTree(X[np.unique(T)]);un=np.unique(T);_,ii=tr.query(x);ii=un[ii];n=N0[ii];w=W[ii]
            fl=t.ravel();key=np.c_[fl,np.round(u.reshape(-1,2)*8192)];_,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();vi=fl[fi];uu=u.reshape(-1,2)[fi];tt=inv.reshape(-1,3)
            # tečny
            P=x[vi];e1,e2=P[tt[:,1]]-P[tt[:,0]],P[tt[:,2]]-P[tt[:,0]];d1_,d2_=uu[tt[:,1]]-uu[tt[:,0]],uu[tt[:,2]]-uu[tt[:,0]];dt=d1_[:,0]*d2_[:,1]-d2_[:,0]*d1_[:,1];sg=np.sign(dt)+(dt==0);ta=(e1*d2_[:,1:2]-e2*d1_[:,1:2])*sg[:,None];TT=np.zeros((len(vi),3));HS=np.zeros(len(vi))
            for c in range(3):np.add.at(TT,tt[:,c],ta);np.add.at(HS,tt[:,c],sg)
            nn=n[vi];TT-=nn*(TT*nn).sum(1)[:,None];TT/=np.linalg.norm(TT,axis=1)[:,None]+1e-9;o4=np.argsort(-w[vi],1)[:,:4];ww=np.take_along_axis(w[vi],o4,1);ww/=ww.sum(1)[:,None];wi=np.round(ww*255).astype(int);wi[:,0]+=255-wi.sum(1)
            R=np.zeros(len(vi),dtype=[('p','<i2',3),('d','<i2'),('n','i1',4),('t','i1',4),('u','<u2',2),('b','u1',4),('w','u1',4)]);R['p']=np.round((P+off)*k*8000);R['d']=dr;R['n'][:,:3]=np.round(nn*127);R['t'][:,:3]=np.round(TT*127);R['t'][:,3]=np.where(HS>=0,127,-127);R['u']=np.round(uu*65535);R['b']=o4;R['w']=wi;VV.append(R);II.append(tt+b);b+=len(R)
        VV=np.concatenate(VV);II=np.concatenate(II).astype('<u2');lod.append((VV,II))
    META.append(dict(J=np.round((J+off)*k,4).tolist(),f=int(p=='female'),v=[[len(v),len(i)*3] for v,i in lod]));OUTV+=[l[0] for l in lod];OUTI+=[l[1] for l in lod];print(pi,p,ob,[(len(v),len(i)) for v,i in lod],flush=True)
AT.save(S+'modely/atlas.png');NM.save(S+'modely/natlas.png')
b=b''.join(v.tobytes()+i.tobytes()+(b'\0\0' if len(i)*6%4 else b'') for v,i in zip(OUTV,OUTI));json.dump(META,open(S+'modely/meta.json','w'));open(S+'modely/geo.bin','wb').write(b);print(len(b)/1e6,'MB')
