#!/bin/bash
# Opening dates of labelled notices without bid rows (by notice number), then those days' bids.
set -e
cd /home/lasu/coding/contract-signals
python3 -I tools/fetch-korea-bid-results.py openings --notices /home/lasu/.cache/contract-signals/korea/bids-missing-label-notices.txt --max-calls 50000
python3 -I -c "
import os
B=os.path.expanduser('~/.cache/contract-signals/korea/')
want=set(open(B+'bids-missing-label-notices.txt').read().split())
days=sorted({l.split('\t')[1].strip()[:10] for l in open(B+'bids/bids/openings.tsv') if l.split('\t')[0] in want and len(l.split('\t'))>1})
open(B+'bids-label-gap-days.txt','w').write(''.join(d+'\n' for d in days)); print(len(days),'days')"
python3 -I tools/fetch-korea-bid-results.py bids --days /home/lasu/.cache/contract-signals/korea/bids-label-gap-days.txt --workers 24 --page-workers 4 --max-calls 400000
echo GAPS DONE
