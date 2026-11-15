#!/usr/bin/env bash
# Court-ruling label refresh (2026-11-15): wait for the law.go.kr fetch, Luna reads the new rulings, Sol rereads
# only the newly flagged ones (rulings flagged before this refresh were already handled), then the checks.
set -euo pipefail
cd "$(dirname "$0")/../.."
T=tools/extract-korea-court-rulings.py
O=$HOME/.cache/contract-signals/korea/prec/extract
while systemctl --user is-active -q korea-lawgokr-refresh; do sleep 60; done
sort -u "$O/to-sol.txt" > "$O/to-sol-before-1115.txt" 2>/dev/null || : > "$O/to-sol-before-1115.txt"
python3 -I $T --workers 16
python3 -I $T --check
mapfile -t new < <(sort -u "$O/to-sol.txt" | comm -23 - "$O/to-sol-before-1115.txt")
echo "newly flagged: ${#new[@]}"
if (( ${#new[@]} )); then python3 -I $T --model gpt-6.1-sol --workers 8 --force --only "${new[@]}"; python3 -I $T --check; fi
echo ALL DONE
