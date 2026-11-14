#!/bin/sh
# Bid notices 2009-2023 and multiple reserve prices of every day with bid data; resumes after errors.
cd /home/lasu/coding/contract-signals
K=~/.cache/contract-signals/korea
for stage in announcements reserves; do
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "=== $stage attempt $attempt $(date -Is)"
    if [ $stage = announcements ]; then
      python3 -I tools/fetch-korea-bid-results.py announcements --start 2009-01-01 --end 2024-01-01 --workers 8 --max-calls 400000 && break
    else
      python3 -I tools/fetch-korea-bid-results.py reserves --days $K/bids-label-days.txt $K/bids-comparison-days.txt $K/bids-calibration-days.txt $K/bids-label-gap-days.txt $K/bids-court-days.txt --workers 8 --max-calls 400000 && break
    fi
    sleep 60
  done
done
echo "=== all done $(date -Is)"
