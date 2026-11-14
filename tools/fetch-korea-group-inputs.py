#!/usr/bin/env python3
"""Research only: inputs of the group indicators G7, G9 and G10 (korea-labels-plan.md, 2026-10-26).

  picks   --notices FILE ("notice<TAB>ord" lines): every bidder's two 복수예비가격 picks of each opening
          (낙찰정보서비스 getOpengResultListInfoOpengCompt, one call per opening) -> group/picks.jsonl
          (notice, ord, clsfc, rbid, bizno, rank, picks, and every raw field: firm and CEO names kept as links).
  firms   --biznos FILE (one business number per line): KONEPS firm registry (사용자정보서비스
          getPrcrmntCorpBasicInfo02) -> group/firms.jsonl (every registry field, plus short names: bizno, telephone, fax, address, registration dates, CEO name);
          firms not found are recorded as such.
  registry --start --end (registration months, end inclusive): the whole firm registry by registration date
          (getPrcrmntCorpBasicInfo02, inqryDiv=1, one window per month, from 1980) -> group/registry/registry.jsonl,
          every row with every field as returned (CEO, telephone, fax, address: links) plus the window `month`.
          group/registry/done.txt lists finished months.
  changes --notices FILE ("notice<TAB>ord[<TAB>Kind,Kind]" lines): notice change history (BidPublicInfoService02
          getBidPblancListInfoChgHstry{kind}02, inqryDiv=2 by notice, every order), the listed kinds first, then the
          others until one has records -> group/changes/changes.jsonl (every field as returned, plus `notice` and
          `kind`; bidder-entry items, 사업자등록번호^…, included); a notice with none in any kind is recorded
          as such (foreign supply has no such operation: notices known only as foreign are recorded as unsupported). group/changes/done.txt lists finished notices.
  joint   --start --end (contract dates, end exclusive): contracts with two or more members (계약정보서비스
          getCntrctInfoList{Thng,Servc,Cnstwk,Frgcpt}, by day) -> group/joint/joint.jsonl (kind, contract, date, notice,
          members as [bizno, share]); group/joint/done.tsv records every finished kind-day, joint contracts or not.
  contracts --start --end: the same daily lists, every row with every field as returned (start, completion dates,
          periods, change dates, officers' names and contacts, CEO names in corpList: useful as links)
          -> korea/contract-info/<kind>/<year>/<day>.jsonl.gz, one file per kind-day (empty days included),
          written whole so a stop loses nothing; contract-info/done.tsv as for joint.
  lines   --start --end: goods contract lines (getCntrctInfoListThngDetail: item, quantity, unit price), the same way
          -> korea/contract-lines/Thng/<year>/<day>.jsonl.gz, done in contract-lines/done.tsv.

Private cache ~/.cache/contract-signals/korea/group (raw replies are not kept, except by `contracts`). Each stage resumes from its done file
and stops on the server's quota reply (LIMITED_NUMBER_OF_SERVICE_REQUESTS_EXCEEDS_ERROR) or after --max-calls; rerun
the next day. The key is read from ~/.config/contract-signals/data-go-kr.key and never written anywhere.
"""
import argparse
import gzip
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from korea_api import Client as ApiClient, CallLimit, DailyQuota, Quota, KEY_FILE, API, ROWS, QUOTA  # noqa: E402

CACHE = Path(os.environ.get('XDG_CACHE_HOME', str(Path.home() / '.cache'))) / 'contract-signals/korea/group'
PICKS = 'as/ScsbidInfoService/getOpengResultListInfoOpengCompt'
FIRMS = 'ao/UsrInfoService02/getPrcrmntCorpBasicInfo02'
JOINT = 'ao/CntrctInfoService/getCntrctInfoList'
CHANGES = 'ad/BidPublicInfoService02/getBidPblancListInfoChgHstry{}02'
CHANGE_KINDS = ('Cnstwk', 'Thng', 'Servc')   # no Frgcpt operation
KINDS = ('Thng', 'Servc', 'Cnstwk', 'Frgcpt')


class Client(ApiClient):
    def __init__(self, key, max_calls):
        super().__init__(key, max_calls, base=API, rows=ROWS, default_rows=False, quota_mode='spent', pages_total=False)

    def get(self, path, **params):
        return super().get(path, **params)

    def all_pages(self, path, **params):
        return super().all_pages(path, **params)


def done_set(path):
    return {line.rstrip('\n') for line in path.open(encoding='utf-8')} if path.exists() else set()


