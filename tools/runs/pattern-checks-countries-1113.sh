#!/bin/bash
# Investigator patterns #1-22 on the labelled data of Colombia, France, Romania, Ukraine, one after another.
# Progress: /mnt/data/contract-signals/patterns-1113/progress.log
cd "$(dirname "$0")/../.." || exit 1
O=/mnt/data/contract-signals/patterns-1113; mkdir -p "$O" "$HOME/.cache/contract-signals/spill"; L=$O/progress.log
run() { [ -s "$O/$1.json" ] || [ -s "$O/$1/results.json" ] && return 0; echo "$(date +%T) start $1" >> "$L"; local t=$(date +%s)
  /usr/bin/time -f "%e s %M KB" -a -o "$L" "${@:2}" >> "$O/$1.log" 2>&1; echo "$(date +%T) end $1 exit $? $(( $(date +%s)-t )) s" >> "$L"; }
run colombia python3 -B tools/colombia-pattern-checks.py --out "$O/colombia"
[ -n "$SKIP_FRANCE" ] || run france   python3 -B tools/france-pattern-checks.py --out "$O/france" --temp "$HOME/.cache/contract-signals/spill"   # /tmp is RAM (tmpfs); France spills ~5.4 GB
run romania  python3 -B tools/romania-pattern-checks.py --out "$O/romania"
run ukraine  python3 -B tools/ukraine-pattern-checks.py --out "$O/ukraine" --status "$O/ukraine-status.json"
echo "$(date +%T) all done" >> "$L"
