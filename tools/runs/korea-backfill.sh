#!/bin/bash
# Korean open-standard contracts 2010-2018 (owner 2026-10-17), four non-overlapping ranges.
# Resumable: finished weeks are skipped; each worker stops at 2,400 calls or on a quota error.
cd /home/lasu/coding/contract-signals || exit 1
L=$HOME/.cache/contract-signals/korea
run() { echo "== start $(date -Is)" >> "$L/opnstd-backfill-$1.log"
        /usr/bin/python3 tools/fetch-korea-opnstd-contracts.py --start "$2" --end "$3" --max-calls 2400 >> "$L/opnstd-backfill-$1.log" 2>&1
        echo "== exit $? $(date -Is)" >> "$L/opnstd-backfill-$1.log"; }
run E 2016-10-01 2018-12-31 &
run F 2014-07-01 2016-09-30 &
run G 2012-04-01 2014-06-30 &
run H 2010-01-01 2012-03-31 &
wait
