def zapis(H1,C,ce,ri,bo):
    """výšková síť 10 m do PNG a buňky 5 m: tři pixely na buňku (odstup indexu, střed, hrana vpravo, hrana dole; cm od průměru rohů)"""
    GM,GN=H1.shape;H1=np.round(H1*100)/100;mc=(H1[:-1,:-1]+H1[:-1,1:]+H1[1:,:-1]+H1[1:,1:])/4;q=lambda v:np.clip(np.round(v*100),-32000,32000).astype(int)+32768
    V=[q(ce-mc),q(ri-(H1[:-1,1:]+H1[1:,1:])/2),q(bo-(H1[1:,:-1]+H1[1:,1:])/2)]
    ix=np.flatnonzero(C.ravel());J,I=np.divmod(ix,GN-1);a=J*GN+I;da=np.diff(a,prepend=0);assert da.max()<65536
    c=[da>>8,da&255]
    for v in V:v=v.ravel()[ix];c+=[v>>8,v&255]
    px=np.stack(c+[da*0],1).astype('u1').reshape(-1,3);w=1023;n=-(-len(px)//w);px=np.vstack([px,np.zeros((n*w-len(px),3),'u1')]).reshape(n,w,3);Image.fromarray(px).save(Z+'zlin_teren5.png',optimize=True)
    A=np.array(Image.open(S+'t5/vysky0.png').convert('RGB')).astype(int);B=np.array(Image.open(S+'t5/zvysky0.png').convert('RGB')).astype(int)
    def en(F,Q):
        v=np.round(F*100).astype(int)+32768;Q=Q.copy();Q[...,0]=v>>8;Q[...,1]=v&255;return Q
    A[:GM]=en(H1[:,376:],A[:GM]);B[:GM,:377]=en(H1[:,:377],B[:GM,:377]);Image.fromarray(A.astype('u1')).save(Z+'zlin_vysky.png',optimize=True);Image.fromarray(B.astype('u1')).save(Z+'zlin_zapad_vysky.png',optimize=True)
    import os;print('buněk',len(ix),{f:os.path.getsize(Z+f) for f in('zlin_teren5.png','zlin_vysky.png','zlin_zapad_vysky.png')})
