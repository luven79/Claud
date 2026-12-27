import json
S='/tmp/claude-0/s/296628641854/scratchpad/';P='/home/user/Claud/zlin3d/zlin_casti.json';L=json.load(open(S+'zaloha71/zlin_casti.json'));assert 0 not in L
V=json.load(open(S+'cast2v.json')) if __import__('os').path.exists(S+'cast2v.json') else [];C=[q for q,i in zip(json.load(open(S+'cast2.json')),json.load(open(S+'cast2i.json'))) if i not in V]
json.dump(L+[0]+C,open(P,'w'),separators=(',',':'));print(len(C),'vyřazeno',len(V))
