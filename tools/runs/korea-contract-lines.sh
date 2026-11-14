#!/bin/bash
# Goods contract lines (item, quantity, unit price) 2002 -> today, resumable; investigator patterns #4, #5a, #16.
# Progress: ~/.cache/contract-signals/korea/contract-lines/fetch.log
cd "$(dirname "$0")/../.." || exit 1
avail=$(df --output=avail -k "$HOME/.cache" | tail -1)
[ "$avail" -lt $((12*1024*1024)) ] && { echo "under 12 GB free, stop"; exit 1; }
mkdir -p "$HOME/.cache/contract-signals/korea/contract-lines"
exec python3 tools/fetch-korea-group-inputs.py lines --start 2002-01-01 --end "$(date +%F)" \
  >> "$HOME/.cache/contract-signals/korea/contract-lines/fetch.log" 2>&1
