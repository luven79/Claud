# memd3.sh SOUBOR DATA JMENO: paměť po vteřině (renderer/gpu/ostatní MB)
cd /tmp/claude-0/s/296628641854/scratchpad; (DATA=$2 FILE=$PWD/$1 VIEWS='[["ld",300,-300,0,60,-0.35]]' timeout 240 node lesd2.js > ldd_$3.log 2>&1; echo kod $? >> ldd_$3.log) & t=0; sleep 2
while pgrep -f lesd2.js >/dev/null; do ps -eo rss,args | awk -v t=$t '/headless/&&!/awk/{if($0~/type=renderer/)r+=$1;else if($0~/gpu-process/)g+=$1;else o+=$1}END{printf "%d:%d/%d/%d ",t,r/1024,g/1024,o/1024}'; sleep 2; t=$((t+2)); done; echo; grep -aE "^ld|^kod" ldd_$3.log
