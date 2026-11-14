#!/bin/bash
# 2026-10-28: Luna reads the 6,382 administrative claimant wins (france-labels-plan.md, reading order step 1).
cd /home/lasu/coding/contract-signals || exit 1
python3 tools/extract-france-admin-rulings.py --solution wins --workers 10
echo "wins exit $? $(date -Is)"
