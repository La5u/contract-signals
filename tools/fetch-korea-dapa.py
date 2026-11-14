#!/usr/bin/env python3
"""Download DAPA (방위사업청, 국방전자조달 D2B) contracts from data.go.kr 방위사업청_군수품조달정보 계약정보_GW
(15158419, apis.data.go.kr/1690000/CntrctInfoService; licence 이용허락범위 제한 없음).

Research only, for linking KFTC-rigged DAPA tenders (most unlinked KFTC tenders after PPS) and for contract-level
checks on defence contracts. Three operations, one month per request window (cntrctDateBegin/End, YYYYMMDD), 1,000
rows a page: domestic (getDmstcCntrctInfoList: amount, planned price, winning rate, method, winner name), facility
(getFcltyCntrctInfoList: also bid date, winning bid, construction dates) and foreign (getOutnatnCntrctInfoList:
number, winner, date only). The API gives no business registration number; winners are firm names.

Writes ~/.cache/contract-signals/korea/dapa/contracts/<kind>/<YYYY-MM>.jsonl.gz (rows as published) and
done.tsv (kind, month, totalCount, rows); a rerun skips finished months. Months run in --order: the label years
first by default (2008-2016), then the rest back to --start. Stops cleanly at the daily quota
(LIMITED_NUMBER_OF_SERVICE_REQUESTS_EXCEEDS_ERROR) or after --max-calls per operation; rerun the next day.
"""
import argparse
import gzip
import json
import os
import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from korea_api import Client, Quota as Budget, KEY_FILE, QUOTA  # noqa: E402

BASE = 'https://apis.data.go.kr/1690000/CntrctInfoService/'
KINDS = {'domestic': 'getDmstcCntrctInfoList', 'facility': 'getFcltyCntrctInfoList', 'foreign': 'getOutnatnCntrctInfoList'}
CACHE = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'contract-signals/korea/dapa/contracts'
ROWS = 1000


class Api(Client):
    def __init__(self, key, max_calls, delay):
        super().__init__(key, max_calls, base=BASE, key_param='serviceKey', type_param='_type', rows=ROWS,
                         attempts=7, backoff=15, timeout=180, delay=delay, per_operation=True,
                         limit_message='{operation}: --max-calls reached', quota_message='{operation}: daily quota',
                         retry_messages=True, tolerant_body=True)


def months(start, end, first):
    """Months [start, end] as (year, month): those in the `first` years, then the rest, newest first."""
    out = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    out.sort(reverse=True)
    return [x for x in out if x[0] in first] + [x for x in out if x[0] not in first]


def month_end(y, m):
    return (date(y + (m == 12), m % 12 + 1, 1).toordinal() - 1)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--start', default='2003-01-01', help='first month (YYYY-MM-DD)')
    p.add_argument('--end', default=date.today().isoformat(), help='last month (YYYY-MM-DD)')
    p.add_argument('--first-years', default='2008-2016', help='years fetched first (label years of the rigged tenders)')
    p.add_argument('--kinds', default='domestic,facility,foreign')
    p.add_argument('--max-calls', type=int, default=95, help='calls per operation this run (development quota 100/day)')
    p.add_argument('--delay', type=float, default=1.0, help='seconds between calls')
    args = p.parse_args(argv)
    lo, hi = (int(x) for x in args.first_years.split('-'))
    order = months(date.fromisoformat(args.start), date.fromisoformat(args.end), set(range(lo, hi + 1)))
    api = Api(KEY_FILE.read_text().strip(), args.max_calls, args.delay)
    done_file = CACHE / 'done.tsv'
    CACHE.mkdir(parents=True, exist_ok=True)
    done = {tuple(line.split('\t')[:2]) for line in done_file.read_text().splitlines()} if done_file.exists() else set()
    for kind in args.kinds.split(','):
        operation = KINDS[kind]
        (CACHE / kind).mkdir(exist_ok=True)
        fetched = 0
        try:
            for y, m in order:
                key = (kind, f'{y}-{m:02d}')
                if key in done:
                    continue
                begin, end = f'{y}{m:02d}01', date.fromordinal(month_end(y, m)).strftime('%Y%m%d')
                total, rows = api.get(operation, pageNo=1, cntrctDateBegin=begin, cntrctDateEnd=end)
                for page in range(2, -(-total // ROWS) + 1):
                    rows += api.get(operation, pageNo=page, cntrctDateBegin=begin, cntrctDateEnd=end)[1]
                if len(rows) != total:
                    print(f'{kind} {key[1]}: {len(rows)} rows for totalCount {total}', file=sys.stderr, flush=True)
                tmp = CACHE / kind / f'{key[1]}.jsonl.gz.tmp'
                with gzip.open(tmp, 'wt', encoding='utf-8') as f:
                    for r in rows:
                        f.write(json.dumps(r, ensure_ascii=False) + '\n')
                tmp.rename(CACHE / kind / f'{key[1]}.jsonl.gz')
                with open(done_file, 'a') as f:
                    f.write(f'{kind}\t{key[1]}\t{total}\t{len(rows)}\n')
                done.add(key)
                fetched += 1
                print(f'{kind} {key[1]}: {total} contracts', flush=True)
        except Budget as stop:
            print(f'stopped: {stop}', flush=True)
        left = sum(1 for y, m in order if (kind, f'{y}-{m:02d}') not in done)
        print(f'{kind}: {fetched} months this run, {left} left, {api.calls.get(operation, 0)} calls', flush=True)


if __name__ == '__main__':
    main()
