#!/usr/bin/bash
# Runs one stage of tools/fetch-korea-group-inputs.py until it has nothing left, in fresh processes of at most
# MAX_CALLS calls (default 2,000), so memory stays bounded; each run resumes from the stage's done file.
# Waits an hour when the cache has less than 5 GB free or a run finishes nothing (daily server quota).
#   tools/korea-group-inputs-loop.sh LOG STAGE [ARGS...]
# e.g. systemd-run --user --unit=korea-registry -p MemoryMax=300M -p MemorySwapMax=0 \
#        tools/korea-group-inputs-loop.sh ~/.cache/contract-signals/korea/group/registry.log registry --start 1980-01-01 --end 2026-11-30
# (Generalises korea-contract-info-batches.sh, which can be replaced by it once its run ends.)
cd "$(dirname "$0")/.." || exit 1
LOG=$1; shift
export MALLOC_ARENA_MAX=2
mkdir -p "$(dirname "$LOG")"
while true; do
  free=$(df --output=avail -B1 "$HOME/.cache" | tail -1)
  [ "$free" -lt 5368709120 ] && { echo "less than 5 GB free, waiting 1 h" >> "$LOG"; sleep 3600; continue; }
  python3 tools/fetch-korea-group-inputs.py "$@" --workers "${WORKERS:-4}" --max-calls "${MAX_CALLS:-2000}" > "$LOG.run" 2>&1
  status=$?
  cat "$LOG.run" >> "$LOG"
  [ $status -ne 0 ] && { echo "run failed: exit $status" >> "$LOG"; exit 1; }
  grep -q '^0 .* to fetch' "$LOG.run" && { echo "all done $(date -Is)" >> "$LOG"; exit 0; }
  grep -q '^0 items done' "$LOG.run" && { echo "no progress, waiting 1 h" >> "$LOG"; sleep 3600; }
done
