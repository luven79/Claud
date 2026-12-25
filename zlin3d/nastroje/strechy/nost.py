import json,pickle,math,numpy as np
ns={};exec(open('chst0.py').read(),ns);dsm=ns['dsm'];G0=np.load('t5/G0.npy')
D={q[0]:q for q in json.loads(json.loads(open('dum60.txt').read()[5:]))}
def mrect(r):
    r=np.array(r).reshape(-1,2);best=None
    for j in range(len(r)):
        a,b=r[j],r[(j+1)%len(r)];L=np.hypot(*(b-a))
        if L<.5:continue
        u=(b-a)/L;p=r@u;q=r@np.array([-u[1],u[0]]);A=(p.max()-p.min())*(q.max()-q.min())
        if best is None or A<best[0]:best=(A,u,p.min(),p.max(),q.min(),q.max())
    return best
def pt(m,a,b):return np.array([a*m[1][0]-b*m[1][1],a*m[1][1]+b*m[1][0]])
if __name__=='__main__':
    M=pickle.load(open('strv4_60.pkl','rb'));NO=[];YES=[]
    for i,d in D.items():
        if d[2]!='panelak' or i not in M:continue
        m=mrect(d[1][0]);l=np.array(M[i][1],float).reshape(-1,3);v=np.asarray(dsm(l[:,0]+.5,l[:,1]+.5),float);med=np.nanmedian(v)
        g=G0[int(np.clip((l[0,1]+6800)/2,0,G0.shape[0]-1)),int(np.clip((l[0,0]+7250)/2,0,G0.shape[1]-1))]
        if med-g<14:continue
        pc,qc=(m[2]+m[3])/2,(m[4]+m[5])/2;P=np.array([pt(m,pc+a,qc+b) for a in(-2,-1,0,1,2) for b in(-1.2,0,1.2)]);w=np.asarray(dsm(P[:,0],P[:,1]),float)
        (YES if np.nanmedian(w)-med>1.3 else NO).append(i)
    print(len(YES),len(NO));json.dump(NO,open('nost.json','w'));print(NO)
