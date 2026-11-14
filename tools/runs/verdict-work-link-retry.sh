#!/bin/sh
# After the first pass: redo batches reviewed before buyer names were added, and failed (empty) ones, up to 3 passes.
cd "/home/lasu/.cache/contract-signals/verdict-work/link"
while ps aux | grep -q '[r]un.sh'; do sleep 60; done
for f in out-00.jsonl out-01.jsonl; do grep -q buyer_name $f 2>/dev/null || rm -f $f; done
for pass in 1 2 3; do
  for f in out-*.jsonl; do [ -s $f ] || rm -f $f; done
  /home/lasu/coding/contract-signals/tools/runs/verdict-work-link-run.sh
done
echo retry done
