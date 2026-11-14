#!/bin/bash
# 2026-10-28: G1-G10 and same-rival pairs P1-P6 for the court tenders added by the wider search and the 43 new bid
# days: targets from bid-features-2026-10-28, history rebuild, openings, lists, picks/firms fetch (only new items),
# assemble, pairs, rate21 (compare with rate20). Previous outputs kept as *-before-1028.
cd /home/lasu/coding/contract-signals || exit 1
K=$HOME/.cache/contract-signals/korea; G=$K/group; B=$K/bai; F=$K/bid-features-2026-10-28.sqlite
NEW=$G/group-history-1028.sqlite   # /mnt/data has too little space for two copies; moved there when done
OLD=/mnt/data/contract-signals/korea/group-history-rivals.sqlite
echo "start $(date -Is)"
for f in targets.tsv openings.jsonl.gz picks-notices.txt firm-biznos.txt measures.tsv rivals.tsv.gz measures-pairs.tsv; do
  [ -e $G/$f ] && cp -a $G/$f $G/${f/./-before-1028.}
done
python3 -I tools/korea-group-measures.py targets --bids $F > $G/targets-1028.log 2>&1 || { echo "targets failed $?"; exit 1; }
tail -1 $G/targets-1028.log
( python3 -I tools/korea-group-measures.py openings --workers 2 > $G/openings-1028.log 2>&1
  echo "openings exit $? $(date -Is)"; tail -1 $G/openings-1028.log
  python3 -I tools/korea-group-measures.py lists > $G/lists-1028.log 2>&1; echo "lists exit $? $(date -Is)"; cat $G/lists-1028.log
  python3 -I tools/fetch-korea-group-inputs.py picks --notices $G/picks-notices.txt --workers 4 >> $G/picks.log 2>&1
  echo "picks exit $? $(date -Is)"; tail -1 $G/picks.log
  python3 -I tools/fetch-korea-group-inputs.py firms --biznos $G/firm-biznos.txt --workers 4 >> $G/firms.log 2>&1
  echo "firms exit $? $(date -Is)"; tail -1 $G/firms.log
) &
python3 -I tools/korea-group-measures.py history --workers 3 --start 2009-01-01 --end 2021-01-01 \
  --max-sqlite-bytes 8000000000 --out $NEW > $G/history-1028.log 2>&1 || { echo "history failed $?"; wait; exit 1; }
echo "history done $(date -Is)"
wait
rm -f $OLD && mv $NEW $OLD && ln -sfn $OLD $G/group-history.sqlite || { echo "move failed"; exit 1; }
echo "history moved to $OLD $(date -Is)"
python3 -I tools/korea-group-measures.py assemble --bids $F > $G/assemble-1028.log 2>&1 || { echo "assemble failed $?"; exit 1; }
echo "assemble done $(date -Is)"
python3 -I tools/korea-group-pairs.py; echo "pairs exit $? $(date -Is)"
M=G1-CO-BID,G2-ROTATION,G3-COVER,G4-TURF,G5-STABLE-GAP,G6-FUTILE,G7-PICK-MATCH,G9-SHARED-CONTACT,G10-CONSORTIUM,P1-COVER,P2-COMPLEMENT,P3-PLANNED-LOSERS,P4-ONE-HAND,P5-ONE-OFFICE,P6-PARTNERS
python3 -I tools/korea-curves.py --bids $F --measures $M --group $G/measures-pairs.tsv --json $G/rate21-collusion.json > $G/rate21-collusion.txt 2>&1; echo "collusion exit $? $(date -Is)"
python3 -I tools/korea-curves.py --bids $F --measures $M --group $G/measures-pairs.tsv --family corruption --json $G/rate21-court.json > $G/rate21-court.txt 2>&1; echo "court exit $? $(date -Is)"
python3 -I tools/korea-curves.py --bids $F --measures $M --group $G/measures-pairs.tsv --family corruption --court-links $B/links.jsonl --json $G/rate21-audit.json > $G/rate21-audit.txt 2>&1; echo "audit exit $? $(date -Is)"
echo "done $(date -Is)"
