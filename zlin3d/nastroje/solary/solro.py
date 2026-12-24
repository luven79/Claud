# zápis štítků: python3 solro.py od do "záporná čísla" -> rlab.json (pořadí podle uloženého sola/poradi.json)
import json,sys,os
S='/tmp/claude-0/s/296628641854/scratchpad/sola/';O=json.load(open(S+'poradi.json'));L=json.load(open(S+'rlab.json')) if os.path.exists(S+'rlab.json') else {}
N={int(v) for v in sys.argv[3].split(',') if v}
for n in range(int(sys.argv[1]),min(len(O),int(sys.argv[2]))):L[str(O[n])]=0 if n in N else 1
json.dump(L,open(S+'rlab.json','w'));print(sum(L.values()),'kladných z',len(L))
