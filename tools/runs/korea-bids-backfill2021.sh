#!/bin/sh
# API bid backfill 2021-01-01..2024-09-01 by opening day in parallel ranges (2019-2020 and 2024-09+ complete); resumes.
cd /home/lasu/coding/contract-signals
( while sleep 60; do
    free=$(df --output=avail -k /home | tail -1)
    if [ "$free" -lt 4000000 ]; then echo "=== disk guard: stop $(date -Is)"; pkill -f 'fetch-korea-bid-results.py bids --start 202'; exit; fi
  done ) &
guard=$!
range() {
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "=== $1..$2 attempt $attempt $(date -Is)"
    python3 -I tools/fetch-korea-bid-results.py bids --start $1 --end $2 --workers 6 --page-workers 4 --max-calls 400000 && break
    sleep 120
  done
  echo "=== $1..$2 done $(date -Is)"
}
pids=
for r in 2021-01-01:2021-07-09 2021-07-09:2022-01-15 2022-01-15:2022-07-21 2022-07-21:2023-01-25 \
         2023-01-25:2023-07-30 2023-07-30:2024-09-01; do
  range ${r%:*} ${r#*:} & pids="$pids $!"
done
wait $pids
kill $guard
echo "=== backfill all done $(date -Is)"
