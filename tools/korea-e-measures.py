#!/usr/bin/env python3
"""Research only, offline: E1, H1, H2, S1–S4 fixed in korea-labels-plan.md on 2026-11-04 15:30.

Inputs under --base (default ~/.cache/contract-signals/korea): group/targets.tsv, group/openings.jsonl.gz (single
winner, as Y1), new-sources.sqlite (contracts, specs, objections; tools/korea-new-sources.py), group/changes/changes.jsonl
(change history of the labelled and G7/G9 sample notices), bids/announcements/*/*.jsonl.gz (BidPublicInfoService
notices from 2009: bfSpecRgstNo, ntceInsttCd, bidNtceDt, bidClseDt). No network, no source-cache mutations.

build -> --out (default group/measures-e.tsv), one row per target notice/order, empty = unknown:
  E1  works/services: (total completion − start + 1 − period-text days) / period-text days, the winner's contract
      (contract-info notice = T's notice, winner among its members; the largest if several)
  H1  distinct change times of T's notice (all orders), bidder-entry rows (item names 사업자등록번호) left out;
      0 when the notice was fetched and has none; unknown for notices outside the change sample
  H2  days from T's last such change to T's bid deadline; unknown without changes; negative (changed after the
      deadline) kept in H2_NEGATIVE and not rated, as Y4
  S1  1 = no advance spec, 0 = one; T noticed from 2016 and its buyer (ntceInsttCd) has at least one spec-linked notice
      that year
  S2  days from the spec's posting to its comment deadline (the shortest if several specs)
  S3  objections (reply number 0) to T's specs; 0 with a spec and none
  S4  1 = a firm that objected (normalised name) is the winner, 0 = objections and none is; unknown otherwise
A spec belongs to T through the notice's bfSpecRgstNo or the spec's notice list (spec_notices).

build-v -> group/measures-v.tsv (same keys; registry group/registry/registry.jsonl, emplyeNum 0 or missing = unknown):
  V1  T's contract amount (totCntrctAmt, else thtmCntrctAmt) / the winner's employees, as a percentile (0–100) among
      all contract-info contracts of the same business kind (Thng, Servc, Cnstwk, Frgcpt) and signing year, each
      contract taken with its lead firm (first member)
  V2  amount of the winner's other works/services contracts running on T's signing date (start, else signing date,
      ≤ date ≤ total completion) / the winner's employees, as a percentile among targets of the same kind and year
      (the plan says among contracts; computing it for every contract is not worth the pass, the 265k comparisons
      are the market sample)
  T's contract is found as for E1 (notice = T's notice, winner among members, the largest). Pass 1 writes one line per
  contract change to --tmp, `sort` keeps the latest change of each contract, so memory stays small.

build-l -> group/measures-l.tsv (plans: prespec/plan-*/<month>.jsonl.gz, the latest change of each orderPlanUntyNo;
a plan belongs to T when its bidNtceNoList names T's notice, all orders; the lists start in 2016):
  L1  1 = T has no plan, 0 = one; only where T's buyer (ntceInsttCd) has a plan-linked notice of the same kind
      (goods, services, works, foreign) that year (as S1)
  L2  T's estimated price (presmptPrce) / the summed sumOrderAmt of T's plans; unknown without both (the plan's
      fallback to the award amount is left out: the price is missing for few notices)
  L3  1 = a plan of T is open competition (일반경쟁) and T is not; 0 = both open; unknown otherwise
  L4  1 = a plan of T lists two or more distinct notices, 0 = its plans list only T's
  Works plans stop at 2005-03 while the plans service answers 504 for later months (2026-11-05 on), so works
  tenders are left out of L1 (no buyer-year has a works plan link) until those months arrive.

build-spec --meta META.tsv.gz -> group/measures-spec.tsv (META from tools/korea-spec-meta.py; T's specs as for S1–S4,
from 2016 on as there; spec buyer = specs.buyer_name):
  SA  SPEC-AUTHOR: 1 = a name property of a document of T's specs (author, last saved by, company, title, ...)
      equals, after the firm-name normalisation of the KFTC matcher, the registry name of a bidder of T, or holds
      a bidder's 10-digit business number (as 123-45-67890 or 1234567890); 0 = T's documents carry names and none does; unknown without names
  ST  SPEC-TEMPLATE: 1 = a document of T's specs has a creation second that documents of at least 2 and at most
      5 distinct buyers share (6 or more = a stock template); 0 = documents with creation times, none shared so;
      unknown without creation times

rate -> --json and stdout: the Y tool's rating (korea-new-measures.py, korea-curves.py machinery): one CV-chosen range
per continuous measure with the value-band control deciding; S1 and S4 are fixed yes/no checks; S1 also within
business type (value x type), as the plan rates it within business kind; E1 and S1 report value x type next to value.

  python3 -I tools/korea-e-measures.py build
  python3 -I tools/korea-e-measures.py build-v --tmp /mnt/data/contract-signals/korea/sqltmp
  python3 -I tools/korea-e-measures.py build-l
  python3 -I tools/korea-e-measures.py rate --only V1,V2 --group ~/.cache/contract-signals/korea/group/measures-v.tsv ...
  python3 -I tools/korea-e-measures.py rate --family collusion --json OUT.json
  python3 -I tools/korea-e-measures.py rate --family corruption --court-links ~/.cache/contract-signals/korea/bai/links.jsonl --json OUT.json
"""
import argparse
from array import array
import bisect
import os
import subprocess
import datetime as dt
import gzip
import importlib.util
import json
import re
import resource
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASE = Path.home() / '.cache/contract-signals/korea'
NAMES = {'E1-TERM-EXTENSION': 'E1', 'H1-NOTICE-CHANGES': 'H1', 'H2-LATE-CHANGE': 'H2', 'S1-NO-PRESPEC': 'S1',
         'S2-COMMENT-WINDOW': 'S2', 'S3-OBJECTIONS': 'S3', 'S4-OBJECTOR-WON': 'S4',
         'V1-CAPACITY': 'V1', 'V2-OVERLOAD': 'V2', 'L1-UNPLANNED': 'L1', 'L2-PLAN-GROWTH': 'L2',
         'L3-METHOD-CHANGE': 'L3', 'L4-PLAN-SPLIT': 'L4', 'SPEC-AUTHOR': 'SA', 'SPEC-TEMPLATE': 'ST'}
