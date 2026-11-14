#!/bin/bash
# Run one fetch job; restart it if its log is silent for 45 min or it fails (up to 30 failures, 5 min apart);
# stop when it finishes (exit 0).
cd /home/lasu/coding/contract-signals || exit 1
name=$1; shift
failures=0
log=~/.cache/contract-signals/korea/bids/$name.log
while true; do
  echo "=== start $(date -Is)" >> "$log"
  python3 tools/fetch-korea-bid-results.py "$@" >> "$log" 2>&1 &
  pid=$!
  while kill -0 $pid 2>/dev/null; do
    sleep 300
    age=$(( $(date +%s) - $(stat -c %Y "$log") ))
    if [ $age -gt 2700 ] && kill -0 $pid 2>/dev/null; then
      echo "=== watchdog: silent ${age}s, restarting $(date -Is)" >> "$log"
      kill $pid; sleep 5; kill -9 $pid 2>/dev/null
      continue 2
    fi
  done
  wait $pid; code=$?
  echo "=== exit $code $(date -Is)" >> "$log"
  failures=$((failures + 1))
  if [ $code -eq 0 ] || [ $failures -ge 30 ]; then exit $code; fi
  sleep 300
done
