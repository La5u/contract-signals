#!/bin/bash
# Watcher: loops until prozorro-feed-index ends; stall = fetch.log unchanged 30 min while process is running (not state T).
LOG=/data/contract-signals/cache/ukraine/prozorro-feed-index/fetch.log
while true; do
  out=$(ssh -o ConnectTimeout=20 server "systemctl --user is-active prozorro-feed-index; pid=\$(systemctl --user show -p MainPID --value prozorro-feed-index); ps -o stat= -p \$pid 2>/dev/null; echo \$(( \$(date +%s) - \$(stat -c %Y $LOG) )); tail -1 $LOG" 2>&1)
  state=$(echo "$out" | sed -n 1p); age=$(echo "$out" | sed -n 3p)
  if [ "$state" != active ] && [ "$state" != activating ]; then echo "ENDED: $out"; exit 0; fi
  st=$(echo "$out" | sed -n 2p)
  if [[ "$st" != T* ]] && [[ "$age" =~ ^[0-9]+$ ]] && [ "$age" -gt 1800 ]; then echo "STALL: $out"; exit 1; fi
  sleep 600
done
