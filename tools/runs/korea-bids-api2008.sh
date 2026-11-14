#!/bin/sh
# API bid backfill 2008-07-01..2010-08-02 by opening day (Data Hub exports are being cancelled).
cd /home/lasu/coding/contract-signals
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  echo "=== api2008 attempt $attempt $(date -Is)"
  python3 -I tools/fetch-korea-bid-results.py bids --start 2008-07-01 --end 2010-08-02 --workers 12 --page-workers 4 --max-calls 400000 && break
  sleep 120
done
echo "=== api2008 all done $(date -Is)"
