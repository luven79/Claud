# spustí krok skriptu build_*.py pro západní blok (x -7250..-3500, z -550..3200): zap.py build_domy.py krok [další]
import sys,re,os
W='/tmp/claude-0/s/296628641854/scratchpad/mal/z';f=sys.argv[1];Z='/home/user/Claud/zlin3d/'
s=open(Z+f).read();V='vysky' in f
M={'15000':'7500','7500':'3750','3750':'1875','3749':'1874','3748.9':'1873.9','7499':'3749','3500':'7250','3502':'7252','3480':'7235','3460':'7235','3980':'-3506','3960':'-3480'}
if V:M.update({'3500':'7260','7500':'3760','3750':'1880','3748.99':'1878.99'})
if 'povrch' in f:M.update({'750':'375'})
if 'stromy' in f:M.update({'1500':'750','1499':'749'})
s=re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])',lambda m:M.get(m[1],m[1]),s)
s=s.replace('for i in range(6)','for i in range(3)').replace('min(6,(x1','min(3,(x1').replace('x1>=4000','x1>=-3490')
s=re.sub(r"HERE=os\.path\.dirname\(os\.path\.abspath\(__file__\)\)",f"HERE='{W}'",s)
s=s.replace("for VST,STR,VYS in((HERE+'/zlin.json','str.json','casti0.json'),('domy2D.json','str2.json','casti.json')):","for VST,STR,VYS in(('domy2D.json','str2.json','casti.json'),):")
if V:s=s.replace("np.load('dmr2.npy')","np.load('dmr2t.npy')");s=s.replace('@@','@@').replace('B=float(h(np.array([0.]),np.array([0.]))[0])','B=224.4413')
if sys.argv[-1]=='-tisk':print(s);sys.exit()
os.chdir(W);sys.argv=[f]+sys.argv[2:];exec(compile(s,f,'exec'))