def run(items, work, out, done, workers):
    """work(item) -> list of output dicts; output and done lines are appended together, so a stop loses nothing."""
    lock, count = threading.Lock(), [0]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('a', encoding='utf-8') as fo, done.open('a', encoding='utf-8') as fd:
        def one(item):
            rows = work(item)
            with lock:
                for r in rows:
                    fo.write(json.dumps(r, ensure_ascii=False) + '\n')
                fd.write(item + '\n')
                fo.flush()
                fd.flush()
                count[0] += 1
                if count[0] % 500 == 0:
                    print(f'  {count[0]} of {len(items)}', flush=True)
        stopped = None
        with ThreadPoolExecutor(workers) as pool:
            # Submit in small chunks and stop at the first quota stop: queuing every item at once kept one
            # Future (and, after a stop, one exception) per item in memory.
            chunk = workers * 25
            for start in range(0, len(items), chunk):
                for f in [pool.submit(one, i) for i in items[start:start + chunk]]:
                    try:
                        f.result()
                    except Quota as stop:
                        stopped = stopped if isinstance(stopped, DailyQuota) else stop
                if stopped:
                    break
            if stopped:
                why = 'server daily quota spent' if isinstance(stopped, DailyQuota) else '--max-calls reached (not the server quota)'
                print(f'{why} after {count[0]} items; rerun later to resume', flush=True)
    return count[0]


def num(value):
    value = str(value or '').strip()
    return int(value) if value.isdigit() else None


def picks(client, args):
    wanted = [line.rstrip('\n').replace('\t', ' ') for line in args.notices.open(encoding='utf-8') if line.strip()]
    folder = CACHE / 'picks'
    done = folder / 'done.txt'
    seen = done_set(done)
    items = [i for i in dict.fromkeys(wanted) if i not in seen]
    print(f'{len(items)} openings to fetch', flush=True)

    def work(item):
        notice, order = item.split(' ')
        rows = client.all_pages(PICKS, bidNtceNo=notice, bidNtceOrd=order.zfill(3))
        return [{**r, 'notice': notice, 'ord': order.zfill(3), 'clsfc': r.get('bidClsfcNo'), 'rbid': r.get('rbidNo'),
                 'bizno': re.sub(r'\D', '', r.get('prcbdrBizno') or ''), 'rank': r.get('opengRank'),
                 'picks': [n for n in (num(r.get('drwtNo1')), num(r.get('drwtNo2'))) if n is not None]} for r in rows]
    return run(items, work, folder / 'picks.jsonl', done, args.workers)


def firms(client, args):
    wanted = [re.sub(r'\D', '', line) for line in args.biznos.open(encoding='utf-8')]
    folder = CACHE / 'firms'
    done = folder / 'done.txt'
    seen = done_set(done)
    items = [i for i in dict.fromkeys(w for w in wanted if len(w) == 10) if i not in seen]
    print(f'{len(items)} firms to fetch', flush=True)

    def work(bizno):
        _, rows = client.get(FIRMS, inqryDiv=3, bizno=bizno, pageNo=1, numOfRows=10)
        if not rows:
            return [{'bizno': bizno, 'found': False}]
        return [{**r, 'bizno': bizno, 'found': True, 'tel': r.get('telNo'), 'fax': r.get('faxNo'), 'zip': r.get('zip'),
                 'adrs': r.get('adrs'), 'dtl': r.get('dtlAdrs'), 'region': r.get('rgnCd'), 'opened': r.get('opbizDt'),
                 'registered': r.get('rgstDt'), 'changed': r.get('chgDt'), 'office': r.get('hdoffceDivNm'),
                 'employees': r.get('emplyeNum'), 'ceo': r.get('ceoNm')} for r in rows]
    return run(items, work, folder / 'firms.jsonl', done, args.workers)


def registry(client, args):
    folder = CACHE / 'registry'
    done = folder / 'done.txt'
    seen = done_set(done)
    months, y, m = [], args.start.year, args.start.month
    while (y, m) <= (args.end.year, args.end.month):
        months.append(f'{y:04d}{m:02d}')
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    items = [i for i in months if i not in seen]
    print(f'{len(items)} registration months to fetch', flush=True)

    def work(ym):
        last = (date(int(ym[:4]) + (ym[4:] == '12'), int(ym[4:]) % 12 + 1, 1) - timedelta(days=1)).strftime('%Y%m%d')
        rows = client.all_pages(FIRMS, inqryDiv=1, inqryBgnDt=f'{ym}010000', inqryEndDt=f'{last}2359')
        return [dict(r, month=ym) for r in rows]
    return run(items, work, folder / 'registry.jsonl', done, args.workers)


