# spustí krok skriptu build_*.py pro západní blok (x -7250..-3500, z -550..3200): zap.py build_domy.py krok [další]
import sys,re,os
W='/tmp/claude-0/s/296628641854/scratchpad/mal/w';f=sys.argv[1];Z='/home/user/Claud/zlin3d/'
s=open(Z+f).read()
M={'20000':'7500','15000':'7500','10000':'3750','7500':'3750','5000':'1875','3750':'1875','4999':'1874','3749':'1874','4998.99':'1873.99','3748.99':'1873.99','4998.9':'1873.9','3748.9':'1873.9','9999':'3749','7499':'3749','3500':'7250','6800':'550','3502':'7252','6801':'551','3480':'7235','6780':'535','3460':'7235','6760':'535','3980':'-3480','3960':'-3480','3160':'3180'}
if 'povrch' in f:M.update({'1000':'375','750':'375'})
if 'stromy' in f:M.update({'1500':'750','2000':'750','1499':'749','1999':'749'})
s=re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])',lambda m:M.get(m[1],m[1]),s)
s=s.replace('range(8)','range(3)').replace('for i in range(6)','for i in range(3)').replace('min(8,','min(3,').replace('min(6,(x1','min(3,(x1').replace('x1>=4000','x1>=-3490')
s=re.sub(r"HERE=os\.path\.dirname\(os\.path\.abspath\(__file__\)\)",f"HERE='{W}'",s)
s=s.replace("for VST,STR,VYS in((HERE+'/zlin.json','str.json','casti0.json'),('domy2D.json','str2.json','casti.json')):","for VST,STR,VYS in(('domy2D.json','str2.json','casti.json'),):")
if 'vysky' in f:s=s.replace('<x<-3480','<x<-3506').replace('B=float(h(np.array([0.]),np.array([0.]))[0])','B=224.4413')
if sys.argv[-1]=='-tisk':print(s);sys.exit()
os.chdir(W);sys.argv=[f]+sys.argv[2:];exec(compile(s,f,'exec'))
