"""strv4_*.txt (vše vykreslené nad půdorysy, 1 m) -> .pkl {budova: (styl, [x,z,výška dm])}"""
import json,sys,base64,pickle,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';t=json.loads(open(S+sys.argv[1]+'.txt').read()[5:]);nb,st,o=t.split('|');st=dict((int(q.split(' ')[0]),q.split(' ',1)[1]) for q in st.split(','));TW=-(-11260//64);P=[]
for q in o.split(';'):
    k,b=q.split(':');k=int(k);u=np.frombuffer(b''.join(base64.b64decode(b[i:i+10920]) for i in range(0,len(b),10920)),'u2').reshape(-1,3).astype('i4');a=u[:,0];P.append(np.stack([k%TW*64+(a&63)-7260,k//TW*64+(a>>6)-6805,u[:,2]-5000,u[:,1]],1))
P=np.concatenate(P);P=P[np.argsort(P[:,3],kind='stable')];i,s=np.unique(P[:,3],return_index=True);R={int(a):(st.get(int(a),''),p[:,:3]) for a,p in zip(i,np.split(P,s[1:]))};R={a:p for a,p in R.items() if len(p[1])>=(12 if a>0 else 0)};pickle.dump(R,open(S+sys.argv[1]+'.pkl','wb'));print(len(R),'budov',len(P),'bodů')
