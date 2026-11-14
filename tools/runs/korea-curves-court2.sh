#!/bin/sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea
while ! grep -q "audit rates done" $K/audit-rates.log; do sleep 30; done
for f in collusion court; do
  fam=$([ $f = court ] && echo corruption || echo collusion)
  python3 -I tools/korea-curves.py --family $fam --json $K/curve-price-ratio-$f.json > $K/curve-price-ratio-$f.txt 2>&1; rc=$?
  echo "$f curve v2 done $(date -Is) exit $rc"
done
B=$K/bai
python3 -I tools/korea-curves.py --family corruption --court-links $B/links.jsonl --json $K/curve-price-ratio-audit.json > $K/curve-price-ratio-audit.txt 2>&1; rc=$?
echo "audit curve v2 done $(date -Is) exit $rc"
