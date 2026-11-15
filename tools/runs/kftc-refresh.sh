#!/usr/bin/env bash
# KFTC label refresh (2026-11-15): table images, extraction (Luna; Sol for mostly-empty ones), check, tender matcher.
# Only decisions not yet done are processed; all steps resume.
set -euo pipefail
cd "$(dirname "$0")/../.."
X=$HOME/.cache/contract-signals/korea/ftc/extract
python3 tools/fetch-korea-kftc-images.py --delay 2
python3 tools/extract-korea-kftc-tenders.py --model gpt-6-luna --workers 4 --redo-failed
python3 tools/extract-korea-kftc-tenders.py --check
python3 tools/match-korea-kftc-tenders.py
echo REFRESH-DONE
