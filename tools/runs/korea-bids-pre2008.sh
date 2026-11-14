#!/bin/sh
# Every bidder of every opening 2000-01-01..2008-07-01 (owner 2026-10-27: all history). Writes to /mnt/data
# (XDG_CACHE_HOME), newest day first; link the day files into ~/.cache/contract-signals/korea/bids/bids/ afterwards.
cd /home/lasu/coding/contract-signals
export XDG_CACHE_HOME=/mnt/data/contract-signals/xdg
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  echo "=== pre2008 attempt $attempt $(date -Is) free $(df -h --output=avail /mnt/data | tail -1)"
  python3 -I tools/fetch-korea-bid-results.py bids --start 2000-01-01 --end 2008-07-01 --workers 12 --page-workers 4 --max-calls 400000 && break
  sleep 120
done
echo "=== pre2008 all done $(date -Is)"
