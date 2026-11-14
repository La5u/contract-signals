#!/bin/bash
# Group indicators G1-G10 (korea-labels-plan.md 2026-10-26): history rebuild, raw-row scan, fetch lists, fetches.
cd /home/lasu/coding/contract-signals || exit 1
G=$HOME/.cache/contract-signals/korea/group
[ -s $G/targets.tsv ] || { echo "no targets.tsv"; exit 1; }
echo "chain start $(date -Is)"
( python3 -I tools/korea-group-measures.py openings --workers 3 > $G/openings.log 2>&1
  echo "openings exit $? $(date -Is)"
  python3 -I tools/korea-group-measures.py lists > $G/lists.log 2>&1; echo "lists exit $? $(date -Is)"; cat $G/lists.log
  systemd-run --user --unit=korea-group-picks --working-directory=$PWD -p StandardOutput=append:$G/picks.log -p StandardError=append:$G/picks.log \
    python3 -I tools/fetch-korea-group-inputs.py picks --notices $G/picks-notices.txt --workers 4
  systemd-run --user --unit=korea-group-firms --working-directory=$PWD -p StandardOutput=append:$G/firms.log -p StandardError=append:$G/firms.log \
    python3 -I tools/fetch-korea-group-inputs.py firms --biznos $G/firm-biznos.txt --workers 4
) &
python3 -I tools/korea-group-measures.py history --workers 4 --start 2009-01-01 --end 2021-01-01 \
  --max-sqlite-bytes 9000000000 --out /mnt/data/contract-signals/korea/group-history.sqlite > $G/history.log 2>&1
echo "history exit $? $(date -Is)"
wait
echo "chain done $(date -Is)"
