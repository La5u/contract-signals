#!/usr/bin/bash
# One-off (2026-11-04): refetches every saved bid day file (bids/bids/<kind>/<day>.jsonl.gz) with all fields; the
# old files lacked bidders' CEO and contact fields (dropped before 2026-11-04; owner: they are links). Year by year,
# newest first: the year's old files move to bids/bids.dropped-1104/, the same days are fetched again, and the old
# files are deleted only when every day x kind file is back, so the extra disk is about one year. Resumable: done
# years are listed in bids/refetch-1104/done.txt. Waits while less than 10 GB is free (owner 2026-11-04).
#   systemd-run --user --unit=korea-bids-refetch -p MemoryMax=1G -p MemorySwapMax=0 tools/korea-bids-refetch.sh
cd "$(dirname "$0")/.." || exit 1
export MALLOC_ARENA_MAX=2
B=$HOME/.cache/contract-signals/korea/bids
W=$B/refetch-1104; OLD=$B/bids.dropped-1104; LOG=$W/refetch.log
KINDS="goods services works foreign"
mkdir -p "$W"; for k in $KINDS; do mkdir -p "$OLD/$k"; done
touch "$W/done.txt"
echo "=== start $(date -Is)" >> "$LOG"
years=$(ls "$B"/bids/*/ "$OLD"/*/ 2>/dev/null | grep -o '^[0-9]\{4\}-..-..\.jsonl\.gz' | cut -c1-4 | sort -ru)
for y in $years; do
  grep -qx "$y" "$W/done.txt" && continue
  while [ "$(df --output=avail -B1 "$B" | tail -1)" -lt 10737418240 ]; do   # keep 10 GB free for everything else
    echo "less than 10 GB free, waiting 1 h $(date -Is)" >> "$LOG"; sleep 3600; done
  ls "$B"/bids/*/ "$OLD"/*/ | grep -o "^$y-..-..\.jsonl\.gz" | cut -c1-10 | sort -u > "$W/days-$y.txt"
  for k in $KINDS; do
    find "$B/bids/$k" -maxdepth 1 -name "$y-*.jsonl.gz" -exec mv -n -t "$OLD/$k" {} +
  done
  ok=
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "--- $y attempt $attempt $(date -Is)" >> "$LOG"
    python3 -I tools/fetch-korea-bid-results.py bids --days "$W/days-$y.txt" --workers 12 --page-workers 4 \
      --max-calls 400000 >> "$LOG" 2>&1 && { ok=1; break; }
    sleep 120
  done
  [ -n "$ok" ] || { echo "$y failed after 10 attempts" >> "$LOG"; exit 1; }
  missing=0
  while read -r d; do for k in $KINDS; do [ -f "$B/bids/$k/$d.jsonl.gz" ] || missing=$((missing + 1)); done; done < "$W/days-$y.txt"
  [ $missing -eq 0 ] || { echo "$y: $missing day files missing, old files kept" >> "$LOG"; exit 1; }
  for k in $KINDS; do find "$OLD/$k" -maxdepth 1 -name "$y-*.jsonl.gz" -delete; done
  echo "$y" >> "$W/done.txt"
  echo "=== $y done $(date -Is), $(df -h --output=avail "$B" | tail -1) free" >> "$LOG"
done
echo "=== all done $(date -Is)" >> "$LOG"
