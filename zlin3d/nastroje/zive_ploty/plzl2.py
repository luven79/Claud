import json,numpy as np
from scipy.spatial import cKDTree
G='''33 64 67 75 76 85 89 102 113 124 132 148 153 164 165 171 173 176 185 187 188 190 194 200 202 212 215 222 238 242 246 247 248 250 251 259 264 272 280 281 299 304 307 309
329 342 344 350 351 354 355 358 377 378 384 386 396 401 410 414 421 423 426 428 429 433 436 445 464 467 470 472 475 492 506 518 527 531 533 542 545 546 549 552 553 554 559 570 572 576 579 583 585 586 587 588 592 600 601 606 617 618 632 641 644 648'''
Z=json.load(open('zple.json'));F='/home/user/Claud/zlin3d/zlin_zahrady.json';J=json.load(open(F))
def hus(l):
    P=np.array(l,float).reshape(-1,2)/10;return np.vstack([a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))/.5)))[:,None] for a,b in zip(P[:-1],P[1:])])
n=0
for i in map(int,G.split()):
    t=cKDTree(np.vstack([hus(l[1:]) for l in J['zp']]))
    if np.mean(t.query(hus(Z[i][1:]))[0]<1.6)<.35:J['zp'].append(Z[i]);n+=1
K=np.array(J['k']).reshape(-1,3);m=cKDTree(np.vstack([hus(l[1:]) for l in J['zp']])).query(K[:,:2]/10)[0]>1.1;J['k']=K[m].ravel().tolist()
print('přidáno',n,'celkem',len(J['zp']),'keřů pryč',(~m).sum());json.dump(J,open(F,'w'),separators=(',',':'))
