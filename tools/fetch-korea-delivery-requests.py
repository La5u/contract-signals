#!/usr/bin/env python3
"""Download every KONEPS shopping-mall delivery request (나라장터 쇼핑몰 납품요구), the call-offs under framework and
MAS contracts that are missing from the open-standard contracts and bid results (data.go.kr 15129471,
1230000/at/ShoppingMallPrdctInfoService, registered by the owner 2026-11-04).

  requests  getDlvrReqInfoList     one row per delivery request version (number, change order, receipt date,
                                   contract, supplier name and business number, MAS flag, demanding body, amount)
  items     getDlvrReqDtlInfoList  one row per item line (product class and id, unit price, quantity, amount,
                                   delivery limit, branch office)

Every field as returned (owner 2026-11-04). Dates: inqryDiv=1 with inqryBgnDate/inqryEndDate (YYYYMMDD; the
inqryBgnDt form is ignored and returns the latest day), 999 rows a page (the cap). One DAY per query: the paging
order is not stable, so a month's 20 pages repeated 618 rows and missed 618 others (January 2002, checked
2026-11-04); a day has 1-3 pages and came back complete. A day is saved only when its distinct rows equal its
totalCount (else fetched again, at most 3 times, then listed in short.tsv and kept). Data from at least 2002. Each
page is saved as it arrives in <day>.pages/ with the day's totalCount, then joined into <YYYY>/<day>.jsonl.gz; a
changed totalCount restarts the day. Days newest first; the current month is left for a later run. On the daily quota it waits an hour and goes on; it also waits while less than 10 GB is free (owner 2026-11-04).

  python3 -I tools/fetch-korea-delivery-requests.py requests --start 2000-01 --workers 6   (one unit per operation)

--workers fetches that many days at once (operating account since 2026-11-05: 100,000 calls a day per operation).
-> ~/.cache/contract-signals/korea/delivery/<operation>/<YYYY>/<YYYY-MM-DD>.jsonl.gz
"""
import argparse
import gzip
import importlib.util
import json
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

_spec = importlib.util.spec_from_file_location('korea_api', Path(__file__).resolve().parent / 'korea_api.py')
korea_api = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(korea_api)

SERVICE = 'https://apis.data.go.kr/1230000/at/ShoppingMallPrdctInfoService/'
OPERATIONS = {'requests': 'getDlvrReqInfoList', 'items': 'getDlvrReqDtlInfoList'}
ROWS = 999
CACHE = Path.home() / '.cache/contract-signals/korea/delivery'
FREE_MIN = 10 * 1024 ** 3


def days(start, end):
    """Each day from the last day of month `end` back to the first of month `start` (both 'YYYY-MM')."""
    y, m = map(int, end.split('-'))
    last = date(y + (m == 12), m % 12 + 1, 1).toordinal() - 1
    first = date(*map(int, start.split('-')), 1).toordinal()
    for n in range(last, first - 1, -1):
        yield date.fromordinal(n)


def client(key):
    return korea_api.Client(key, base=SERVICE, rows=ROWS, timeout=180)


def wait_for_disk():
    while shutil.disk_usage(CACHE).free < FREE_MIN:
        print(f'less than 10 GB free, waiting 1 h ({time.strftime("%F %T")})', flush=True)
        time.sleep(3600)


def fetch_day(api, operation, day, folder, attempt=1, changes=0):
    target = folder / f'{day:%Y}' / f'{day}.jsonl.gz'
    target.parent.mkdir(exist_ok=True)
    pages = target.with_name(f'{day}.pages')
    pages.mkdir(exist_ok=True)
    params = dict(inqryDiv=1, inqryBgnDate=f'{day:%Y%m%d}', inqryEndDate=f'{day:%Y%m%d}')
    total_file = pages / 'total'
    page_file = lambda n: pages / f'{n:05}.jsonl.gz'

    def save(n, rows):
        part = page_file(n).with_suffix('.part')
        with gzip.open(part, 'wt', encoding='utf-8') as out:
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=False) + '\n')
        part.rename(page_file(n))

    total = int(total_file.read_text()) if total_file.exists() else None
    if total is None or not page_file(1).exists():
        first_total, rows = api.get(operation, pageNo=1, **params)
        if total is not None and first_total != total:
            for old in pages.iterdir():
                old.unlink()
        total = first_total
        save(1, rows)
        total_file.write_text(str(total))
    count = max(1, -(-total // ROWS))
    for n in range(2, count + 1):
        if page_file(n).exists():
            continue
        page_total, rows = api.get(operation, pageNo=n, **params)
        if page_total != total:   # the day changed: start it again, at most 5 times a run
            for old in pages.iterdir():
                old.unlink()
            if changes >= 5:
                print(f'{operation} {day}: total kept changing, left for the next run', flush=True)
                return
            return fetch_day(api, operation, day, folder, attempt, changes + 1)
        save(n, rows)
    lines = []
    for n in range(1, count + 1):
        with gzip.open(page_file(n), 'rt', encoding='utf-8') as f:
            lines += f.read().splitlines()
    distinct = len(set(lines))
    if distinct < total and attempt < 3:   # unstable paging: fetch the day again
        shutil.rmtree(pages)
        return fetch_day(api, operation, day, folder, attempt + 1, changes)
    if distinct < total:
        with open(folder / 'short.tsv', 'a') as f:
            f.write(f'{day}\t{total}\t{distinct}\n')
    part = target.with_suffix('.part')
    with gzip.open(part, 'wt', encoding='utf-8') as out:
        out.write(''.join(line + '\n' for line in dict.fromkeys(lines)))
    part.rename(target)
    shutil.rmtree(pages)
    if total:
        print(f'{operation} {day}: {total} rows' + (f', {distinct} distinct' if distinct < total else ''), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('operation', choices=sorted(OPERATIONS))
    parser.add_argument('--start', default='2000-01', help='first month, YYYY-MM')
    parser.add_argument('--end', help='last month, YYYY-MM (default: last month)')
    parser.add_argument('--workers', type=int, default=1, help='days fetched at once')
    args = parser.parse_args()
    today = date.today()
    end = args.end or (f'{today.year - 1}-12' if today.month == 1 else f'{today.year}-{today.month - 1:02}')
    operation = OPERATIONS[args.operation]
    folder = CACHE / args.operation
    folder.mkdir(parents=True, exist_ok=True)
    key = korea_api.KEY_FILE.read_text().strip()
    todo = iter([d for d in days(args.start, end) if not (folder / f'{d:%Y}' / f'{d}.jsonl.gz').exists()])
    lock = threading.Lock()

    def worker():
        api = client(key)
        while True:
            with lock:
                day = next(todo, None)
            if day is None:
                return
            while True:
                wait_for_disk()
                try:
                    fetch_day(api, operation, day, folder)
                    break
                except korea_api.Quota as stop:
                    why = 'daily quota reached' if isinstance(stop, korea_api.DailyQuota) else 'call limit reached'
                    print(f'{why} at {day}, waiting 1 h ({time.strftime("%F %T")})', flush=True)
                    time.sleep(3600)
                    api = client(key)

    with ThreadPoolExecutor(args.workers) as pool:
        for f in [pool.submit(worker) for _ in range(args.workers)]:
            f.result()
    print('all done', flush=True)


if __name__ == '__main__':
    main()
