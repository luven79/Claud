"""ces80z.py [zapis] – skutečná šířka a osa cyklostezek (z ces80_*.json) -> klíč ox v zlin_sirky.json; vždy vychází ze si_r79.json"""
import json,sys,numpy as np
F='/home/user/Claud/zlin3d/zlin_sirky.json';S=json.load(open('si_r79.json'));J={r[0]:r for r in json.load(open('cest80.json'))};R={r[0]:r for k in range(3) for r in json.load(open(f'ces80_{k}.json'))};ox={e[0]:e for e in S['ox']};D=json.load(open('/home/user/Claud/zlin3d/zlin.json'))['r'];Dn=len(D)
IDS=[592,715,768,785,1075,1120,1264,1321,1329,2005,2415,2447,2537,2639,2691,2840,3019,3245,3510,3719,4324,4513,5663,8274,8652,8751,8796,8977,9388];N={}
for i in IDS:
    c,w,L,C=R[i][1:];p=np.array(J[i][4],float).reshape(-1,2);d=np.hypot(*np.diff(p,axis=0).T);p=p[np.r_[True,d>.05]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    q=[(k*16+8,x[1]-x[0]-.15,(x[0]+x[1])/2) for k,x in enumerate(C) if x and x[3]>.72 and 1.6<x[1]-x[0]<6.6]
    if not q:continue
    q=np.array(q);md=np.median(q[:,1]);k=(np.abs(q[:,1]-md)<1.3)&(np.abs(q[:,2]-np.median(q[:,2]))<1.1);q=q[k]
    W=float(np.clip(np.median(q[:,1]),2.2,6));
    # měření oříznuté korunami dává úzký pruh; osu brát jen z měření blízkých celkové šířce
    g=q[np.abs(q[:,1]-W)<.6];g=g if len(g) else q;off=np.convolve(np.r_[g[0,2],g[:,2],g[-1,2]],[.25,.5,.25],'valid')
    if np.abs(off).max()<.3:off[:]=0
    f=lambda t:np.interp(t,g[:,0],off)*np.clip(np.minimum(t,s[-1]-t)/6+.25,0,1)
    t=np.unique(np.r_[s,np.arange(8,s[-1]-4,16),[min(6,s[-1]/2),max(s[-1]-6,s[-1]/2)]].round(2));t=t[np.r_[True,np.diff(t)>.7]]
    if off.any()==0:t=s
    x=np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])];u=np.c_[np.interp(t+2,s,p[:,0])-np.interp(t-2,s,p[:,0]),np.interp(t+2,s,p[:,1])-np.interp(t-2,s,p[:,1])];u/=np.maximum(np.hypot(*u.T),1e-6)[:,None];o=f(t);x=x+np.c_[-u[:,1]*o,u[:,0]*o]
    N[i]=[round(W,1),x.round(2).reshape(-1).tolist()];print(i,'w',round(W,1),'posun',off.round(1).tolist()[:8],len(g),'/',len(C))
N[2639][0]=3.5
json.dump(N,open('ces80_n.json','w'))
def rozdel(l,m):
    p=np.array(l).reshape(-1,2);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];x=[np.interp(m,s,p[:,k]) for k in(0,1)];return [np.vstack([p[s<m-.5],[x]]).round(2).reshape(-1).tolist(),np.vstack([[x],p[s>m+.5]]).round(2).reshape(-1).tolist()]
if len(sys.argv)>1:
    for i,(w,l) in N.items():
        if i==2840:continue
        if i in ox:e=ox[i];e[4]=w;e[5]=[l] if len(e[5])<2 else e[5]
        else:p0=J[i][4][:2] if i>=Dn else D[i][3][:2];S['ox'].append([i,p0[0],p0[1],0,w,[l]])
    S['cb']=[c for c in S['cb'] if c!='d1120'];    S['ox'].append([2840,D[2840][3][0],D[2840][3][1],0,[3.2,4.8],rozdel(N[2840][1],196)]);S['bs']=[[592,1],[768,1],[785,1],[1120,1],[1075,1]]
    json.dump(S,open(F,'w'),separators=(',',':'),ensure_ascii=False);print('zapsáno',len(S['ox']))
