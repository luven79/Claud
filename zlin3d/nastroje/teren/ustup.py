"""Přetahování cest: okrajový pás jedné cesty nesmí určovat výšku uvnitř skutečné šířky druhé cesty; na překryvu dvou skutečných cest platí důležitější.
Mezi avp.py a teren5.py; upravuje pas.npz (body, které ustoupí, se jen označí (klíč U = uvnitř skutečné šířky), sloučí je slouc.py)."""
import json,numpy as np
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/296628641854/scratchpad/';p_=np.load(S+'pas.npz');p={k:p_[k] for k in p_.files};nav=int(p['av']) if 'av' in p else len(p['X'])
W=np.array([l[1] for l in json.load(open(S+'pasL.json'))]);X,Z,Y,V,K,I,N=[p[k] for k in'XZYVKIN'];n=len(X);w=np.full(n,3.);l=I<len(W);w[l]=W[I[l]];uv=(abs(N)<=w/2+.15)|~l   # uvnitř skutečné šířky
p['U']=uv
np.savez(S+'pas.npz',**p)
