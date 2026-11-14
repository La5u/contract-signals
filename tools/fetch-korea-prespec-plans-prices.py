#!/usr/bin/env python3
"""Research only: Korean advance specifications, spec objections, procurement plans and price surveys (2026-11-04).

data.go.kr 15129437 (사전규격정보서비스), 15129462 (발주계획현황서비스), 15129415 (가격정보현황서비스), registered by the
owner on 2026-11-04 (development accounts, 1,000 calls a day per operation). Columns checked first:
research/korea-new-apis-fields.md.

Every row is kept with every field as returned, names and contacts of officials and objection writers included
(owner 2026-11-04: useful as links; private cache, never published). One gzip file per operation and window, written page by page
(999 rows) and renamed when complete; <op>/done.tsv lists finished windows. Windows: one calendar month (posting or
registration date); price lists without a date parameter are fetched once (today's list). An operation whose daily
quota is spent, or whose server keeps answering 5xx past the retries (OrderPlanSttusService goods months from 2014
on 2026-11-05: HTTP 504 after 60 s, even for one day or 10 rows), is skipped until the next run; the others continue.

  python3 tools/fetch-korea-prespec-plans-prices.py [--ops NAME ...] [--start 2002-01] [--end 2026-11]

Output: ~/.cache/contract-signals/korea/prespec/<op>/<window>.jsonl.gz. Key: ~/.config/contract-signals/data-go-kr.key.
"""
import argparse
import gzip
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from korea_api import Client, Quota, KEY_FILE, API, ROWS, QUOTA  # noqa: E402

CACHE = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'contract-signals/korea/prespec'
MIN_FREE = 10 * 2 ** 30   # owner 2026-11-04: keep 10 GB free
KINDS = ('Thng', 'Servc', 'Cnstwk', 'Frgcpt')


def month_dt(ym):
    """Posting/registration window of one month, YYYYMMDDHHMM."""
    y, m = int(ym[:4]), int(ym[4:])
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    last = (time.mktime((ny, nm, 1, 0, 0, 0, 0, 0, -1)) - 86400)
    return f'{ym}010000', time.strftime('%Y%m%d', time.localtime(last)) + '2359'


def month_date(ym):
    b, e = month_dt(ym)
    return b[:8], e[:8]


def ops():
    """name -> (path, params(window) or None for a single fetch, windowed)."""
    out = {}
    for k in KINDS:
        out[f'spec-{k}'] = (f'ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfo{k}',
                            lambda ym: dict(zip(('inqryBgnDt', 'inqryEndDt'), month_dt(ym)), inqryDiv=1))
        out[f'objection-{k}'] = (f'ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfo{k}',
                                 lambda ym: dict(zip(('inqryBgnDt', 'inqryEndDt'), month_dt(ym)), inqryDiv=1))
        out[f'plan-{k}'] = (f'ao/OrderPlanSttusService/getOrderPlanSttusList{k}',
                            lambda ym: dict(zip(('inqryBgnDt', 'inqryEndDt'), month_dt(ym)), inqryDiv=1,
                                            orderBgnYm='200001', orderEndYm='203912'))
    out['price-total'] = ('ao/PriceInfoService/getPriceInfoListFcltyCmmnMtrilTotal',
                          lambda ym: dict(zip(('inqryBgnDate', 'inqryEndDate'), month_date(ym)), inqryDiv=1))
    out['price-std-unit'] = ('ao/PriceInfoService/getStdMarkUprcinfoList',
                             lambda ym: dict(zip(('inqryBgnDate', 'inqryEndDate'), month_date(ym)), inqryDiv=1))
    for name, op in (('price-civil', 'FcltyCmmnMtrilEngrk'), ('price-building', 'FcltyCmmnMtrilBildng'),
                     ('price-mechanical', 'FcltyCmmnMtrilMchnEqp'), ('price-electrical', 'FcltyCmmnMtrilElctyIrmc'),
                     ('market-civil', 'MrktCnstrctPcEngrk'), ('market-building', 'MrktCnstrctPcBildng'),
                     ('market-mechanical', 'MrktCnstrctPcMchnEqp')):
        out[name] = (f'ao/PriceInfoService/getPriceInfoList{op}', None)
    out['work-codes'] = ('ao/PriceInfoService/getCnsttyClsfcInfoList', None)
    out['resource-codes'] = ('ao/PriceInfoService/getNetRsceinfoList', None)
    return out


def get(key, path, params):
    return Client(key, base=API, rows=ROWS, timeout=200, raw_errors=True, direct=False).get(path, **params)


def fetch(key, name, path, params, window):
    folder = CACHE / name
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f'{window}.jsonl.gz'
    tmp = folder / f'{window}.tmp'
    calls, page, pages, n = 0, 1, 1, 0
    with gzip.open(tmp, 'wt', encoding='utf-8') as fo:
        while page <= pages:
            total, rows = get(key, path, dict(params, pageNo=page))
            calls += 1
            pages = -(-total // ROWS)
            for r in rows:
                fo.write(json.dumps(r, ensure_ascii=False) + '\n')
                n += 1
            page += 1
    tmp.replace(out)
    with (folder / 'done.tsv').open('a', encoding='utf-8') as fd:
        fd.write(f'{window}\t{n}\n')
    return calls


def months(start, end):
    y, m = int(start[:4]), int(start[5:7])
    while f'{y:04d}-{m:02d}' <= end:
        yield f'{y:04d}{m:02d}'
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--ops', nargs='*')
    p.add_argument('--start', default='2002-01')
    p.add_argument('--end', default=time.strftime('%Y-%m'))
    args = p.parse_args()
    key = KEY_FILE.read_text().strip()
    table = ops()
    names = args.ops or list(table)
    left = 0
    for name in names:
        path, params = table[name]
        folder = CACHE / name
        done = {line.split('\t')[0] for line in (folder / 'done.tsv').open(encoding='utf-8')} \
            if (folder / 'done.tsv').exists() else set()
        windows = ['current'] if params is None else list(months(args.start, args.end))
        todo = [w for w in windows if w not in done]
        calls = 0
        try:
            for w in todo:
                if shutil.disk_usage(CACHE.parent).free < MIN_FREE:
                    print(f'{name}: less than 10 GB free, stopping', flush=True)
                    raise SystemExit(3)
                calls += fetch(key, name, path, {} if params is None else params(w), w)
                todo = todo[1:]
        except Quota:
            print(f'{name}: daily quota spent after {calls} calls, {len(todo)} windows left', flush=True)
        except SystemExit as error:   # a gateway timeout that outlasted the retries: try this operation next run
            if 'HTTP Error 5' not in str(error) and '"99"' not in str(error) and "'99'" not in str(error):
                raise
            print(f'{name}: {str(error)[-60:]} after the retries, {len(todo)} windows left, next run', flush=True)
        else:
            print(f'{name}: complete ({calls} calls)', flush=True)
        left += len(todo)
    print(f'{left} windows left', flush=True)


if __name__ == '__main__':
    main()
