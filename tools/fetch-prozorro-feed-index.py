#!/usr/bin/env python3
"""Index of every Prozorro tender from the public CDB API feed (public-api.prozorro.gov.ua /api/2.5/tenders, ordered by
last modification): one compact row per tender with internal id, tenderID, buyer EDRPOU, procurementMethodType, status,
dateCreated and dateModified. Contact points (names, phones, e-mails) are dropped on read, never written.

Why: the prozorro.gov.ua site search cannot list old direct awards (its date filter drops them, 1,000-result cap), so the
Ukrainian same-buyer direct-award comparison (investigator patterns #4/#7a/#7b/#8) selects candidates from this index.

Output: <out>/part-NNNNN.jsonl.gz (one per 100 pages, written whole), state.json (next offset) for resuming, fetch.log
(pages, rows, feed position as a date, rate, ETA). 1 request/second, generic user agent. Runs on the home server.

  python3 tools/fetch-prozorro-feed-index.py OUT_DIR
"""
import gzip
import json
import shutil
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FEED = 'https://public-api.prozorro.gov.ua/api/2.5/tenders'
FIELDS = 'procuringEntity,procurementMethodType,tenderID,dateCreated,status'
UA = 'contract-signals-label-research/1.0 (public open-data research)'
PAGES_PER_PART = 100
FREE = 10 * 1024 ** 3


def get(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as error:
            if attempt == 7:
                raise
            print(f'retry {attempt + 1}: {type(error).__name__}', flush=True)
            time.sleep(10 * 2 ** min(attempt, 5))


def slim(t):
    ident = (t.get('procuringEntity') or {}).get('identifier') or {}
    return {'id': t.get('id'), 'tenderID': t.get('tenderID'), 'buyer': ident.get('id'), 'scheme': ident.get('scheme'),
            'method': t.get('procurementMethodType'), 'status': t.get('status'),
            'created': t.get('dateCreated'), 'modified': t.get('dateModified')}


def position(offset):
    try:
        return datetime.fromtimestamp(float(str(offset).split('.')[0]), timezone.utc)
    except (ValueError, OSError):
        return None


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    state_path = out / 'state.json'
    # state['offset'] = feed position after the last part written whole; a restart resumes there (repeats no gap).
    state = json.loads(state_path.read_text()) if state_path.exists() else {'offset': None, 'part': 0, 'rows': 0}
    log = open(out / 'fetch.log', 'a', buffering=1)
    cursor, buffer = state['offset'], []
    started, start_pos, pages, last = time.monotonic(), None, 0, 0.0
    while True:
        if shutil.disk_usage(out).free < FREE:
            log.write('under 10 GB free, stop\n')
            return 1
        query = {'limit': 1000, 'opt_fields': FIELDS}
        if cursor:
            query['offset'] = cursor
        wait = 1.0 - (time.monotonic() - last)
        if wait > 0:
            time.sleep(wait)
        last = time.monotonic()
        page = get(FEED + '?' + urllib.parse.urlencode(query))
        rows = [slim(t) for t in page.get('data') or []]
        nxt = (page.get('next_page') or {}).get('offset')
        buffer.extend(rows)
        pages += 1
        done = not rows or not nxt or nxt == cursor
        cursor = nxt or cursor
        if buffer and (len(buffer) >= PAGES_PER_PART * 1000 or done):
            part = out / f"part-{state['part']:05d}.jsonl.gz"
            tmp = part.with_suffix('.part')
            with gzip.open(tmp, 'wt', encoding='utf-8') as f:
                for r in buffer:
                    f.write(json.dumps(r, ensure_ascii=False) + '\n')
            tmp.rename(part)
            state.update(part=state['part'] + 1, rows=state['rows'] + len(buffer), offset=cursor)
            state_path.write_text(json.dumps(state))
            buffer = []
        if done:
            log.write(f"done: {state['rows']} rows in {state['part']} parts\n")
            return 0
        pos = position(cursor)
        start_pos = start_pos or pos
        if pages % 20 == 0 and pos and start_pos:
            el = time.monotonic() - started
            covered = (pos - start_pos).total_seconds()
            left = max(0.0, (datetime.now(timezone.utc) - pos).total_seconds())
            eta = f'{left * el / covered / 60:.0f} min' if covered > 0 else '?'
            log.write(f"{datetime.now():%H:%M:%S} pages {pages}, rows {state['rows'] + len(buffer)}, feed at "
                      f"{pos:%Y-%m-%d}, {pages / el * 60:.0f} pages/min, ETA {eta}, last error none\n")


if __name__ == '__main__':
    sys.exit(main())
