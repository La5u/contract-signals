#!/usr/bin/bash
# korea-prespec-run.sh FAMILY OP...: reruns `fetch-korea-prespec-plans-prices.py --ops OP...` until every window is
# done; waits an hour after a daily-quota stop or a low-disk stop (exit 3); an operation that keeps failing with 5xx is retried each hour.
# Any other failure (a DNS or network blip) is retried after 10 minutes; five in a row stop the unit. One unit per family, e.g.:
#   systemd-run --user --unit=korea-prespec-plans -p MemoryMax=200M -p MemorySwapMax=0 \
#     tools/korea-prespec-run.sh plans plan-Thng plan-Servc plan-Cnstwk plan-Frgcpt
# Data and log: ~/.cache/contract-signals/korea/prespec/ (fetch-FAMILY.log).
cd "$(dirname "$0")/.." || exit 1
FAM=$1; shift
L=$HOME/.cache/contract-signals/korea/prespec/fetch-$FAM.log
mkdir -p "$(dirname "$L")"
fails=0
while true; do
  echo "== run $(date -Is)" >> "$L"
  python3 tools/fetch-korea-prespec-plans-prices.py --ops "$@" >> "$L" 2>&1; rc=$?
  if [ $rc -ne 0 ] && [ $rc -ne 3 ]; then
    fails=$((fails + 1)); echo "failed: exit $rc ($fails in a row)" >> "$L"
    [ $fails -ge 5 ] && exit 1
    sleep 600; continue
  fi
  fails=0
  tail -1 "$L" | grep -q '^0 windows left' && { echo "all done" >> "$L"; exit 0; }
  sleep 3600
done
