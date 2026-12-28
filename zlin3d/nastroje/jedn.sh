bash stop2.sh >/dev/null 2>&1; rm -f srv_kl $1.log; (CAS=2026-06-15T14:00:00+02:00 nohup bash ocima.sh r55.html $1 "$(cat oc76.json)" > $1.log 2>&1 &)
for i in $(seq 27); do grep -q hotovo $1.log 2>/dev/null && break; sleep 4; done; cat $1.log
