#!/bin/sh
# Resume the Korean API gap downloads and the B10/B11 history build (all skip finished work), then top up the history.
B=/home/lasu/.cache/contract-signals/korea/bids; K=/home/lasu/.cache/contract-signals/korea
cd /home/lasu/coding/contract-signals
echo "=== resume-all $(date -Is)" >> $B/resume-all.log
$B/api2014.sh >> $B/api2014.log 2>&1 &
$B/api2008.sh >> $B/api2008.log 2>&1 &
$B/api2012gap.sh >> $B/api2012gap.log 2>&1 &
python3 -I tools/korea-bid-history.py >> $K/bid-history.log 2>&1 &
wait
python3 -I tools/korea-bid-history.py >> $K/bid-history.log 2>&1
echo "=== resume-all done $(date -Is)" >> $B/resume-all.log
