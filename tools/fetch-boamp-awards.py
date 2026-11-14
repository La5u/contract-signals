#!/usr/bin/env python3
"""Every BOAMP award notice (nature='ATTRIBUTION', from March 2015), one file per publication month, every field
as returned -> ~/.cache/contract-signals/france-boamp/<YYYY-MM>.json.gz ({"where", "total", "records"}).

Resumable: a month whose file exists is skipped (files are written whole). Notices before late 2023 use the
older BOAMP schema (IDENTITE ...), later ones eForms; both are kept as they are. Progress: fetch.log beside the files.

  python3 tools/fetch-boamp-awards.py [--start 2015-03] [--end YYYY-MM (exclusive, default next month)]
"""
import argparse
import gzip
import json
import os
import shutil
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

API = 'https://www.boamp.fr/api/explore/v2.1/catalog/datasets/boamp/records'
OUT = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'contract-signals/france-boamp'
PAGE = 100
CAP = 10000   # the API refuses offset + limit above this, so a window must hold fewer rows
FREE = 10 * 1024 ** 3


def get(params):
    url = API + '?' + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as error:
            if attempt == 5:
                raise SystemExit(f'{params.get("where")} offset {params.get("offset")}: {type(error).__name__}: {error}')
            print(f'retry {attempt + 1}: {type(error).__name__}', file=sys.stderr, flush=True)
            time.sleep(10 * 2 ** attempt)


def window(start, end):
    """All records published in [start, end) (ISO dates), split in halves if the window passes the offset cap."""
    where = f"nature='ATTRIBUTION' AND dateparution >= '{start}' AND dateparution < '{end}'"
    total = get({'where': where, 'limit': 0})['total_count']
    if total >= CAP:
        a, b = date.fromisoformat(start), date.fromisoformat(end)
        mid = (a + (b - a) / 2).isoformat()
        if mid in (start, end):
            raise SystemExit(f'{start}: {total} notices in one day, above the API offset cap')
        return window(start, mid) + window(mid, end)
    records = []
    while len(records) < total:
        page = get({'where': where, 'limit': PAGE, 'offset': len(records), 'order_by': 'idweb'})['results']
        if not page:
            break
        records += page
        time.sleep(0.2)
    if len(records) != total:
        raise SystemExit(f'{start}..{end}: {len(records)} of {total} records')
    return records


def month_after(ym):
    y, m = map(int, ym.split('-'))
    return f'{y + m // 12}-{m % 12 + 1:02d}'


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--start', default='2015-03')
    p.add_argument('--end', default=month_after(date.today().strftime('%Y-%m')))
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    months, m = [], args.start
    while m < args.end:
        months.append(m)
        m = month_after(m)
    todo = [m for m in months if not (OUT / f'{m}.json.gz').exists()]
    print(f'{len(todo)} of {len(months)} months to fetch', flush=True)
    t0, n = time.time(), 0
    for i, m in enumerate(todo, 1):
        if shutil.disk_usage(OUT).free < FREE:
            raise SystemExit('under 10 GB free, stop')
        start, end = f'{m}-01', f'{month_after(m)}-01'
        records = window(start, end)
        tmp = OUT / f'{m}.json.gz.part'
        with gzip.open(tmp, 'wt', encoding='utf-8') as f:
            json.dump({'source': API, 'where': f"nature='ATTRIBUTION' AND {start} <= dateparution < {end}",
                       'total': len(records), 'records': records}, f, ensure_ascii=False)
        tmp.rename(OUT / f'{m}.json.gz')
        n += len(records)
        rate = i / (time.time() - t0)
        print(f'{m}: {len(records)} notices; {i}/{len(todo)} months, {rate * 3600:.0f}/h, '
              f'ETA {(len(todo) - i) / rate / 60:.0f} min', flush=True)
    print(f'all done, {n} notices', flush=True)


if __name__ == '__main__':
    main()
