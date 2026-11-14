#!/usr/bin/env bash
# KFTC tender extraction, after the Codex usage reset: Luna for the rest, then Sol for decisions Luna left mostly empty.
set -euo pipefail
cd /home/lasu/coding/contract-signals
X=$HOME/.cache/contract-signals/korea/ftc/extract
python3 tools/extract-korea-kftc-tenders.py --model gpt-6-luna --workers 32 --redo-failed
python3 tools/extract-korea-kftc-tenders.py --check
mapfile -t empty < <(grep -v '^$' "$X/mostly-empty.txt")
if (( ${#empty[@]} )); then
  cp "$X/mostly-empty.txt" "$X/mostly-empty-before-sol.txt"
  python3 tools/extract-korea-kftc-tenders.py --model gpt-6.1-sol --workers 8 --only "${empty[@]}" --force
fi
python3 tools/match-korea-kftc-tenders.py
