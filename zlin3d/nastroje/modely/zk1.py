import sys;sys.path.insert(0,'/tmp/claude-0/s/296628641854/scratchpad/modely')
from lide import *
from PIL import Image
o=[]
def barva(X,T,U,uv,f):
    im=np.asarray(Image.open(mh.A+'textures/'+f).convert('RGB').resize((512,512))).astype(float)/255;t=uv[U].mean(1);c=im[np.clip(((1-t[:,1])*511).astype(int),0,511),np.clip((t[:,0]*511).astype(int),0,511)]**2.2;return c
mat=lambda k,i:[c for c in CAT[k] if c['id']==i][0]['material']['diffuse']
OU=[(c['id'],'female' if any(q in str(c['tags'])+c['id'] for q in('emale','dress','kimono')) else 'male',c) for c in CAT['outfits']]
if len(sys.argv)>2:OU=[q for q in OU if q[0] in sys.argv[2:]]
for i,p,c in OU:
    V=telo(p,1.2,0,0,0);X,T,U,uv,W,dl=dil(V,c['file'][8:-5]);D=[(X,T,barva(X,T,U,uv,c['material']['diffuse']))]
    sh='shoes01' if p=='male' else 'shoes03';X,T,U,uv,W,d2=dil(V,'shoes_'+sh);D.append((X,T,barva(X,T,U,uv,mat('shoes',sh))))
    X,T,U,uv,W,_=dil(V,'body_'+p+('1605' if p=='female' else '1591'),np.r_[dl,d2]);D.append((X,T,barva(X,T,U,uv,'skin_middleage_caucasian_'+p+'.jpg')))
    h='short02' if p=='male' else 'bob02';X,T,U,uv,W,_=dil(V,'hair_'+h);D.append((X,T,barva(X,T,U,uv,mat('hair',h))))
    P=np.concatenate([d[0][d[1]].reshape(-1,3) for d in D]);C=np.concatenate([np.repeat(d[2],3,0) for d in D]);print(i,p,len(P)//3,'výška',round((P[:,1].max()-P[:,1].min())/10,2));o.append([[np.round(P,3).ravel().tolist(),None,None,{'vc':np.round(C,3).ravel().tolist(),'roughnessFactor':.8,'metallicFactor':0},'x']])
json.dump(o,open(sys.argv[1],'w'))
