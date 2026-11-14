#!/bin/bash
# 2026-10-29: after the French Luna reading ends (memory), rerun the Korean site checks (now with the bid count and the
# 2026-10-28 bid features) and rebuild the static folder. Deploying to Cloudflare stays a separate, manual step.
cd /home/lasu/coding/contract-signals || exit 1
while pgrep -f extract-france-admin-rulings.py >/dev/null; do sleep 30; done
cp -n ~/.cache/contract-signals/korea/site-checks.tsv ~/.cache/contract-signals/korea/site-checks-2026-10-26.tsv
log=~/.cache/contract-signals/korea/site-checks-2026-10-29.log
python3 tools/korea-site-checks.py --workers 4 > "$log" 2>&1 || { echo "site-checks failed $(date -Is)" >> "$log"; exit 1; }
python3 tools/build-korea-site.py > ~/.cache/contract-signals/korea/build-site-2026-10-29.log 2>&1
echo "build exit $? $(date -Is)" >> ~/.cache/contract-signals/korea/build-site-2026-10-29.log