def changes(client, args):
    wanted = {}
    for line in args.notices.open(encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if f[0]:
            listed = [k for k in (f[2].split(',') if len(f) > 2 else []) if k in KINDS]
            first = [k for k in listed if k in CHANGE_KINDS]
            # foreign supply has no change-history operation (HTTP 400): a notice known only as foreign is unknown
            wanted.setdefault(f[0], [] if listed and not first else first + [k for k in CHANGE_KINDS if k not in first])
    folder = CACHE / 'changes'
    done = folder / 'done.txt'
    seen = done_set(done)
    items = [n for n in wanted if n not in seen]
    print(f'{len(items)} notices to fetch', flush=True)

    def work(notice):
        for kind in wanted[notice]:
            rows = client.all_pages(CHANGES.format(kind), inqryDiv=2, bidNtceNo=notice)
            if rows:
                return [dict(r, notice=notice, kind=kind) for r in rows]
        return [{'notice': notice, 'kind': None, 'unsupported': not wanted[notice]}]
    return run(items, work, folder / 'changes.jsonl', done, args.workers)


def members(text):
    """corpList '[1^name^…^share^…^^bizno],[2^…]' -> [[bizno, share]]."""
    out = []
    for part in re.findall(r'\[([^\]]*)\]', text or ''):
        f = part.split('^')
        bizno = re.sub(r'\D', '', f[-1]) if f else ''
        share = next((float(x) for x in f[1:-1] if re.fullmatch(r'\d+(\.\d+)?', x or '')), None)
        if bizno:
            out.append([bizno, share])
    return out


def joint(client, args):
    folder = CACHE / 'joint'
    done = folder / 'done.tsv'
    seen = done_set(done)
    days = []
    d = args.end - timedelta(days=1)
    while d >= args.start:
        days.append(d)
        d -= timedelta(days=1)
    items = [f'{k}\t{d.isoformat()}' for d in days for k in KINDS if f'{k}\t{d.isoformat()}' not in seen]
    print(f'{len(items)} kind-days to fetch', flush=True)

    def work(item):
        kind, day = item.split('\t')
        stamp = day.replace('-', '')
        rows = client.all_pages(JOINT + kind, inqryDiv=1, inqryBgnDt=stamp + '0000', inqryEndDt=stamp + '2359')
        out = []
        for r in rows:
            m = members(r.get('corpList'))
            if len(m) >= 2:
                out.append({'kind': kind, 'contract': r.get('untyCntrctNo'), 'date': r.get('cntrctCnclsDate') or day,
                            'notice': r.get('ntceNo'), 'joint_flag': r.get('cmmnCntrctYn'), 'members': m})
        return out
    return run(items, work, folder / 'joint.jsonl', done, args.workers)


def lines(client, args):
    """Goods contract lines (getCntrctInfoListThngDetail: item, quantity, unit price per line), by day, every field as
    returned -> korea/contract-lines/Thng/<year>/<day>.jsonl.gz (investigator patterns #4, #5a, #16, 2026-11-13)."""
    return contracts(client, args, folder=CACHE.parent / 'contract-lines', op=JOINT + 'ThngDetail', kinds=('Thng',))


def contracts(client, args, folder=None, op=None, kinds=KINDS):
    folder = folder or CACHE.parent / 'contract-info'
    done = folder / 'done.tsv'
    seen = done_set(done)
    days = [args.start + timedelta(days=i) for i in range((args.end - args.start).days)]
    items = [f'{k}\t{d.isoformat()}' for d in days for k in kinds if f'{k}\t{d.isoformat()}' not in seen]
    print(f'{len(items)} kind-days to fetch', flush=True)

    def work(item):
        kind, day = item.split('\t')
        stamp = day.replace('-', '')
        if client.spent:
            raise DailyQuota(kind)
        if client.calls >= client.max_calls:
            raise CallLimit(kind)
        path = folder / kind / day[:4] / f'{day}.jsonl.gz'
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix('.tmp')
        params = dict(inqryDiv=1, inqryBgnDt=stamp + '0000', inqryEndDt=stamp + '2359', numOfRows=ROWS)
        with gzip.open(tmp, 'wt', encoding='utf-8') as fo:  # page by page: busy days never sit in memory whole
            page, pages = 1, 1
            while page <= pages:
                total, rows = client.get(op or JOINT + kind, pageNo=page, **params)
                pages = -(-total // ROWS)
                for r in rows:
                    fo.write(json.dumps(r, ensure_ascii=False) + '\n')
                del rows
                page += 1
        tmp.replace(path)
        return []
    return run(items, work, folder / 'run.jsonl', done, args.workers)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('stage', choices=('picks', 'firms', 'registry', 'changes', 'joint', 'contracts', 'lines'))
    p.add_argument('--notices', type=Path)
    p.add_argument('--biznos', type=Path)
    p.add_argument('--start', type=date.fromisoformat)
    p.add_argument('--end', type=date.fromisoformat)
    p.add_argument('--max-calls', type=int, default=1_000_000)
    p.add_argument('--workers', type=int, default=4)
    args = p.parse_args()
    need = {'picks': ('notices',), 'firms': ('biznos',), 'registry': ('start', 'end'), 'changes': ('notices',), 'joint': ('start', 'end'), 'contracts': ('start', 'end'), 'lines': ('start', 'end')}[args.stage]
    if any(getattr(args, n) is None for n in need):
        p.error(f'{args.stage} needs --{" --".join(need)}')
    client = Client(KEY_FILE.read_text().strip(), args.max_calls)
    n = {'picks': picks, 'firms': firms, 'registry': registry, 'changes': changes, 'joint': joint, 'contracts': contracts, 'lines': lines}[args.stage](client, args)
    print(f'{n} items done, {client.calls} calls', flush=True)


if __name__ == '__main__':
    main()
