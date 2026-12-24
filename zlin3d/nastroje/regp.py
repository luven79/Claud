import json,sys,os
s=open('/home/user/Claud/zlin3d/build_domy.py').read();os.chdir('/tmp/claude-0/s/296628641854/scratchpad/'+os.environ['WD'])
a=s.index("    import json,subprocess");b=s.index("    os.makedirs('cuzkv'");src='\n'.join(l[4:] for l in s[a:b].split('\n'))
src=src.replace("-3500+7500*a/n,-3500+7500*(a+1)/n","XA+XW*a/n,XA+XW*(a+1)/n").replace("-6800+10000*b/n,-6800+10000*(b+1)/n","ZA+ZW*b/n,ZA+ZW*(b+1)/n")
XA,XW,ZA,ZW=map(float,os.environ['BB'].split(','));exec(src)
for p in sys.argv[1].split(','):s,l,n=p.split(':');vrstva(s,int(l),int(n))
