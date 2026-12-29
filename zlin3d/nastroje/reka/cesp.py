import json,collections
o=json.loads(json.loads(open('/tmp/claude-0/s/296628641854/scratchpad/ces.txt').read().strip()[5:]))
print('pod hladinou',len(o['c']),o['c'][:30]);print('budovy',len(o['b']),o['b'][:40])
c=collections.defaultdict(list)
for w in o['w']:c[(w[0],w[1])].append(w[2:])
print('v řece bez mostu',len(c));[print(k,len(v),v[0],v[-1]) for k,v in list(c.items())[:70]]
