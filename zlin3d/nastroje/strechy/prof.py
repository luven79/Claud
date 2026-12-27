"""prof.py x z yaw_osy délka šířka krok: výšky DSM nad rovinou (řádky napříč, sloupce podél)"""
import sys,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm']
x,z,ux,uz,L,W,st=map(float,sys.argv[1:8]);n=np.hypot(ux,uz);ux/=n;uz/=n
for d in np.arange(-W/2,W/2+.1,st):print('%6.1f'%d,' '.join('%5.1f'%float(dsm(np.array([x+ux*s-uz*d]),np.array([z+uz*s+ux*d]))[0]) for s in np.linspace(-L/2,L/2,15)))
