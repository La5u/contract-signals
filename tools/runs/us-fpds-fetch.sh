#!/bin/sh
# Resume each USAspending archive until it reaches the server's Content-Length (connection resets are common).
cd /mnt/data/contract-signals/us-fpds/raw || exit 1
for f in "$@"; do
  url="https://files.usaspending.gov/award_data_archive/$f"
  size=
  for try in 1 2 3 4 5 6 7 8 9 10; do
    size=$(curl -sI -m 120 "$url" | tr -d '\r' | awk 'NR==1 && $2!="200" {bad=1} tolower($1)=="content-length:" {n=$2} END {if (!bad && n > 1000000) print n}')
    [ -n "$size" ] && break
    sleep 30
  done
  [ -n "$size" ] || { echo "$f: no Content-Length after 10 tries"; exit 1; }
  while [ "$(stat -c %s "$f" 2>/dev/null || echo 0)" != "$size" ]; do
    curl -sS ${CURL_RATE:+--limit-rate $CURL_RATE} -C - --retry 20 --retry-all-errors --retry-delay 20 --speed-limit 1000 --speed-time 120 \
      -A "contract-signals research (lasu.dev)" -o "$f" "$url" || sleep 30
    echo "$(date -Is) $f: $(stat -c %s "$f") of $size bytes"
  done
  echo "$f complete: $size bytes"
done
