#!/bin/bash
# 2026-11-09 floor bands, bid-count bands, merges (plan section of that date): controlled ratings, then the placebo.
# Run: systemd-run --user --unit korea-bands -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-bands-1109.sh
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite; O=/mnt/data/contract-signals/korea/case-trial
export OPENBLAS_NUM_THREADS=1
C='F1 exact at the floor|F2 close to the floor|M1 contract changed|M2 coordinated bids|BID-COUNT 1|BID-COUNT 3|BID-COUNT 4-5|BID-COUNT 6-10|BID-COUNT 11+'
python3 -I tools/korea-bid-controls.py --family both --bids $F --checks F1,F2,M1,M2,BID-COUNT --clear F1,F2,BID-COUNT --json $O/bands-both.json > $O/bands-both.txt 2>&1; echo "controls exit $?" > $O/progress-bands.log
python3 -I tools/korea-case-placebo.py export $O/placebo-rows-bands.tsv.gz --checks "$C" > $O/bands-export.txt 2>&1; echo "export exit $?" >> $O/progress-bands.log
python3 -I tools/korea-case-placebo.py test2 $O/placebo-bands.json --rows $O/placebo-rows-bands.tsv.gz --reps 500 --boot 400 > $O/bands-placebo.txt 2>&1; echo "placebo exit $?" >> $O/progress-bands.log
echo "all done $(date -Is)" >> $O/progress-bands.log
