from tb3 import *
def faze(s,g,a,b,D,P):
    i=(s>=a)&(s<=b);best=(-9,0)
    for f in np.arange(0,P,.2):
        on=((s[i]-f)%P)<D
        if on.any() and (~on).any():
            v=np.nanmedian(g[i][on])-np.nanmedian(g[i][~on]);best=max(best,(v,f))
    return best
if __name__=='__main__':
    for k in 'NJV':
        s,e,g,_=cesta(k);print(k)
        for a in range(int(s[0]),int(s[-1])-20,12):
            i=(s>=a)&(s<=a+24);v9,f9=faze(s,g,a,a+24,3,9);v4,f4=faze(s,g,a,a+24,3,4.5);v2,f2=faze(s,g,a,a+24,1.5,3);print(f'{a}: med {np.median(g[i]):.3f} p9 {v9:.3f}@{f9:.1f} p4.5 {v4:.3f}@{f4:.1f}',end=' | ')
        print()
