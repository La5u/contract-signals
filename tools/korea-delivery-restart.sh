#!/bin/sh
# Restart the two shopping-mall delivery downloads on the home server with N parallel days (default 6).
# Resumes: finished days are skipped, a half-fetched day continues from its saved pages.
#   tools/korea-delivery-restart.sh [WORKERS]
W=${1:-6}
cd "$HOME/coding/contract-signals" || exit 1
D=/data/contract-signals/cache/korea/delivery
for op in requests items; do
  systemctl --user stop "korea-delivery-$op"; systemctl --user reset-failed "korea-delivery-$op" 2>/dev/null
  systemd-run --user --unit "korea-delivery-$op" -p WorkingDirectory="$PWD" -p MemoryMax=1G \
    /usr/bin/sh -c "python3 -I tools/fetch-korea-delivery-requests.py $op --start 1991-01 --workers $W >> $D/$op.log 2>&1"
done
