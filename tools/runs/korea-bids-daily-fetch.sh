#!/bin/sh
# Daily top-up under the development quota (1,000 calls per operation, reset 00:00 KST = 17:00 CEST):
# labelled notices by number, then notice windows 2009-2023, then reserve prices of every day with bid data.
# Each stage stops an operation at its limit and resumes the next day; harmless once everything is saved.
cd /home/lasu/coding/contract-signals
K=~/.cache/contract-signals/korea
F="python3 -I tools/fetch-korea-bid-results.py"
echo "=== daily $(date -Is)"
$F by-notice --notices $K/bids/label-notices-next.txt --workers 8 --max-calls 400000
$F announcements --start 2009-01-01 --end 2024-01-01 --workers 8 --max-calls 400000
$F reserves --days $K/bids-label-days.txt $K/bids-label-gap-days.txt $K/bids-court-days.txt $K/bids-comparison-days.txt $K/bids-calibration-days.txt --workers 8 --max-calls 400000
echo "=== daily done $(date -Is)"
