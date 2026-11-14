#!/bin/sh
# Pause the Data Hub runs (they resume when restarted) if /home has under 3 GB free.
while true; do
  avail=$(df -B1G --output=avail /home | tail -1 | tr -d ' ')
  if [ "$avail" -lt 3 ]; then
    echo "$(date -Is) only ${avail} GB free: stopping Data Hub runs"
    ps -eo pid,args | grep -E "datahub/run2?\.sh|datahub-bids\.py --start" | grep -v grep | awk '{print $1}' | xargs -r kill
    exit 0
  fi
  sleep 60
done
