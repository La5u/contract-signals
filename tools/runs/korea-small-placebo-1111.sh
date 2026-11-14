#!/bin/bash
# 2026-11-11 small-sample placebo (owner: no arbitrary buyer minimum): false and kept points by labelled buyers and prior.
# Run: systemd-run --user --unit korea-small-placebo -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-small-placebo-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
O=/mnt/data/contract-signals/korea/case-trial; export OPENBLAS_NUM_THREADS=1
for d in / /mnt/data; do [ "$(df -BG --output=avail $d | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress-small.log; exit 1; }; done
for s in main bands; do
  R=$O/placebo-rows.tsv.gz; [ $s = bands ] && R=$O/placebo-rows-bands.tsv.gz
  python3 -I tools/korea-case-placebo.py small $O/placebo-small-$s.json --rows $R --reps 500 --boot 400 > $O/placebo-small-$s.txt 2>&1
  echo "$s exit $? $(date -Is)" >> $O/progress-small.log
done
echo "all done $(date -Is)" >> $O/progress-small.log
