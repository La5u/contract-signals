#!/bin/sh
# One heavy job at a time (2026-10-24: three in parallel ran out of memory).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; B=$K/bai
python3 -I tools/korea-label-checks.py --bids $K/bid-features-2026-10-24.sqlite --json $K/label-checks-ua-collusion.json > $K/label-checks-ua-collusion.txt 2>&1
echo "collusion done $(date -Is)"
python3 -I tools/match-korea-court-contracts.py --rulings $B/checked.jsonl --out $B/links.jsonl --days-out $B/days.txt > $B/link-full.log 2>&1
echo "audit links done $(date -Is)"
python3 -I tools/korea-label-checks.py --family corruption --court-links $B/links.jsonl --bids $K/bid-features-2026-10-24.sqlite --json $B/label-checks-full.json > $B/label-checks-full.txt 2>&1
echo "audit checks done $(date -Is)"
