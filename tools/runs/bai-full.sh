#!/bin/sh
# Full Board of Audit run (plan amendment "Audit family, fixed 2026-10-24"). Owner 2026-10-24: Luna and Haiku, start
# now: Luna (Haiku fallback) reads the sample from the front, Haiku from the back, while the download continues; then
# check, link and rate the checks.
cd /home/lasu/coding/contract-signals || exit 1
B=$HOME/.cache/contract-signals/korea/bai
K=$HOME/.cache/contract-signals/korea
echo "=== start $(date -Is)"
mkdir -p $B/pilot-readings
for d in $B/*/; do
  n=$(basename $d)
  if [ -f $d/result.json ] && ! grep -q action_class $d/part-1.json 2>/dev/null; then
    mkdir -p $B/pilot-readings/$n && mv $d/result.json $d/part-*.json $B/pilot-readings/$n/
  fi
done
while :; do
  fetching=$(pgrep -f "[e]xtract-korea-bai-reports.py fetch" | wc -l)
  python3 tools/extract-korea-bai-reports.py extract --model gpt-6-luna,haiku --workers 6 --timeout 900 > $B/extract-luna.log 2>&1 &
  python3 tools/extract-korea-bai-reports.py extract --model haiku --workers 6 --timeout 900 --reverse > $B/extract-haiku-rev.log 2>&1
  wait
  [ "$fetching" -eq 0 ] && break
  sleep 60
done
python3 -I tools/extract-korea-bai-reports.py check
python3 -I tools/match-korea-court-contracts.py --rulings $B/checked.jsonl --out $B/links.jsonl --days-out $B/days.txt
python3 -I tools/korea-label-checks.py --family corruption --court-links $B/links.jsonl --bids $K/bid-features-2026-10-24.sqlite --json $B/label-checks-full.json > $B/label-checks-full.txt 2>&1
echo "=== done $(date -Is)"
