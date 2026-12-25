p=$(pgrep -f "^node srv2.js"); [ -n "$p" ] && { pkill -TERM -P $p; sleep 1; kill -9 $p; }; true
