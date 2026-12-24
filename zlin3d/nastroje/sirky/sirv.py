# vyhodnocení řezů (sir.npz): okraj zpevněné plochy vlevo/vpravo po 10 m -> sirv.json {klíč:[[s,L,R],...]}; záporný posun = vlevo (−normála)
import json,numpy as np,collections
S='/tmp/claude-0/s/296628641854/scratchpad/';A=np.load(S+'sir.npz');kn,gn,k,s=A['kn'],A['gn'],A['k'],A['s'];O=np.arange(-10,10.01,.25);mid=40
st=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]);en=np.r_[st[1:],len(k)];out={}
for a,b in zip(st,en):
    kk=str(k[a]);n=b-a;L=[]
    for w0 in range(0,n,5):
        i0,i1=a+max(0,w0-2),a+min(n,w0+7);N=kn[i0:i1].sum(0);G=gn[i0:i1].sum(0);fr=np.where(N>=max(2,.3*(i1-i0)),G/np.maximum(N,1),np.nan);e=[]
        for sg in(-1,1):
            v=fr[mid::sg][:41];r=None;ne=0
            for q in range(3,38):
                w=v[q:q+4];u=w[~np.isnan(w)]
                if len(u)>=3 and u.mean()>.6 and v[q]>.5:r=q*.25;break
            un=np.isnan(v[:(int(r/.25) if r else 41)]).mean()
            e.append([r,round(float(un),2)])
        L.append([round(float(s[a+min(n-1,w0+2)]),1),e[0][0],e[1][0],e[0][1],e[1][1]])
    out[kk]=L
json.dump(out,open(S+'sirv.json','w'))
