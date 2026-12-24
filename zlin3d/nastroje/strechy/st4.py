from st3 import *
n=[];V=np.array(I2.open('/home/user/Claud/zlin3d/zlin_vysky.png').convert('RGB'))
def mrt(i):
    if i>=15000:return None
    a,g,k=map(int,V[1462+i//375,376+i%375]);return (g>>4,round((a+(g&15)*256)/10-100,1),k/200)
if __name__=='__main__':
    for i,(top,med,A) in Rm.items():
        if A>80 and 3<top-med<3.8:
            m=meas(i)
            if m[3]<med+1.6:n.append((A,i,K[i],round(top-med,1),m[3]-med))
    print(len(n));
    for t in sorted(n)[::-1][:70]:print(t,end=' ')
    print()
    for i in (5965,6124,5969,5968,11272,3598,7589,2080,7586,14670,2758,9712,9716,14169,944,1058,11818,14130,12414,12599,14371,14114,1657):print(i,Rm[i],meas(i),mrt(i))
