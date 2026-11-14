#!/bin/bash
# Existing korea-case-placebo export supplies all labels/weights/comparisons unchanged.
# Usage: bash tools/runs/korea-patterns-1113.sh ROWS.tsv.gz OUTDIR [--sample N [--sample-year YYYY]]
# No export rebuild, fetching, SSH, or full job is triggered by a sample invocation.
set -euo pipefail
cd /home/lasu/coding/contract-signals
ROWS=${1:-/mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz}
OUT=${2:-/mnt/data/contract-signals/korea/eb/audit/continuous}
if (( $# >= 2 )); then shift 2; else shift "$#"; fi
SPILL=${KOREA_PATTERN_TEMP:-$HOME/.cache/contract-signals/spill}
mkdir -p "$OUT" "$SPILL"
export OPENBLAS_NUM_THREADS=1
# Memory is capped by the caller (systemd-run -p MemoryMax); no count/amount thresholds enter any measure.
# The links database is on the sshfs mount, where random reads take hours: copy it locally (sequential, ~2-3 min).
LINKS="$SPILL/opnstd-links.sqlite"
if [[ " $* " != *" --sample "* ]]; then
  cp "$HOME/.cache/contract-signals/korea/opnstd-links.sqlite" "$LINKS.part" && mv "$LINKS.part" "$LINKS"
  export KOREA_LINKS_DB="$LINKS"; trap 'rm -f "$LINKS"' EXIT
fi
python3 -I tools/korea-pattern-checks.py "$ROWS" "$OUT/contracts.tsv.gz" --temp "$SPILL" \
  --rate "$OUT/contracts.json" --status "$OUT/contracts.status.json" "$@" > "$OUT/contracts.log" 2>&1
python3 -I tools/korea-pattern-bids.py "$ROWS" "$OUT/bids.tsv.gz" --temp "$SPILL" \
  --rate "$OUT/bids.json" --status "$OUT/bids.status.json" "$@" > "$OUT/bids.log" 2>&1
