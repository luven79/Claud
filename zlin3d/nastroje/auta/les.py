# Lešetín V: pruh stání až k rohu, chodník 1,3 m, auto na snímku (721.2,-122.2)
import json
Z='/home/user/Claud/zlin3d/';S=json.load(open(Z+'zlin_sirky.json'));r=S['pp'][298][1]
k=[j for j in range(0,len(r),2) if r[j]==723.06 and r[j+1]==-125.03]
if k and r[k[0]+2]==719.47:r[k[0]+2:k[0]+2]=[722.76,-115.2,719.2,-115.2,719.28,-120]
if not any(q[0]==4289 for q in S['ox']):S['ox'].append([4289,719.2,-113.6,0,1.3,[[718.5,-113.6,718.55,-117,718.75,-122,719.0,-128,719.2,-135,719.5,-145,719.65,-148.43]]])
json.dump(S,open(Z+'zlin_sirky.json','w'),separators=(',',':'))
A=json.load(open(Z+'zlin_auta.json'));a=A['a']
for j in range(0,len(a),4):
    if abs(a[j]-7203)<12 and abs(a[j+1]+1169)<4:a[j]=7209;a[j+1]=-1171
if not any(abs(a[j]-7212)<9 and abs(a[j+1]+1222)<20 for j in range(0,len(a),4)):a+=[7212,-1222,92,2]
json.dump(A,open(Z+'zlin_auta.json','w'),separators=(',',':'));print(len(a)//4)
