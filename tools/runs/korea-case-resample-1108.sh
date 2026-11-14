#!/bin/bash
# 2026-11-08 trial (owner: "sure", before/after asked first): every Korean rating rerun with CASE_RESAMPLE=1 (labels
# redrawn by case in the bootstraps, comparisons by buyer). Same data and code otherwise; "before" = the existing
# outputs for the new measures (/mnt/data/contract-signals/korea/{e,v,l,spec}-*.json for the new measures).
# Run: systemd-run --user --unit korea-case-trial -p MemoryMax=6G -p MemorySwapMax=6G bash /home/lasu/coding/contract-signals/tools/runs/korea-case-resample-1108.sh
cd /home/lasu/coding/contract-signals || exit 1
export CASE_RESAMPLE=1
K=$HOME/.cache/contract-signals/korea; F=$K/bid-features-2026-11-02.sqlite
O=/mnt/data/contract-signals/korea/case-trial; mkdir -p $O
BAI=$K/bai/links.jsonl
run() { name=$1; shift; [ -s $O/$name.json ] && return; python3 -I "$@" > $O/$name.txt 2>&1; rc=$?; echo "$name $(date -Is) exit $rc" >> $O/progress.log; }
# The new measures first (minutes each), then the site checks (as tools/runs/korea-prep-1102.sh).
for set in E V L SPEC; do
  case $set in
    E) only=E1,H1,H2,S1,S2,S3,S4; g=$K/group/measures-e.tsv ;;
    V) only=V1,V2; g=$K/group/measures-v.tsv ;;
    L) only=L1,L2,L3,L4; g=$K/group/measures-l.tsv ;;
    SPEC) only=SA,ST; g=$K/group/measures-spec.tsv ;;
  esac
  run $set-collusion tools/korea-e-measures.py rate --only $only --group $g --family collusion --json $O/$set-collusion.json
  run $set-court tools/korea-e-measures.py rate --only $only --group $g --family corruption --json $O/$set-court.json
  run $set-audit tools/korea-e-measures.py rate --only $only --group $g --family corruption --court-links $BAI --json $O/$set-audit.json
done
# Site checks both ways, so "before" uses today's code and data too.
for mode in case buyer; do
  if [ $mode = buyer ]; then unset CASE_RESAMPLE; else export CASE_RESAMPLE=1; fi
  run checks-collusion-$mode  tools/korea-label-checks.py --bids $F --json $O/checks-collusion-$mode.json
  run checks-corruption-$mode tools/korea-label-checks.py --family corruption --bids $F --json $O/checks-corruption-$mode.json
  run controls-collusion-$mode  tools/korea-bid-controls.py --bids $F --json $O/controls-collusion-$mode.json
  run controls-corruption-$mode tools/korea-bid-controls.py --family corruption --bids $F --json $O/controls-corruption-$mode.json
  M=FLOOR-GAP,PRICE-RATIO
  run ranges-collusion-$mode  tools/korea-curves.py --bids $F --measures $M,BUYER-SHARE,SUPPLIER-DEPENDENCE --counter $M --json $O/ranges-collusion-$mode.json
  run ranges-corruption-$mode tools/korea-curves.py --bids $F --measures $M,BUYER-SHARE,SUPPLIER-DEPENDENCE --counter $M --family corruption --json $O/ranges-corruption-$mode.json
done
echo "all done $(date -Is)" >> $O/progress.log
