#!/bin/sh
# Labelled notices by number (daily quota; rerun tomorrow for the rest), then CEO hashes of every day with bid data.
cd /home/lasu/coding/contract-signals
K=~/.cache/contract-signals/korea
echo "=== by-notice $(date -Is)"
python3 -I tools/fetch-korea-bid-results.py by-notice --notices $K/bids/label-notices.txt --workers 8 --max-calls 400000
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  echo "=== ceos attempt $attempt $(date -Is)"
  python3 -I tools/fetch-korea-bid-results.py ceos --days $K/bids-label-days.txt $K/bids-comparison-days.txt $K/bids-calibration-days.txt $K/bids-label-gap-days.txt $K/bids-court-days.txt --workers 24 --page-workers 4 --max-calls 400000 && break
  sleep 60
done
echo "=== all done $(date -Is)"
