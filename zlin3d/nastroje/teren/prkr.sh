# prkr.sh "s0,o0,s1,o1 …" -> pkr.out
rm -f pkr.txt pkr.out; python3 prkr.py $1; [ r55k.html -nt r55.html ] || sed 's/this\.array=null/0/g' r55.html > r55k.html
DEV="iPhone 13 landscape" bash evz.sh r55k.html pkr.js pkr.txt
python3 -c "
import json
for q in json.loads(json.loads(open('pkr.txt').read()[5:])):print(q[0],q[1],q[2],q[3],*q[4])" > pkr.out; echo KONEC
