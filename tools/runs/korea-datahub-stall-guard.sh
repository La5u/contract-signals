#!/bin/sh
# Restart both Data Hub runs if no week was saved for 45 minutes (browsers sometimes hang all at once).
D=/home/lasu/.cache/contract-signals/korea/datahub
while true; do
  sleep 300
  ps -eo args | grep -q "[d]atahub-bids.py --start" || continue
  if [ -z "$(find "$D" -maxdepth 1 -name '*.csv.gz' -mmin -45 | head -1)" ]; then
    echo "$(date -Is) no week saved in 45 min: restarting"
    ps -eo pid,args | grep -E "datahub/run2?\.sh|datahub-bids\.py --start|chromium-browser" | grep -v grep | awk '{print $1}' | xargs -r kill
    sleep 10
    rm -f "$D"/*.part "$D"/tmp/*
    nohup "$D/run.sh" >> "$D/run.log" 2>&1 &
    nohup "$D/run2.sh" >> "$D/run2.log" 2>&1 &
    sleep 1200   # give the restart time to save a week
  fi
done
