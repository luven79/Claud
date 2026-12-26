# výběr ploch: osluněný asfalt, rozumná šířka -> asfs.json (indexy do asfo.json)
import json
S='/tmp/claude-0/s/296628641854/scratchpad/';R=json.load(open(S+'asfo.json'))
I=[i for i,r in enumerate(R) if r[3]>=.45 and (r[2]>1 and r[5]>.35 or r[1]>=8 and r[5]>=.7 and r[3]<=5)]
json.dump(I,open(S+'asfs.json','w'));print(len(I),'ploch',round(sum(R[i][1] for i in I)),'m2, čáry',round(sum(R[i][2] for i in I)),'z',round(sum(r[2] for r in R)))
