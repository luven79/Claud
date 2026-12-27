# kontrola: chyba proti laseru na půdorysu původní budovy před a po
import json,pickle,numpy as np
S='/tmp/claude-0/s/296628641854/scratchpad/';ns={};exec(open(S+'chst0.py').read(),ns);dsm=ns['dsm'];A=pickle.load(open(S+'strv4_71a.pkl','rb'));B=pickle.load(open(S+'strv4_71.pkl','rb'));T={}
for i,(st,a) in B.items():
    for x,z,h in a.tolist():T[x,z]=max(h,T.get((x,z),-1e4))
V=[]
for i in json.load(open(S+'cast2i.json')):
    a=A[i][1];n=np.array([T.get((x,z),np.nan) for x,z,_ in a.tolist()])/10;y=np.asarray(dsm(a[:,0]+.5,a[:,1]+.5),float);e=lambda h:float(np.nanmean(np.minimum(abs(h-y),6)));e0,e1=e(a[:,2]/10),e(n);bad=e1>e0-.05 or np.isnan(n).mean()>.03
    if bad:V.append(i)
    print(i,A[i][0],round(e0,2),round(e1,2),int(np.isnan(n).sum()),'ŠPATNĚ' if bad else '',end=' | ')
json.dump(V,open(S+'cast2v.json','w'));print('\nvyřadit',V)
