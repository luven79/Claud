import json,numpy as np,shutil,os
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/mal/';Z='/home/user/Claud/zlin3d/'
a=np.load(S+'z/t10.npy');b=np.load(S+'z/t20.npy');o=np.zeros((1502,377,3),np.uint8)
def e(q):u=np.round(q*100).astype(int)+32768;assert u.min()>=0 and u.max()<65536;return np.stack([u>>8,u&255,u*0],-1).astype(np.uint8)
o[:1001]=e(a);o[1001:,:189]=e(b);Image.fromarray(o,'RGB').save(Z+'zlin_zapad_vysky.png',optimize=True)
shutil.copy(S+'z/zlin_povrch.png',Z+'zlin_zapad_povrch.png');shutil.copy(S+'z/zlin_lesy.png',Z+'zlin_zapad_lesy.png');shutil.copy(S+'w/zlin_stromy.png',Z+'zlin_zapad_stromy.png');
D=json.load(open(S+'zapad.json'));X=json.load(open(S+'z/zlin_zdi.json'));ZM=json.load(open(S+'z/zlin.json'))
for k,l in X['p']:
    for q,p in enumerate(D['pk']):
        if p[:2]==k:D['pk'][q]=l
for k,n,l in X['r']:
    for r in D['r']:
        if r[3][:4]==k and len(r[3])==n:r[3]=l
D['m']=json.load(open(S+'mosty_zap.json'))
D['ph']=[[round(v,1) for v in r] for a,g in json.load(open(S+'cuzkv/ZABAGED_POLOHOPIS_39.json')) if 'protihluk' in (a.get('typzed_p') or '') for r in g]
json.dump(D,open(Z+'zlin_zapad.json','w'),separators=(',',':'),ensure_ascii=False)
# zdi: buňky západu za hlavní, sloupce záporné (posun −376)
O=json.load(open(S+'zdi0.json'));A=np.asarray(Image.open(S+'zdi0.png').convert('RGB'));B=np.asarray(Image.open(S+'z/zlin_zdi.png').convert('RGB'))
def cut(im,n,nn,per,y0):return [im[y0+k//per*nn:y0+k//per*nn+nn,k%per*nn:k%per*nn+nn] for k in range(n)]
V=lambda c:-(-len(c)//128)*11
c1=cut(A,len(O['c'])//2,11,64,0)+cut(B,len(X['c'])//2,11,64,0);c2=cut(A,len(O['d'])//2,6,117,V(O['c']))+cut(B,len(X['d'])//2,6,117,V(X['c']))
sh=lambda c:[v-376 if k%2==0 else v for k,v in enumerate(c)]
O['c']+=sh(X['c']);O['d']+=sh(X['d']);O['w']+=X['w'];y1=V(O['c']);im=np.zeros((y1+-(-len(c2)//117)*6,704,3),np.uint8)
for k,t in enumerate(c1):im[k//64*11:k//64*11+11,k%64*11:k%64*11+11]=t
for k,t in enumerate(c2):im[y1+k//117*6:y1+k//117*6+6,k%117*6:k%117*6+6]=t
Image.fromarray(im).save(Z+'zlin_zdi.png',optimize=True);json.dump(O,open(Z+'zlin_zdi.json','w'),separators=(',',':'))

os.system('ls -la '+Z+'zlin_zapad* '+Z+'zlin_zdi*')
