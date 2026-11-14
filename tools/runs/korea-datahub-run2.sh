#!/bin/sh
# Data Hub weeks 2019-2023 (retries failed weeks on rerun).
cd /home/lasu/coding/contract-signals
for attempt in 1 2 3 4 5; do
  echo "=== datahub attempt $attempt $(date -Is)"
  python3 -u tools/fetch-korea-datahub-bids.py --start 2008-07-01 --end 2014-01-01 --workers 2 && break
  sleep 300
done
echo "=== datahub all done $(date -Is)"