YES_NO = {'S1-NO-PRESPEC', 'S4-OBJECTOR-WON', 'L1-UNPLANNED', 'L3-METHOD-CHANGE', 'L4-PLAN-SPLIT', 'SPEC-AUTHOR',
          'SPEC-TEMPLATE'}
BY_TYPE = {'E1-TERM-EXTENSION', 'S1-NO-PRESPEC', 'L1-UNPLANNED'}
WITHIN_TYPE = {'S1-NO-PRESPEC', 'L1-UNPLANNED'}   # decided by value x type
FIELD = {f: re.compile(rf'"{f}"\s*:\s*"([^"]*)"') for f in ('bidNtceNo', 'bidNtceOrd', 'ntceInsttCd', 'bidNtceDt',
                                                             'bidClseDt', 'bfSpecRgstNo', 'presmptPrce',
                                                             'cntrctCnclsMthdNm')}


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def when(s):
    try:
        return dt.datetime.fromisoformat(str(s).strip()[:19])
    except ValueError:
        return None


def day(s):
    t = when(s)
    return t.date() if t else None


def build(args):
    base = args.base
    norm = load('kftc_match', 'match-korea-kftc-tenders.py').norm_name
    targets = {}
    for line in (base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        targets[n, o] = (dt.date.fromordinal(int(d)), role)
    notices = {n for n, _ in targets}
    winners = {}
    with gzip.open(base / 'group/openings.jsonl.gz', 'rt') as f:
        for r in map(json.loads, f):
            ws = [b for b, _, won in r['bidders'] if won]
            if len(ws) == 1 and (r['notice'], r['ord']) in targets:
                winners[r['notice'], r['ord']] = ws[0]
    values = {k: {} for k in targets}
    print(f'{len(targets)} targets, {len(winners)} with one winner', flush=True)

    db = sqlite3.connect(f'file:{args.sources}?mode=ro', uri=True)
    spec_of = defaultdict(set)
    for no, n in db.execute('SELECT spec_no, notice FROM spec_notices'):
        spec_of[n].add(no)
    # Announcements: every notice (buyer-years with specs need all of them), a few fields by regex.
    ann, spec_buyer_years = {}, set()
    files = sorted((base / 'bids/announcements').glob('*/*.jsonl.gz'))
    for i, p in enumerate(files):
        with gzip.open(p, 'rt', encoding='utf-8-sig') as f:
            for line in f:
                g = {k: (m[1].strip() if (m := rx.search(line)) else '') for k, rx in FIELD.items()}
                n = g['bidNtceNo'][:11] if g['bidNtceNo'].isdigit() else g['bidNtceNo']
                o = g['bidNtceOrd'].zfill(3)
                if g['bfSpecRgstNo']:
                    spec_of[n].add(g['bfSpecRgstNo'])
                if g['bfSpecRgstNo'] or n in spec_of:
                    noticed = day(g['bidNtceDt'])
                    if noticed and g['ntceInsttCd']:
                        spec_buyer_years.add((g['ntceInsttCd'], noticed.year))
                if n in notices:
                    old = ann.get((n, o))
                    if old is None or g['bidNtceDt'] >= old['bidNtceDt']:   # the latest record of this order
                        ann[n, o] = {**g, 'kind': p.parent.name}
        if i % 500 == 0:
            print(f'announcement files {i}/{len(files)}', flush=True)
    print(f'{len(ann)} target orders in announcements', flush=True)

    specs = {no: (when(posted), when(close)) for no, posted, close in
             db.execute('SELECT spec_no, posted, comment_close FROM specs')}
    objections = defaultdict(set)
    for no, opinion, firm in db.execute("SELECT spec_no, opinion_no, firm FROM objections WHERE reply_no IN ('0', '00', '000')"):
        objections[no].add((opinion, norm(firm or '')))

    seen, objectors = Counter(), {}
    for k, a in ann.items():
        if k not in targets:
            continue
        noticed = day(a['bidNtceDt'])
        if not noticed or noticed < dt.date(2016, 1, 1):
            continue
        sp = {s for s in spec_of.get(k[0], ()) if s in specs}
        if sp:
            values[k]['S1'] = 0
            windows = [(c - p).total_seconds() / 86400 for p, c in (specs[s] for s in sp)
                       if p and c and c.year >= 2000 and c >= p]   # 1900-01-01 = no deadline given
            if windows:
                values[k]['S2'] = min(windows)
            obj = set().union(*(objections.get(s, set()) for s in sp))
            values[k]['S3'] = len({(s, o) for s in sp for o, _ in objections.get(s, ())})
            if obj and winners.get(k):
                objectors[k] = {nm for _, nm in obj if nm}
        elif (a['ntceInsttCd'], noticed.year) in spec_buyer_years:
            values[k]['S1'] = 1
        seen['spec_era'] += 1
    # S4: the winner's name from the bid result rows of its opening day (bids/bids/<kind>/<day>.jsonl.gz).
    days = {targets[k][0].isoformat() for k in objectors}
    names = defaultdict(set)
    want = {(k[0], winners[k]) for k in objectors}
    want_notices = {n for n, _ in want}
    for p in sorted(x for x in (base / 'bids/bids').glob('*/*.jsonl.gz') if x.name[:10] in days):
        with gzip.open(p, 'rt', encoding='utf-8-sig') as f:
            for line in f:
                m = re.search(r'"bidNtceNo"\s*:\s*"(\d{11})', line)
                if not m or m[1] not in want_notices:
                    continue
                r = json.loads(line)
                biz = re.sub(r'\D', '', str(r.get('bidprcCorpBizrno') or ''))
                if (m[1], biz) in want and r.get('bidprcCorpNm'):
                    names[biz].add(norm(r['bidprcCorpNm']))
    for k, objs in objectors.items():
        if names.get(winners[k]):
            values[k]['S4'] = int(bool(objs & names[winners[k]]))
    print(f'S ready {dict(seen)}; S4 known {sum("S4" in v for v in values.values())} of {len(objectors)} with objections', flush=True)

    # E1: the winner's contract-info contract for T's notice.
    best = {}
    by_notice = defaultdict(list)
    for k in targets:
        by_notice[k[0]].append(k)
    # Read straight from the contract-info day files (a full contracts table needs > 16 GB to build): works and
    # services rows of target notices, the latest change of each contract, as korea-new-sources.py keeps it.
    ns = load('new_sources', 'korea-new-sources.py')
    latest = {}
    for i, (kind, path) in enumerate(ns.completed_files('contracts', None)):
        if kind not in ('Cnstwk', 'Servc'):
            continue
        with gzip.open(path, 'rt', encoding='utf-8-sig') as f:
            for line in f:
                m = re.search(r'"ntceNo"\s*:\s*"(\d{11})', line)
                if not m or m[1] not in by_notice:
                    continue
                row, mem, changed, _ = ns.transform('contracts', json.loads(line), kind)
                if row[0] and (row[0] not in latest or changed >= latest[row[0]][0]):
                    latest[row[0]] = (changed, row, {x[3] for x in mem})
        if i % 2000 == 0:
            print(f'contract files {i}', flush=True)
    candidates, members = [], {}
    for changed, row, biz in latest.values():
        candidates.append((row[0], row[1], row[3], row[9], row[14], row[16], row[18]))
        members[row[0]] = biz
    for unty, kind, n, amount, start, done, pdays in candidates:
        for k in by_notice.get((n or '')[:11], ()):
            if winners.get(k) in members.get(unty, ()):
                a, b = day(start), day(done)
                if a and b and pdays and pdays > 0:
                    e1 = ((b - a).days + 1 - pdays) / pdays
                    if k not in best or (amount or 0) > best[k][0]:
                        best[k] = (amount or 0, e1)
    for k, (_, e1) in best.items():
        values[k]['E1'] = e1
    db.close()
    print(f'E1 ready ({len(best)})', flush=True)

    # H1, H2: change history of the sampled notices.
    fetched, unsupported, changes = set(), set(), defaultdict(set)
    with (base / 'group/changes/changes.jsonl').open() as f:
        for r in map(json.loads, f):
            fetched.add(r['notice'])
            if r.get('unsupported'):
                unsupported.add(r['notice'])
            if r.get('chgDt') and '사업자등록번호' not in (r.get('chgItemNm') or ''):
                changes[r['notice']].add(r['chgDt'])
    for k in targets:
        if k[0] not in fetched or k[0] in unsupported:
            continue
        times = sorted(t for t in map(when, changes.get(k[0], ())) if t)
        values[k]['H1'] = len(times)
        close = when(ann.get(k, {}).get('bidClseDt'))
        if times and close:
            gap = (close - times[-1]).total_seconds() / 86400
            values[k]['H2' if gap >= 0 else 'H2_NEGATIVE'] = gap
    print('H ready', flush=True)

    columns = [*NAMES.values(), 'H2_NEGATIVE']
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('w') as f:
        f.write('\t'.join(['notice', 'ord', *columns]) + '\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in columns)]) + '\n')
    print(f'-> {args.out}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB')
    for c in columns:
        print(c, dict(Counter(targets[k][1] for k, v in values.items() if c in v)))


def build_v(args):
    base = args.base
    targets = {}
    for line in (base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        targets[n, o] = role
    winners = {}
    with gzip.open(base / 'group/openings.jsonl.gz', 'rt') as f:
        for r in map(json.loads, f):
            ws = [b for b, _, won in r['bidders'] if won]
            if len(ws) == 1 and (r['notice'], r['ord']) in targets:
                winners[r['notice'], r['ord']] = ws[0]
    by_notice = defaultdict(list)
    for k in winners:
        by_notice[k[0]].append(k)
    emp = {}
    with (base / 'group/registry/registry.jsonl').open() as f:
        for line in f:
            m = re.search(r'"bizno": "(\d{10})"', line)
            e = re.search(r'"emplyeNum": "(\d+)"', line)
            if m and e and int(e[1]) > 0:
                emp[m[1]] = int(e[1])
    print(f'{len(winners)} targets with one winner; {len(emp)} firms with employees', flush=True)

    # Pass 1: one line per contract change -> tmp, then keep the latest change of each contract.
    ns = load('new_sources', 'korea-new-sources.py')
    args.tmp.mkdir(parents=True, exist_ok=True)
    raw, latest = args.tmp / 'v-contracts.tsv', args.tmp / 'v-latest.tsv'
    if not latest.exists():
        with raw.open('w') as out:
            for i, (kind, path) in enumerate(ns.completed_files('contracts', None)):
                with gzip.open(path, 'rt', encoding='utf-8-sig') as f:
                    for line in f:
                        r = json.loads(line)
                        row, mem, changed, _ = ns.transform('contracts', r, kind)
                        amount = row[9] or row[10]
                        if not row[0] or not amount or not mem:
                            continue
                        signed = row[6] or row[7]
                        out.write('\t'.join(str(x or '') for x in (
                            row[0], changed, kind, signed, amount, row[14], row[16], (row[3] or '')[:11],
                            ','.join(x[3] for x in mem))) + '\n')
                if i % 2000 == 0:
                    print(f'contract files {i}', flush=True)
        env = {**os.environ, 'LC_ALL': 'C'}
        subprocess.run(f"sort -t'\t' -k1,1 -k2,2r -S 400M -T '{args.tmp}' '{raw}' | sort -t'\t' -k1,1 -u -s -S 400M "
                       f"-T '{args.tmp}' > '{latest}.part' && mv '{latest}.part' '{latest}'", shell=True, check=True, env=env)
        raw.unlink()
    # Pass 2: V1 market (lead firm of every contract), T's contracts, the winners' running works/services contracts.
    market = defaultdict(lambda: array('d'))   # ~15M ratios: 8 bytes each, not a float object
    tcontract = {}
    running = defaultdict(lambda: array('d'))   # per winner: start ordinal, completion ordinal, amount, repeated
    wanted = set(winners.values())
    with latest.open() as f:
        for line in f:
            unty, _, kind, signed, amount, start, done, notice, biz = line.rstrip('\n').split('\t')
            amount, biz = float(amount), biz.split(',')
            signed_d = day(signed)
            if not signed_d:
                continue
            if biz[0] in emp:
                market[kind, signed_d.year].append(amount / emp[biz[0]])
            for k in by_notice.get(notice, ()):
                if winners[k] in biz and (k not in tcontract or amount > tcontract[k][1]):
                    tcontract[k] = (unty, amount, kind, signed_d, day(start) or signed_d, day(done))
            if kind in ('Cnstwk', 'Servc') and day(done):
                for b in set(biz) & wanted:
                    running[b].extend(((day(start) or signed_d).toordinal(), day(done).toordinal(), amount))
    for g in list(market):
        market[g] = array('d', sorted(market[g]))
    values = {k: {} for k in targets}
    v2_raw = {}
    for k, (unty, amount, kind, signed_d, t_start, t_done) in tcontract.items():
        e = emp.get(winners[k])
        if not e:
            continue
        m = market.get((kind, signed_d.year))
        if m:
            values[k]['V1'] = 100 * bisect.bisect_left(m, amount / e) / len(m)
        r, d = running.get(winners[k]), signed_d.toordinal()
        if r:
            busy = sum(r[i + 2] for i in range(0, len(r), 3) if r[i] <= d <= r[i + 1])
            if kind in ('Cnstwk', 'Servc') and t_done and t_start <= signed_d <= t_done:
                busy -= amount   # T's own contract is not "other" work
            v2_raw[k] = (kind, signed_d.year, max(busy, 0) / e)
    groups = defaultdict(list)
    for kind, year, x in v2_raw.values():
        groups[kind, year].append(x)
    for v in groups.values():
        v.sort()
    for k, (kind, year, x) in v2_raw.items():
        g = groups[kind, year]
        values[k]['V2'] = 100 * bisect.bisect_left(g, x) / len(g)
    out = args.out or base / 'group/measures-v.tsv'
    with out.open('w') as f:
        f.write('notice\tord\tV1\tV2\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in ('V1', 'V2'))]) + '\n')
    print(f'-> {out}; T contracts {len(tcontract)}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB')
    for c in ('V1', 'V2'):
        print(c, dict(Counter(targets[k] for k, v in values.items() if c in v)))


def notice_ref(x):
    """A bidNtceNoList entry -> T's notice key: 14 digits = notice (11) + order (3); new-style R... numbers as is."""
    x = x.strip()
    if re.fullmatch(r'\d{14,}', x):
        return x[:11]
    m = re.match(r'R\d{2}[A-Z]{2}\d{8}', x)
    return m[0] if m else None


def build_l(args):
    base = args.base
    targets = {}
    for line in (base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        targets[n, o] = role
    notices = {n for n, _ in targets}
    plans = {}   # plan number -> (changed, amount, method, notices)
    for p in sorted((base / 'prespec').glob('plan-*/*.jsonl.gz')):
        if p.parent.is_symlink():
            continue
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            for line in f:
                if '"bidNtceNoList": ""' in line:
                    continue
                r = json.loads(line)
                refs = {x for x in map(notice_ref, (r.get('bidNtceNoList') or '').split(',')) if x}
                no = r.get('orderPlanUntyNo') or ''
                if not refs or not no:
                    continue
                changed = r.get('chgDt') or r.get('nticeDt') or ''
                if no not in plans or changed >= plans[no][0]:
                    try:
                        amount = float(r.get('sumOrderAmt') or 0)
                    except ValueError:
                        amount = 0
                    plans[no] = (changed, amount, (r.get('cntrctMthdNm') or '').strip(), frozenset(refs))
    plans_of = defaultdict(list)
    for no, (_, amount, method, refs) in plans.items():
        for n in refs:
            plans_of[n].append((amount, method, refs))
    print(f'{len(plans)} plan lines with notices, {len(plans_of)} notices linked', flush=True)
    ann, plan_buyer_years = {}, set()
    for i, p in enumerate(sorted((base / 'bids/announcements').glob('*/*.jsonl.gz'))):
        with gzip.open(p, 'rt', encoding='utf-8-sig') as f:
            for line in f:
                g = {k: (m[1].strip() if (m := rx.search(line)) else '') for k, rx in FIELD.items()}
                n = g['bidNtceNo'][:11] if g['bidNtceNo'].isdigit() else g['bidNtceNo']
                noticed = day(g['bidNtceDt'])
                if n in plans_of and noticed and g['ntceInsttCd']:
                    plan_buyer_years.add((g['ntceInsttCd'], noticed.year, p.parent.name))
                k = (n, g['bidNtceOrd'].zfill(3))
                if n in notices and (k not in ann or g['bidNtceDt'] >= ann[k]['bidNtceDt']):
                    ann[k] = {**g, 'kind': p.parent.name}
        if i % 500 == 0:
            print(f'announcement files {i}', flush=True)
    values = {k: {} for k in targets}
    for k, a in ann.items():
        if k not in targets:
            continue
        noticed = day(a['bidNtceDt'])
        ps = plans_of.get(k[0], [])
        if ps:
            values[k]['L1'] = 0
            total = sum(x[0] for x in ps)
            try:
                price = float(a['presmptPrce'] or 0)
            except ValueError:
                price = 0
            if price > 0 and total > 0:
                values[k]['L2'] = price / total
            mine = a['cntrctCnclsMthdNm']
            if mine and any(m == '일반경쟁' for _, m, _ in ps):
                values[k]['L3'] = int(mine != '일반경쟁')
            values[k]['L4'] = int(any(len(refs) >= 2 for _, _, refs in ps))
        elif noticed and (a['ntceInsttCd'], noticed.year, a['kind']) in plan_buyer_years:
            values[k]['L1'] = 1
    out = args.out or base / 'group/measures-l.tsv'
    cols = ('L1', 'L2', 'L3', 'L4')
    with out.open('w') as f:
        f.write('notice\tord\t' + '\t'.join(cols) + '\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in cols)]) + '\n')
    print(f'-> {out}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB')
    for c in cols:
        print(c, dict(Counter(targets[k] for k, v in values.items() if c in v)),
              'yes among labels' if c != 'L2' else '',
              sum(1 for k, v in values.items() if v.get(c) == 1 and targets[k] == 'label') if c != 'L2' else '')


def build_spec(args):
    base = args.base
    norm = load('kftc_match', 'match-korea-kftc-tenders.py').norm_name
    targets = {}
    for line in (base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        targets[n, o] = role
    notices = {n for n, _ in targets}
    bidders = {}
    with gzip.open(base / 'group/openings.jsonl.gz', 'rt') as f:
        for r in map(json.loads, f):
            if (r['notice'], r['ord']) in targets:
                bidders[r['notice'], r['ord']] = {b for b, _, _ in r['bidders']}
    wanted = set().union(*bidders.values())
    firm_name = {}
    with (base / 'group/registry/registry.jsonl').open() as f:
        for line in f:
            m = re.search(r'"bizno": "(\d{10})", "corpNm": "([^"]*)"', line)
            if m and m[1] in wanted:
                firm_name[m[1]] = norm(m[2])
    db = sqlite3.connect(f'file:{args.sources}?mode=ro', uri=True)
    spec_of = defaultdict(set)
    for no, n in db.execute('SELECT spec_no, notice FROM spec_notices'):
        if n in notices:
            spec_of[n].add(no)
    buyer_id = {}
    spec_buyer = {}
    for no, buyer in db.execute('SELECT spec_no, buyer_name FROM specs'):
        spec_buyer[no] = buyer_id.setdefault(buyer or '', len(buyer_id))
    db.close()
    # One pass over the announcements (was two): spec links, and the first-seen date of every target notice, kept
    # below for the notices that end up with specs. Each part reads the line exactly as its own pass did.
    first_seen = {}
    for p in sorted((base / 'bids/announcements').glob('*/*.jsonl.gz')):
        with gzip.open(p, 'rt', encoding='utf-8-sig') as f:
            for line in f:
                m = FIELD['bidNtceNo'].search(line)
                n = m[1][:11] if m and m[1].isdigit() else (m[1] if m else '')
                if n in notices and n not in first_seen:
                    first_seen[n] = day((FIELD['bidNtceDt'].search(line) or [None, ''])[1])
                if '"bfSpecRgstNo": ""' in line:
                    continue
                g = {k: (m[1].strip() if (m := FIELD[k].search(line)) else '') for k in ('bidNtceNo', 'bfSpecRgstNo')}
                n = g['bidNtceNo'][:11] if g['bidNtceNo'].isdigit() else g['bidNtceNo']
                if n in notices and g['bfSpecRgstNo']:
                    spec_of[n].add(g['bfSpecRgstNo'])
    noticed = {n: d for n, d in first_seen.items() if n in spec_of}
    want_specs = set().union(*spec_of.values()) if spec_of else set()
    print(f'{len(spec_of)} target notices with specs ({len(want_specs)} specs); {len(firm_name)} bidder names', flush=True)
    docs = defaultdict(list)         # spec -> [(names, created)] for T's specs
    stamp_buyers = {}                # creation second -> up to 6 distinct buyer ids, over all specs
    with gzip.open(args.meta, 'rt', encoding='utf-8') as f:
        for line in f:
            spec, _, _, names, created = line.rstrip('\n').split('\t')
            if created and created[:4] >= '1995':
                b = spec_buyer.get(spec)
                if b is not None:
                    seen = stamp_buyers.setdefault(created, ())
                    if len(seen) < 6 and b not in seen:
                        stamp_buyers[created] = seen + (b,)
            if spec in want_specs:
                docs[spec].append((names.split('\x1f') if names else [], created if created[:4] >= '1995' else ''))
    values = {k: {} for k in targets}
    examples = []
    for k in targets:
        if not noticed.get(k[0]) or noticed[k[0]] < dt.date(2016, 1, 1):
            continue
        ds = [d for s in spec_of.get(k[0], ()) for d in docs.get(s, ())]
        if not ds:
            continue
        names = {x for nm, _ in ds for x in nm}
        if names and k in bidders:
            normed = {norm(x) for x in names} - {''}
            digits = {d for x in names for d in re.findall(r'\d{3}-?\d{2}-?\d{5}', x)}
            digits = {re.sub(r'\D', '', d) for d in digits}
            hit = [b for b in bidders[k]
                   if (firm_name.get(b) and len(firm_name[b]) >= 2 and firm_name[b] in normed)
                   or (len(b) == 10 and b in digits)]
            values[k]['SA'] = int(bool(hit))
            if hit and len(examples) < 40:
                examples.append((k, targets[k], firm_name.get(hit[0]), sorted(names)[:6]))
        stamps = {c for _, c in ds if c}
        if stamps:
            values[k]['ST'] = int(any(2 <= len(stamp_buyers.get(c, ())) <= 5 for c in stamps))
    out = args.out or base / 'group/measures-spec.tsv'
    with out.open('w') as f:
        f.write('notice\tord\tSA\tST\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in ('SA', 'ST'))]) + '\n')
    print(f'-> {out}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB')
    for e in examples:
        print('SA match', *e)
    for c in ('SA', 'ST'):
        print(c, dict(Counter(targets[k] for k, v in values.items() if c in v)), 'yes',
              dict(Counter(targets[k] for k, v in values.items() if v.get(c) == 1)))


def rate(args):
    if args.only:
        keep = set(args.only.split(','))
        for n in [n for n, c in NAMES.items() if c not in keep]:
            del NAMES[n]
    ym = load('new_measures', 'korea-new-measures.py')
    cv = load('new_curves', 'korea-curves.py')
    cv.GROUP_COLUMNS.update(NAMES)
    cv.MEASURES.update({n: (cv.group_measure(c), False) for n, c in NAMES.items()})
    cv.NEEDS_BIDS.update(NAMES)
    target_values = cv.read_group(args.group)
    target_notices = {n for n, _ in target_values}
    cv.lc.scan = lambda db, labels, buyer: ym.original_scan(db, labels, buyer, target_notices)

    def make_checks(names, bids_path=None, group_path=None):
        def make(contracts):
            bids = cv.lc.Bids(bids_path, Path('/nonexistent'))
            def evaluate(c):
                o = bids.opening(c['notice'], c.get('notice_ord', ''), c.get('supplier')) if c['notice'] else None
                k = (str(o['notice']), str(o['ord']).zfill(3)) if o is not None else None
                row = target_values.get(k, {})
                ch = {n: row.get(NAMES[n]) for n in names}
                ch['_amount'] = c['amount']
                ch['_bids'] = o['bids'] if o is not None else None
                ch['_type'] = c['business'] or 'unknown'
                return ch
            return evaluate
        return make

    cv.make_checks = make_checks
    original_curve = cv.curve

    def control(rows, measure, lo, hi, factors):
        units = []
        for r in rows:
            x = r['checks'].get(measure)
            if x is None:
                continue
            lab = 'combined' in r['groups']
            ch = r['checks']
            units.append((r['buyer'], lab, r.get('weight', 1), 'signal' if lo <= x < hi else 'clear',
                          {'value': cv.bc.band(ch['_amount'] / (1.3 if lab else 1), cv.bc.VALUE_EDGES),
                           'type': ch['_type'], 'bidders': cv.bc.bidder_bin(ch.get('_bids'))},
                          r.get('case') if lab else None))
        return cv.bc.analyse(units, f'{measure} range', factors, cv.pp.SEED)

    def curve(rows, measure, size_like=False, two_range=(), counter=()):
        if measure in YES_NO:
            d = cv.Data(rows, measure)
            out = {'labelled': int(d.lab.sum()), 'cases': d.nc, 'comparisons': int((~d.lab).sum()),
                   'range': {'cv_best': [0.5, float('inf')], 'accepted': True,
                             'rated': cv.rated(rows, measure, [('yes', .5, float('inf'))]),
                             'value_controlled': cv.value_controlled(d, .5, float('inf'), f'{measure} range'),
                             'bidders_controlled': cv.bidders_controlled(d, .5, float('inf'), f'{measure} range')}}
            cv.table(out['range']['rated'])
            print(json.dumps(out['range'], ensure_ascii=False))
        else:
            out = original_curve(rows, measure, size_like, two_range, counter)
        if 'range' in out and measure in BY_TYPE:
            lo, hi = out['range']['cv_best']
            out['range']['value_type_controlled'] = control(rows, measure, lo, hi, ['value', 'type'])
            print('Within business type (value x type):', json.dumps(out['range']['value_type_controlled']))
        if 'range' in out:
            basis = 'value_type_controlled' if measure in WITHIN_TYPE else 'value_controlled'
            out['decision_basis'] = basis
            result = out['range'].get(basis)
            out['points'] = result['points'] if result and out['range']['accepted'] else 0.0
            print(f'Deciding basis {basis}: {out["points"]:g} points')
        return out

    cv.curve = curve
    sys.argv = [str(ROOT / 'tools/korea-curves.py'), '--measures', ','.join(NAMES), '--db', str(args.base / 'opnstd.sqlite'),
                '--bids', str(args.base / 'bid-features-2026-11-02.sqlite'), '--group', str(args.group),
                '--family', args.family, '--court-links', str(args.court_links), '--json', str(args.json)]
    cv.main()


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('stage', choices=('build', 'build-v', 'build-l', 'build-spec', 'rate'))
    p.add_argument('--meta', type=Path, help='build-spec: output of tools/korea-spec-meta.py')
    p.add_argument('--base', type=Path, default=BASE)
    p.add_argument('--out', type=Path)
    p.add_argument('--sources', type=Path, default=BASE / 'new-sources.sqlite', help='tables of tools/korea-new-sources.py')
    p.add_argument('--group', type=Path)
    p.add_argument('--family', choices=('collusion', 'corruption'), default='collusion')
    p.add_argument('--court-links', type=Path, default=BASE / 'prec/extract/links.jsonl')
    p.add_argument('--json', type=Path)
    p.add_argument('--only', help='rate: comma list of short names (E1,...,V2)')
    p.add_argument('--tmp', type=Path, default=Path('/mnt/data/contract-signals/korea/sqltmp'), help='build-v scratch')
    args = p.parse_args()
    if args.stage == 'rate' and args.json is None:
        p.error('rate requires --json')
    if args.stage in ('build-v', 'build-l', 'build-spec'):
        return {'build-v': build_v, 'build-l': build_l, 'build-spec': build_spec}[args.stage](args)
    args.out = args.out or args.base / 'group/measures-e.tsv'
    args.group = args.group or args.base / 'group/measures-e.tsv'
    (build if args.stage == 'build' else rate)(args)
    print(f'Peak RSS: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB', file=sys.stderr)


if __name__ == '__main__':
    main()
