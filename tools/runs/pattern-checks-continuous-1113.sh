#!/bin/bash
# Investigator patterns with raw measures and one CV range each (owner 2026-11-13: no fixed cut-offs), five countries
# one after another, Korea last (hours). Run under systemd-run -p MemoryMax. Skips a country whose output exists.
# Progress: /mnt/data/contract-signals/patterns-1113/continuous/progress.log
cd "$(dirname "$0")/../.." || exit 1
O=/mnt/data/contract-signals/patterns-1113/continuous; T=$HOME/.cache/contract-signals/spill; mkdir -p "$O" "$T"; L=$O/progress.log
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run() { local name=$1 done=$2; shift 2; [ -s "$done" ] && { echo "$(date +%T) skip $name" >> "$L"; return; }
  [ "$(df --output=avail -k "$T" | tail -1)" -lt $((16*1024*1024)) ] && { echo "$(date +%T) under 16 GB free in $T, stop" >> "$L"; exit 1; }
  echo "$(date +%T) start $name" >> "$L"; local t=$(date +%s)
  /usr/bin/time -f "%e s %M KB" -a -o "$L" "$@" > "$O/$name.log" 2>&1
  echo "$(date +%T) end $name exit $? $(( $(date +%s)-t )) s" >> "$L"; }
run colombia "$O/colombia.json"         python3 tools/colombia-pattern-checks.py --temp "$T" --out "$O/colombia"
run romania  "$O/romania.json"          python3 tools/romania-pattern-checks.py --temp "$T" --out "$O/romania"
run ukraine  "$O/ukraine.json"          python3 -I tools/ukraine-pattern-checks.py --temp "$T" --out "$O/ukraine" --status "$O/ukraine-status.json"
run france   "$O/france/results.json"   python3 tools/france-pattern-checks.py --temp "$T" --out "$O/france"
run korea    "$O/korea/bids.json"       bash tools/runs/korea-patterns-1113.sh /mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz "$O/korea"
echo "$(date +%T) all done" >> "$L"
