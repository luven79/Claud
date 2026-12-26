# zápis vybraných ploch do zlin_sirky.json (klíč av: [třída, polygon]); základ vždy ze zálohy
import json
S='/tmp/claude-0/s/296628641854/scratchpad/';F='/home/user/Claud/zlin3d/zlin_sirky.json'
q=json.load(open(S+'zaloha65/zlin_sirky.json'));R=json.load(open(S+'asfo.json'));C={c[0]:c[1] for c in json.loads(json.loads(open(S+'cst2.txt').read()[5:]))}
q['av']=[[C[R[i][0]],R[i][4]] for i in json.load(open(S+'asfs.json'))]
json.dump(q,open(F,'w'),separators=(',',':'),ensure_ascii=False);print(len(q['av']),sum(len(p) for _,p in q['av'])//2,'bodů')
