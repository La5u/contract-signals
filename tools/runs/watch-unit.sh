#!/bin/bash
# Generic local watcher: loops until systemd user unit $1 ends; stall = file $2 unchanged for $3 seconds (default 1800).
unit=$1; file=$2; limit=${3:-1800}
while systemctl --user is-active -q "$unit"; do
  age=$(( $(date +%s) - $(stat -c %Y "$file" 2>/dev/null || date +%s) ))
  [ "$age" -gt "$limit" ] && { echo "STALL $unit: $file unchanged ${age}s"; exit 1; }
  sleep 120
done
echo "ENDED $unit: $(systemctl --user show -p Result --value "$unit" 2>/dev/null)"; tail -3 "$file"
