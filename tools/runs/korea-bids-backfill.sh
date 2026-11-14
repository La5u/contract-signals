#!/bin/sh
# API bid backfill 2019-2023 by opening day, after the CEO download ends.
cd /home/lasu/coding/contract-signals
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  echo "=== backfill attempt $attempt $(date -Is)"
  python3 -I tools/fetch-korea-bid-results.py bids --start 2019-01-01 --end 2021-01-04 --workers 12 --page-workers 4 --max-calls 400000 && break
  sleep 120
done
echo "=== backfill all done $(date -Is)"
