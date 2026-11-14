#!/bin/sh
# Label days, then comparison days; resumes after errors (files are saved only when complete).
cd /home/lasu/coding/contract-signals
for list in bids-label-days.txt bids-comparison-days.txt; do
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "=== $list attempt $attempt $(date -Is)"
    python3 tools/fetch-korea-bid-results.py bids --days ~/.cache/contract-signals/korea/$list --workers 24 --page-workers 4 --max-calls 400000 && break
    sleep 60
  done
done
echo "=== all done $(date -Is)"
