# zonm.sh SOUBOR VYSTUP : výška modelu ve všech bodech rovných ploch (t5/zona.npy)
python3 - <<'P'
import numpy as np,base64
S='/tmp/claude-0/s/296628641854/scratchpad/'
z=np.load(S+'t5/zona.npy');j,i=np.nonzero(z);np.save(S+'t5/zonp.npy',np.c_[j,i]);k=j.astype('i8')*5625+i;d=np.diff(k,prepend=0);b=np.flatnonzero(d>1);b=np.r_[0,b] if b[0] else b
st=d[b].copy();ln=np.diff(np.r_[b,len(k)]);v=np.minimum
# běhy: mezera od konce předchozího, délka; 3+1 bajty
pe=np.r_[0,k[b][:-1]+ln[:-1]];ga=k[b]-pe
o=[]
for g,l in zip(ga,ln):
    while l>255:o.append((g,255));g=0;l-=255
    o.append((g,l))
o=np.array(o);by=np.stack([o[:,0]>>16,o[:,0]>>8&255,o[:,0]&255,o[:,1]],1).astype('u1');n=22000;q=0;p0=0
for m in range(0,len(by),n):
    B=base64.b64encode(by[m:m+n].tobytes()).decode();start=int(o[:m].sum())
    open(S+f'zq{q}.js','w').write("(()=>{const b=atob('"+B+"');let k="+str(start)+";const o=[];for(let a=0;a<b.length;a+=4){k+=b.charCodeAt(a)<<16|b.charCodeAt(a+1)<<8|b.charCodeAt(a+2);for(let l=b.charCodeAt(a+3);l--;k++)o.push(Math.round(H0(k%5625*2-7249,Math.floor(k/5625)*2-6799)*100))}const c=new Uint8Array(new Int16Array(o).buffer);let s='';for(let k=0;k<c.length;k+=8192)s+=String.fromCharCode.apply(null,c.subarray(k,k+8192));return btoa(s)})()");q+=1
print('částí',q);open(S+'zq.n','w').write(str(q))
P
n=$(cat zq.n); for((q=0;q<n;q++)); do bash evz.sh $1 zq$q.js $2.$q >/dev/null; done; bash stop2.sh
