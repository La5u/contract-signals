#!/bin/sh
# After the standard-indicator runs: check the chunked matcher gives the same court links, then link and rate the audit
# family (one heavy job at a time).
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; B=$K/bai
while ! grep -q "court done" $K/std-runs.log; do sleep 30; done
python3 -I tools/match-korea-court-contracts.py --out /tmp/court-links-chunked.jsonl --days-out /tmp/court-days-chunked.txt > /tmp/court-links-chunked.log 2>&1
python3 - <<'PY' > $K/matcher-equivalence.txt 2>&1
import json
key = lambda x: (x['serial'], x['i'], x['link'], json.dumps([c.get('notice_no') for c in x.get('candidates') or []]))
a = {key(json.loads(l)) for l in open('/home/lasu/.cache/contract-signals/korea/prec/extract/links.jsonl')}
b = {key(json.loads(l)) for l in open('/tmp/court-links-chunked.jsonl')}
print('court links before/after:', len(a), len(b), 'only before:', len(a - b), 'only after:', len(b - a))
PY
echo "equivalence done $(date -Is)"
python3 -I tools/match-korea-court-contracts.py --rulings $B/checked.jsonl --out $B/links.jsonl --days-out $B/days.txt > $B/link-full.log 2>&1
echo "audit links done $(date -Is) exit $?"
python3 -I tools/korea-label-checks.py --family corruption --court-links $B/links.jsonl --bids $K/bid-features-2026-10-24.sqlite --json $B/label-checks-full.json > $B/label-checks-full.txt 2>&1
echo "audit checks done $(date -Is)"
