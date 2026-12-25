# evz.sh FILE skript.js vystup: server zůstává běžet (rychlé opakování)
cd /tmp/claude-0/s/296628641854/scratchpad; pgrep -f "node srv2.js" >/dev/null || { rm -f srv_in.json; nohup node srv2.js >/dev/null 2>&1 & sleep 2; }
EVAL="$(cat $2)" timeout 230 bash v2.sh $1 "${V:-[]}" >/dev/null 2>&1; grep -a '^EVAL ' srv_out.txt > $3; grep -av "^EVAL" srv_out.txt | grep -a "rror\|CHYBA" | cut -c1-300 | head -3; ls -la $3
