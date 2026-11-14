#!/bin/bash
# Backup copy of the server's cold archives (/data/contract-signals, incl. Korean spec texts) to Google Drive.
# Everything goes through the encrypted remote: raw downloads and spec texts contain names and contacts.
# Copy, never sync or move. Rerun to add new and changed files.
# Drive takes about one new file a second, so folders of many small files go up as one tar each (streamed, no
# local copy), checked by sha256 against a download, and re-sent only when something in them changed.
# Run on the home server:
#   systemd-run --user --unit gdrive-contract-signals ~/coding/contract-signals/tools/gdrive-backup.sh
set -euo pipefail
SRC=/data/contract-signals
DST=gcrypt:contract-signals/private
LOG=$SRC/gdrive-backup.log
STATE=$SRC/.gdrive-bundles; mkdir -p "$STATE"
# Folders still being written (korea/delivery, korea/spec-texts) stay loose until they're finished.
BUNDLES="cache/court-register cache/labels cache/prozorro-national cache/korea/bai cache/korea/bids
cache/korea/ftc cache/korea/opnstd-contracts-pre2010"
log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

excludes=()
for d in $BUNDLES; do
  [ -d "$SRC/$d" ] || continue
  excludes+=(--exclude "/$d/**")
  name=$(echo "$d" | tr / _)
  stamp=$(find "$SRC/$d" -type f -printf '%T@ %s %P\n' | sort | sha256sum | cut -c1-16)
  [ "$(cat "$STATE/$name.stamp" 2>/dev/null)" = "$stamp" ] && continue
  for try in 1 2 3 4 5; do   # the shared rclone client_id hits Google's per-minute quota now and then
    log "bundle $d (try $try)"
    if tar -C "$SRC" -cf - "$d" | tee >(sha256sum > "$STATE/$name.local") | rclone rcat --drive-chunk-size 32M "$DST/bundles/$name.tar"; then
      for _ in $(seq 60); do [ "$(wc -c < "$STATE/$name.local")" -ge 64 ] && break; sleep 1; done   # sha256sum runs beside the pipe
      sum=$(cut -c1-64 "$STATE/$name.local")
      back=$(rclone cat "$DST/bundles/$name.tar" | sha256sum | cut -c1-64) || back=unreadable
      if [ "$sum" = "$back" ]; then echo "$stamp" > "$STATE/$name.stamp"; echo "$sum  $name.tar" > "$STATE/$name.sha256"; log "ok $d $sum"; break; fi
      log "FAIL $d sha256 local $sum, Drive $back"
    else log "FAIL $d upload"; fi
    sleep $((try * 300))
  done
done

log "loose copy"
rclone copy "$SRC" "$DST" --transfers 8 --drive-chunk-size 32M "${excludes[@]}" \
  --exclude 'cache/korea/spec-texts/tmp/**' --exclude '*.part' --exclude 'gdrive-backup.log' --exclude '.gdrive-bundles/**' \
  --log-level NOTICE --log-file "$LOG"
log "done"
