#!/usr/bin/bash
# Runs `fetch-korea-group-inputs.py contracts` (all Korean contract versions with every field, 2002-01-01 to END)
# in fresh processes of at most 2,000 calls each, so memory stays bounded; each run resumes from done.tsv.
# Waits an hour when /home has less than 5 GB free or a run finishes nothing (server quota).
# Run capped, e.g.: systemd-run --user --unit=korea-contract-info -p MemoryMax=300M -p MemorySwapMax=0 tools/korea-contract-info-batches.sh
# Data and log: ~/.cache/contract-signals/korea/contract-info/ (raw data stays outside the repository).
cd "$(dirname "$0")/.." || exit 1
D=$HOME/.cache/contract-signals/korea/contract-info
END=${END:-2026-11-04}
export MALLOC_ARENA_MAX=2
mkdir -p "$D"; touch "$D/done.tsv"
while true; do
  free=$(df --output=avail -B1 "$D" | tail -1)
  [ "$free" -lt 5368709120 ] && { echo "less than 5 GB free, waiting 1 h" >> "$D/fetch.log"; sleep 3600; continue; }
  before=$(wc -l < "$D/done.tsv")
  python3 tools/fetch-korea-group-inputs.py contracts --start 2002-01-01 --end "$END" --workers 4 --max-calls 2000 >> "$D/fetch.log" 2>&1 \
    || { echo "run failed: exit $?" >> "$D/fetch.log"; exit 1; }
  grep -q '^0 kind-days to fetch' <(tail -3 "$D/fetch.log") && { echo "all done" >> "$D/fetch.log"; exit 0; }
  [ "$(wc -l < "$D/done.tsv")" -eq "$before" ] && { echo "no progress, waiting 1 h" >> "$D/fetch.log"; sleep 3600; }
done
