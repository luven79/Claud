import re,os,sys,json,shutil,numpy as np
from PIL import Image
S='/tmp/claude-0/s/296628641854/scratchpad/mal/z/';Z='/home/user/Claud/zlin3d/'
s=open(Z+'build_domy.py').read()
s=re.sub(r"HERE=os\.path\.dirname\(os\.path\.abspath\(__file__\)\)",f"HERE='{S[:-1]}'",s)
M={'3500':'7260','3490':'7250','750':'376','749':'375','3748.9':'1878.9','3440':'7200','3940':'-3510'}
i=s.index("if KROK=='zdi'");h,t=s[:i],s[i:]
t=re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])',lambda m:M.get(m[1],m[1]),t)
t=t.replace("np.load('dmr2.npy')","np.load('dmr2t.npy')").replace("np.load('fit_10.npy')","np.load('t10.npy')")
j=t.index("    o=next(");k=t.index("    RUC=[(");t=t[:j]+"    DAM=(0,0,1,1)\n"+t[k:];t=t.replace("RUC=[(-60,400","RUC=[DAM] or [(-60,400")
j=t.index("CAND=[('terasa'");t=t[:j]+t[j:].replace("[('terasa',Polygon(a2(t)),1) for t in TERASY]+","",1).replace(" and q!=796","",1)
p=np.asarray(Image.open(S+'zlin_povrch.png'));im=Image.open(S+'zlin_povrch.png');q=Image.fromarray(np.hstack([p[:,:1].repeat(5,1),p]),'P');q.putpalette(im.getpalette());os.makedirs(S+'pp',exist_ok=True);q.save(S+'pp/zlin_povrch.png');t=t.replace("Image.open(Z+'zlin_povrch.png')","Image.open(Z+'pp/zlin_povrch.png')")
shutil.copy(Z+'index.html',S+'index.html');json.dump(json.load(open(S+'../mosty_zap.json')),open(S+'zlin_mosty.json','w'));json.dump([],open(S+'zlin_ulice.json','w'))
os.chdir(S);sys.argv=['x','zdi']
if len(sys.argv)>9:print(t)
exec(compile(h+t,'zz','exec'))
