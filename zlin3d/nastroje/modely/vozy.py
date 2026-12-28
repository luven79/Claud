"""vozy.py – dodávka, skříňový náklaďák a městské kolo z balíku munim-maps-vehicles (Apache-2.0) → zlin_vozy.bin (poloha int16 mm/2.. , normála int8, barva u8)"""
import sys;S='/tmp/claude-0/s/296628641854/scratchpad/';sys.path.insert(0,S+'modely')
from glb import *;import json,struct
H=[];B=b''
s=lambda c:np.where(np.array(c)<=.0031308,np.array(c)*12.92,1.055*np.power(np.maximum(c,1e-9),1/2.4)-.055)
for k in('van-delivery','truck-box','bike-city'):
    J,D=dily(S+f'npmm/munim-maps-vehicles/package/glb/{k}.glb');P=[];N=[];C=[];I=[];b=0;mm={}
    for d in D:
        n=str(d['m'].get('name','')).lower();c=(lambda v:np.power(np.array(v,float),.8))(d['m'].get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3]);mm[n]=(mm.get(n,(0,))[0]+len(d['I'])//3,tuple(np.round(c,2)));a=255
        if n=='wood' or (n=='indicator' and k=='van-delivery'):
            t=d['V'][d['I'].reshape(-1,3)][...,1].min(1);d['I']=d['I'].reshape(-1,3)[(t<2.2)&(n!='wood')].ravel()
        if 'headlight' in n:c=(.93,.95,.97)
        elif 'taillight' in n or 'tail' in n:c=(.70,.06,.06)
        elif 'paint' in n:a=0 if n in('paint','bodypaint','paint_body') else 255
        elif 'glass' in n:c=(.08,.10,.12)
        P.append(d['V']);N.append(d['N']);C.append(np.tile(np.r_[np.array(c)*255,a],(len(d['V']),1)));I.append(d['I']+b);b+=len(d['V'])
    P=np.concatenate(P);N=np.concatenate(N);C=np.concatenate(C);I=np.concatenate(I);P[:,1]-=P[:,1].min();P[:,0]-=(P[:,0].min()+P[:,0].max())/2;P[:,2]-=(P[:,2].min()+P[:,2].max())/2
    q=np.c_[np.round(P*2000),np.round(N*120),np.round(C)].astype(int);u,ix=np.unique(q,axis=0,return_inverse=True);I=ix.ravel()[I];print(k,len(I)//3,len(u),P.min(0).round(2),P.max(0).round(2),mm)
    R=np.zeros(len(u),dtype=[('p','<i2',4),('n','i1',4),('c','u1',4)]);R['p'][:,:3]=u[:,:3];R['n'][:,:3]=u[:,3:6];R['c']=u[:,6:10];H.append([k,len(B),len(u),len(B)+len(u)*16,len(I)]);w='<u2' if len(u)<65536 else '<u4';B+=R.tobytes()+I.astype(w).tobytes();B+=b'\0'*(-len(B)%4)
h=json.dumps(H).encode();h+=b' '*(-len(h)%4);open(S+'modely/zlin_vozy.bin','wb').write(b'VOZY'+struct.pack('<I',len(h))+h+B);print(len(B)/1e6)
