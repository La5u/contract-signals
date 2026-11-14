#!/bin/bash
# 2026-11-13 (owner: "move cold data to drive"): /mnt/data had 3 GB free (rule: 10 GB). Moves cold items to Drive,
# streamed from the Mac through the server's rclone, and deletes each local copy only after the copy on Drive reads
# back with the same MD5. Public data -> gdrive:backups/contract-signals/mnt-data/ ; anything that may hold personal
# names (old site snapshots before pseudonymisation, the Sirene register) -> gcrypt:contract-signals/private/mnt-data/.
# Every move is logged in /mnt/data/contract-signals/ON-DRIVE.txt (what, where, MD5, date).
# Run: systemd-run --user --unit drive-move-cold --collect bash tools/runs/drive-move-mnt-data-cold.sh
set -uo pipefail
B=/mnt/data/contract-signals; LOG=$B/ON-DRIVE.txt
PLAIN=gdrive:backups/contract-signals/mnt-data; CRYPT=gcrypt:contract-signals/private/mnt-data
RC='--drive-chunk-size 64M --retries 5 --low-level-retries 50 --tpslimit 2'  # 2nd run: shared client_id hit Drive's per-minute quota

move() {  # move <path relative to $B> <remote dir> <plain|crypt>
  local rel=$1 dir=$2 kind=$3 name dest sum remote
  [ -e "$B/$rel" ] || { echo "skip $rel: missing"; return; }
  name=$(echo "$rel" | tr / _)
  if [ -f "$B/$rel" ]; then dest=$dir/$name; else dest=$dir/$name.tar; fi
  sum=$(mktemp)
  if [ -f "$B/$rel" ]; then
    tee >(md5sum | cut -d' ' -f1 > "$sum") < "$B/$rel" | ssh server "rclone rcat '$dest' $RC"
  else
    tar c -C "$B/$(dirname "$rel")" "$(basename "$rel")" | tee >(md5sum | cut -d' ' -f1 > "$sum") | ssh server "rclone rcat '$dest' $RC"
  fi
  sleep 30
  if [ "$kind" = plain ]; then remote=$(ssh server "rclone md5sum '$dest'" | cut -d' ' -f1)
  else remote=$(ssh server "rclone cat '$dest' | md5sum" | cut -d' ' -f1); fi
  local l; l=$(cat "$sum"); rm -f "$sum"
  if [ -n "$l" ] && [ "$l" = "$remote" ]; then
    rm -rf "${B:?}/$rel"
    echo "$(date -Is) $rel -> $dest md5 $l" >> "$LOG"; echo "moved $rel"
  else
    echo "MISMATCH $rel (local $l, remote $remote): kept local copy"
  fi
}

for y in 2007 2008 2009 2010 2011 2012; do move us-fpds/db/fy$y.sqlite $PLAIN/us-fpds plain; done
move us-doj/press $PLAIN/us-doj plain
move history-rewrite $CRYPT crypt
move history-rewrite2 $CRYPT crypt
move france-sirene-2026-11-01 $CRYPT crypt
move korea-z $CRYPT crypt
move korea-z-1104 $CRYPT crypt
df -h /mnt/data | tail -1
