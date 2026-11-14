#!/bin/bash
set -e
cd /home/lasu/coding/contract-signals
python3 -I tools/extract-korea-court-rulings.py --check
python3 -I tools/match-korea-court-contracts.py
python3 -I tools/korea-label-checks.py --family corruption --json /tmp/korea-corruption-prelim.json > /tmp/korea-corruption-prelim.md
python3 -I tools/korea-label-checks.py --family both --json /tmp/korea-both-prelim.json > /tmp/korea-both-prelim.md
echo PRELIM DONE
