#!/bin/sh
# Missing verdict batches, one Sol review at a time; on a usage-limit error wait 30 minutes and retry, until every batch has output.
cd "/home/lasu/.cache/contract-signals/verdict-work/link"
while :; do
  left=0
  for b in batch-*; do
    n=${b#batch-}
    [ -s out-$n.jsonl ] && continue
    left=1
    (cat prompt.txt; echo $b) | sol -C "$PWD" > out-$n.jsonl 2> err-$n.log
    if [ ! -s out-$n.jsonl ]; then
      grep -q 'usage limit\|at capacity' err-$n.log && sleep 1800
    fi
  done
  [ $left = 0 ] && break
done
echo all done
