import json,pickle,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];A=pickle.load(open(S+'strv4_71o.pkl','rb'));B=pickle.load(open(S+'strv4_71.pkl','rb'));T={}
for i,(st,a) in B.items():
    for x,z,h in a.tolist():T[x,z]=max(h,T.get((x,z),-1e4))
I=sorted({int(k) for k in json.load(open(S+'orez.json'))}|{q[-1] for q in json.load(open(S+'nadst.json'))}|{7843,7846,2946,2947})
for i in I:
    a=A[i][1];n=np.array([T.get((x,z),np.nan) for x,z,_ in a.tolist()])/10;y=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);e=lambda h:float(np.nanmean(np.minimum(abs(h-y),6)));e0,e1=e(a[:,2]/10),e(n);print(i,A[i][0],round(e0,2),round(e1,2),'ŠPATNĚ' if e1>e0-.05 else '',end=' | ')
