# svr.sh FILE OUTDIR : mapa povrchů celého města shora (co je vidět nahoře), 0,3 m/px
cd /tmp/claude-0/s/296628641854/scratchpad; mkdir -p $2; a=0
while [ $a -lt 700 ]; do sed "s/__A,B=__B/$a,B=$((a+60))/" svrch.js > svrch_.js; bash evz.sh $1 svrch_.js svr.txt; a=$(python3 -I - $2 $a <<'P'
import sys,json,base64
d=sys.argv[1];L,o,t=json.loads(json.loads(open('svr.txt').read()[5:]));json.dump(L,open(d+'/L.json','w'))
for i,j,s in o:open(f'{d}/{i}_{j}.png','wb').write(base64.b64decode(s))
print(int(sys.argv[2])+len(o));print(len(o),t,file=sys.stderr)
P
); echo $a; [ -z "$a" ] && break; done
