import json,numpy as np
C=json.load(open('baz/kv.json'))
S="""5 12 13 15 16 17 19 21 23 24 26 27 31 35 37 38 42 43 44 45 46 48 49 52 57 58 59 64 70 72 74 76 77 78 79 81 83 84 86 88 89 94 97 101 102 106 107
108 112 113 114 116 118 119 121 122 123 124 132 133 135 137 138 140 141 146 148 150 154 158 162 165 166 167 168 170 174 177 179 180 181 183 184 185 186 187 190 197 198 199 201 202 206 207 212 213
219 220 223 224 227 231 233 239 240 243 250 251 252 254 256 257 258 259 260 261 265 272 275 280 281 285 287 288 289 297 300 301 302 303 304 305 307 313 315 319 321 322 323
330 340 344 346 347 352 353 356 358 359 360 364 367 369 372 378 384 396 397 398 400 411 414 422 427 429 430
435 436 437 443 444 450 463 473 476 477 481 490 494 495 497 498 500 501 502 504 507 509 511 521 524 535 536
541 542 543 555 563 564 568 570 573 574 580 581 585 591 592 595 605 606 614 620 621 622 624 625 642
653 656 664 671 677 681 685 686 689 691 693 695 697 698 699 700 702 705 708 712 715 723 725 727 728 732 740 749 754"""
S+=" "+open('baz/k7.txt').read()
I=sorted({int(v) for v in S.split()});print(len(I))
import sys;from collections import Counter
sys.path.insert(0,'.')
c0='src=open("chst0.py").read()';src=open('chst0.py').read();a=src.index('N=1250;c={}');b=src.index('gr=lambda');import os;ns={'np':np,'os':os,'S':'/tmp/claude-0/s/296628641854/scratchpad/'};exec(src[a:b],ns);dsm=ns['dsm']
O=[];from scipy import ndimage as nd;OR=None;import osy73m as M;M.init()
for i in I:
    x,z,ar,a1,a2,an,f,pr,col,dz,da=C[i]
    o9=np.arange(-9,9,.1);XX,ZZ=np.meshgrid(x+o9,z+o9);W=np.nan_to_num(np.asarray(M.smp(XX,ZZ)).astype(np.float32));W=nd.gaussian_filter(W,(1.2,1.2,0));R_,G_,B_=W[...,0],W[...,1],W[...,2]
    m=(B_>80)&(B_>R_*1.22)&(G_>R_*1.08)&(B_>G_*.9)&(np.maximum(G_,B_)-R_>22);m=nd.binary_opening(m,iterations=3);l,n=nd.label(m);k=l[70:110,70:110];k=np.bincount(k[k>0]).argmax() if (k>0).any() else 0
    q=nd.binary_fill_holes(l==k) if k else nd.binary_dilation(np.hypot(XX-x,ZZ-z)<np.sqrt(ar/3.14));yy,xx=np.nonzero(q);p=np.stack([XX[yy,xx],ZZ[yy,xx]],1);ar=len(p)/100
    best=None
    for t in np.arange(0,np.pi/2,np.pi/60):
        u=p@[np.cos(t),np.sin(t)];v=p@[-np.sin(t),np.cos(t)];e=(np.ptp(u),np.ptp(v))
        if best is None or e[0]*e[1]<best[0]:best=(e[0]*e[1],t,e,(u.max()+u.min())/2,(v.max()+v.min())/2)
    _,t,(e1,e2),cu,cv=best;fl=ar/best[0];x,z=round(float(cu*np.cos(t)-cv*np.sin(t)),1),round(float(cu*np.sin(t)+cv*np.cos(t)),1);a1,a2,an=float(e1),float(e2),round(float(t),2)
    if a1<a2:a1,a2,an=a2,a1,round(an+np.pi/2,2)
    kr=a1/a2<1.17 and fl<.86;ov=not kr and fl<.83
    # vyska hladiny nad okolim z laseru
    t=np.linspace(0,6.283,17)[:-1];r=max(a1,a2)/2+2.2
    try:
        w=float(np.median(dsm(np.array([x-.75+q for q in(-.5,0,.5)]),np.array([z+.35]*3))));g=float(np.percentile(dsm(x-.75+r*np.cos(t),z+.35+r*np.sin(t)),25));h=round(max(0,min(1.3,w-g)),1)
    except Exception as e:h=0;print(e)
    if kr:
        d=round(float(2*np.sqrt(ar/np.pi)),1);O.append([x,z,d,d,0,1,h if h>.4 else(.9 if d<5 else h)])
    else:
        O.append([x,z,round(a1,1),round(a2,1),an,2 if ov else 0,h])
O=[o for i,o in enumerate(O) if i not in(10,18,109,215,232,241,243)]
print(Counter(o[5] for o in O),'vyska>.5',sum(o[6]>.5 for o in O));json.dump(O,open('baz/nove.json','w'));print(O[:8])
if len(sys.argv)>1:
    p='/home/user/Claud/zlin3d/zlin_zahrady.json';d=json.load(open(p));base='zebt/zah_b_r83.json'
    if not os.path.exists(base):json.dump(d['b'],open(base,'w'))
    d['b']=json.load(open(base))+O+json.load(open('baz/rucne.json'));json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('zapsano',len(d['b']))
