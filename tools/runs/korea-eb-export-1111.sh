#!/bin/bash
# 2026-11-11 empirical-Bayes rating test: export every Korean check's status per decision-set row (pooled rigging +
# court), in three batches to stay under the memory cap. Then tools/korea-eb-rating.py reads the three files.
# Run: systemd-run --user --unit korea-eb-export -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-eb-export-1111.sh
cd /home/lasu/coding/contract-signals || exit 1
O=/mnt/data/contract-signals/korea/eb; mkdir -p $O; export OPENBLAS_NUM_THREADS=1
for d in / /mnt/data; do [ "$(df -BG --output=avail $d | tail -1 | tr -dc 0-9)" -ge 10 ] || { echo "under 10 GB free on $d" >> $O/progress.log; exit 1; }; done
ALL=$(python3 -I -c "
import importlib.util
s=importlib.util.spec_from_file_location('lc','tools/korea-label-checks.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
print('|'.join(m.CHECKS))")
IFS='|' read -ra C <<< "$ALL"; n=${#C[@]}; per=$(( (n + 2) / 3 ))
for b in 0 1 2; do
  part=$(IFS='|'; echo "${C[*]:$((b*per)):$per}")
  python3 -I tools/korea-case-placebo.py export $O/rows-$b.tsv.gz --checks "$part" > $O/export-$b.txt 2>&1
  echo "batch $b exit $? $(date -Is)" >> $O/progress.log
done
echo "all done $(date -Is)" >> $O/progress.log
