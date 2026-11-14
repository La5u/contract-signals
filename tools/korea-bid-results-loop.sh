#!/usr/bin/bash
# Runs one stage of tools/fetch-korea-bid-results.py until it stops hitting the call limit; after a limit
# (development quota, 1,000 calls per operation a day, reset 00:00 KST) it waits an hour and resumes from the
# saved files. Stops on a failed run.
#   tools/korea-bid-results-loop.sh LOG STAGE [ARGS...]
# e.g. systemd-run --user --unit=korea-announcements -p MemoryMax=400M -p MemorySwapMax=0 \
#        tools/korea-bid-results-loop.sh ~/.cache/contract-signals/korea/bids/announcements.log announcements --start 2009-01-01 --end 2026-11-05 --workers 8
cd "$(dirname "$0")/.." || exit 1
LOG=$1; shift
export MALLOC_ARENA_MAX=2
while true; do
  python3 -I tools/fetch-korea-bid-results.py "$@" --max-calls 400000 > "$LOG.run" 2>&1
  status=$?
  cat "$LOG.run" >> "$LOG"
  [ $status -ne 0 ] && { echo "run failed: exit $status" >> "$LOG"; exit 1; }
  grep -q 'call limit reached' "$LOG.run" || { echo "all done $(date -Is)" >> "$LOG"; exit 0; }
  echo "call limit, waiting 1 h $(date -Is)" >> "$LOG"; sleep 3600
done
