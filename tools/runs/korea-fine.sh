#!/bin/sh
# 0.1 % fine scan of award / reserve (owner request 2026-10-25), after the curve reruns.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea
while ! grep -q "audit curve v2 done" $K/curves2.log; do sleep 30; done
python3 -I tools/korea-price-ratio-fine.py --name collusion > $K/plots/fine-collusion.txt 2>&1; rc=$?; echo "fine collusion done $(date -Is) exit $rc"
python3 -I tools/korea-price-ratio-fine.py --name court --family corruption > $K/plots/fine-court.txt 2>&1; rc=$?; echo "fine court done $(date -Is) exit $rc"
python3 -I tools/korea-price-ratio-fine.py --name audit --family corruption --court-links $K/bai/links.jsonl > $K/plots/fine-audit.txt 2>&1; rc=$?; echo "fine audit done $(date -Is) exit $rc"
