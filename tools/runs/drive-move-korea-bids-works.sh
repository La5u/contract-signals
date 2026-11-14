#!/bin/bash
# Move korea/bids/bids/works (raw bid openings, one gz per day) from the server's /data to Drive as one tar,
# deleting the local copy only after Drive's MD5 matches the streamed tar's. Runs on the server.
set -euo pipefail
SRC=/data/contract-signals/cache/korea/bids/bids
DEST=gdrive:backups/contract-signals/korea/bids-works.tar
SUM=/data/contract-signals/cache/korea/bids/works.tar.md5
cd "$SRC"
tar c works | tee >(md5sum | cut -d' ' -f1 > "$SUM") | rclone rcat "$DEST" --drive-chunk-size 64M --retries 5 --low-level-retries 20
sleep 5
local_md5=$(cat "$SUM"); remote_md5=$(rclone md5sum "$DEST" | cut -d' ' -f1)
echo "local $local_md5 remote $remote_md5"
[ -n "$local_md5" ] && [ "$local_md5" = "$remote_md5" ] || { echo "MISMATCH: kept local copy"; exit 1; }
rm -rf works
echo "moved; local copy deleted"; df -h /data | tail -1
