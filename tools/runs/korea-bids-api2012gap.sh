#!/bin/sh
# API bid backfill for the opening days after the missing Data Hub week 2012-10-29.
cd /home/lasu/coding/contract-signals
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  echo "=== api2012gap attempt $attempt $(date -Is)"
  python3 -I tools/fetch-korea-bid-results.py bids --start 2012-10-29 --end 2012-12-30 --workers 8 --page-workers 4 --max-calls 400000 && break
  sleep 120
done
echo "=== api2012gap all done $(date -Is)"
