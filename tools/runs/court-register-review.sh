#!/bin/bash
# Run the remaining Sol review batches, two at a time; skip batches that already have output.
cd ~/.cache/contract-signals/verdict-work/sweep || exit 1
run() { b=$1; n=${b#batch-}; [ -s out-$n.jsonl ] && return; (cat prompt.txt; echo "$b") | sol -C . > out-$n.jsonl 2> err-$n.log; echo "$b exit $? lines $(wc -l < out-$n.jsonl)"; }
set -- batch-0[1-9]
while [ $# -gt 0 ]; do run $1 & [ -n "$2" ] && run $2 & wait; shift 2 2>/dev/null || shift; done
echo all done
