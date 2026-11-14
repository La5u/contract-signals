#!/bin/sh
# Two Sol reviews at a time over the batches that have no output yet.
cd "/home/lasu/.cache/contract-signals/verdict-work/link"
for b in batch-*; do
  n=${b#batch-}
  [ -s out-$n.jsonl ] && continue
  while [ $(ps aux | grep -c '[s]ol -C .*link') -ge 2 ]; do sleep 20; done
  ( (cat prompt.txt; echo $b) | sol -C "$PWD" > out-$n.jsonl 2> err-$n.log ) &
  sleep 5
done
wait
echo done
