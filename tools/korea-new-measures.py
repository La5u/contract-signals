#!/usr/bin/env python3
"""Research only, offline: Y1–Y4 fixed in korea-labels-plan.md on 2026-11-03.

Inputs under --base (default ~/.cache/contract-signals/korea): group/targets.tsv,
group/openings.jsonl.gz, group/firms/firms.jsonl (the actual registry location),
bid-history.sqlite (lossless decoding cross-check; pruned history is restored
from raw API rows), bids/bids/*/*.jsonl.gz, bids/opnstd-notices/*.jsonl.gz,
bid-features-2026-11-02.sqlite and opnstd.sqlite. Streams files, one worker.
No network, no source-cache mutations. Empty output cells mean unknown.

build -> --out (default group/measures-y.tsv), one row per target notice/order:
Y1 age in days, Y2 median rate in percentage points, Y3 minutes to deadline,
Y3_LAST winner in latest submission minute (ties yes), Y4 signature days.
Y4's TSV value uses the largest original contract linked to that target (amount,
contract number tie break, like label representatives); rating uses each actual
linked contract's first version, since several contracts can share an opening.
Y4_NEGATIVE preserves negative lags, which are excluded from rating.

rate -> --json and stdout: registers these measures in korea-curves.py in memory
and runs its unchanged case folds, range gate, bootstrap and control machinery.
Y1/Y4 follow G10: raw range choice, value-controlled points decide; Y2/Y3
use bidder reweighting for range choice and bidder-controlled points. Y3_LAST is a
fixed yes/no check (no fitted range/gate). Y4 also reports value x business type
control, its deciding basis; pure value and bidder controls remain available.
K6 >=95% is rated on Y2's known records for an aligned reference.

Examples (run families sequentially):
  python3 -I tools/korea-new-measures.py build
  python3 -I tools/korea-new-measures.py rate --family collusion --json OUT.json
  python3 -I tools/korea-new-measures.py rate --family corruption \
      --court-links ~/.cache/contract-signals/korea/bai/links.jsonl --json OUT.json
Use --group/--out to relocate outputs when the source cache is read-only.
"""
import argparse
import datetime as dt
import gzip
import importlib.util
import json
import re
import resource
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
BASE = Path.home() / '.cache/contract-signals/korea'
NAMES = {'Y1-YOUNG-WINNER': 'Y1', 'Y2-BID-LEVEL': 'Y2',
         'Y3-LAST-SUBMISSION': 'Y3', 'Y3-LATEST-YES': 'Y3_LAST', 'Y4-FAST-SIGNATURE': 'Y4'}


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def connect(path):
    db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    db.execute('PRAGMA cache_size=-32768')
    return db


def key(r):
    return str(r.get('bidNtceNo') or '').strip(), str(r.get('bidNtceOrd') or '0').zfill(3)


def date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def stamp(day, time):
    try:
        return dt.datetime.fromisoformat(f'{day} {time}').replace(second=0, microsecond=0)
    except ValueError:
        return None


NOTICE_FIELD = re.compile(r'"bidNtceNo"\s*:\s*"([^"]*)"')


def lines(path, notices=None):
    with gzip.open(path, 'rt', encoding='utf-8-sig') as f:
        for line in f:
            if notices is not None:
                match = NOTICE_FIELD.search(line)
                if match and match[1].strip() not in notices:
                    continue
            yield json.loads(line)


def build(args):
    base = args.base
    targets = {}
    for line in (base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        targets[n, o] = (dt.date.fromordinal(int(d)), role)
    # Openings have the same single-winner definition as the G measures.
    winners = {}
    for r in lines(base / 'group/openings.jsonl.gz'):
        ws = [b for b, _, won in r['bidders'] if won]
        if len(ws) == 1:
            winners[r['notice'], r['ord']] = ws[0]
    firms = {}
    with (base / 'group/firms/firms.jsonl').open() as f:
        for r in map(json.loads, f):
            firms[r['bizno']] = date(r.get('opened')) if r.get('found') else None
    values = {k: {} for k in targets}
    for k, (day, _) in targets.items():
        born = firms.get(winners.get(k))
        if born and born <= day:
            values[k]['Y1'] = (day - born).days
    print(f'{len(targets)} targets; Y1 ready', flush=True)

    history = connect(base / 'bid-history.sqlite')
    ids = {(kind, value): ident for kind, value, ident in history.execute('SELECT kind,value,id FROM identities')}
    def ident(kind, value):
        return int(value) if value.isascii() and value.isdigit() else ids.get((kind, value))
    for k in targets:
        rates = []
        for whole, tail in history.execute('SELECT rate,rate_tail FROM bids WHERE notice=? AND ord=? AND rate IS NOT NULL',
                                          (ident('notice', k[0]), int(k[1]))):
            # Stored thousandths, plus 1-prefixed fractional digits of a thousandth.
            exact = Decimal(whole) + (Decimal('0.' + str(tail)[1:]) if tail is not None else 0)
            rates.append(exact / 1000)
        if len(rates) >= 2:
            values[k]['Y2'] = float(statistics.median(rates))
    history.close()
    print('Y2 ready (lossless rate decoding)', flush=True)

    # Restore the deadline minute omitted by bid-features.build_notices. Only an
    # exact target order is used, never an amended order or midnight.
    features = connect(base / 'bid-features-2026-11-02.sqlite')
    target_notices = {k[0] for k in targets}
    closes = {n: (o, d) for n, o, d in features.execute('SELECT notice,ord,close_date FROM notices') if n in target_notices}
    features.close()
    deadlines = {}
    deadline_checks = Counter()
    for i, p in enumerate(sorted((base / 'bids/opnstd-notices').glob('*.gz'))):
        for r in lines(p, target_notices):
            k = key(r)
            if k in targets:
                t = stamp(r.get('bidClseDate'), r.get('bidClseTm'))
                if t:
                    deadlines[k] = t
                    cached = closes.get(k[0])
                    deadline_checks['matching_feature_date' if cached == (k[1], r.get('bidClseDate'))
                                    else 'raw_target_order_deadline'] += 1
        if i % 2000 == 0:
            print(f'deadline files {i}', flush=True)
    print(f'deadline cross-check {dict(deadline_checks)}', flush=True)
    # Keep only aggregate timestamps; do not retain millions of bidder rows.
    times = {}
    days = {d.isoformat() for d, _ in targets.values()}
    files = [p for p in (base / 'bids/bids').glob('*/*.jsonl.gz') if p.name[:10] in days]
    fields = Counter()
    history_check = Counter()
    for i, p in enumerate(sorted(files)):
        raw_rates = {}
        for r in lines(p, target_notices):
            k = key(r)
            if k not in targets or date(r.get('opengDate')) != targets[k][0]:
                continue
            raw_rates.setdefault(k, [])
            try:
                rate = Decimal(str(r.get('bidprcRt') or '').replace(',', ''))
                if rate.is_finite():
                    raw_rates[k].append(rate)
            except ArithmeticError:
                pass
            fields.update(x for x in ('bidprcDt', 'bidprcDate', 'bidprcTm') if r.get(x))
            t = stamp(r.get('bidprcDate'), r.get('bidprcTm'))
            state = times.setdefault(k, [None, None, 0, 0])  # winner, max, rows, known
            state[2] += 1
            if t:
                state[3] += 1
                state[1] = max(state[1], t) if state[1] else t
                biz = re.sub(r'\D', '', str(r.get('bidprcCorpBizrno') or ''))
                if biz == winners.get(k):
                    state[0] = t
        for k, rates in raw_rates.items():
            raw_median = float(statistics.median(rates)) if len(rates) >= 2 else None
            old = values[k].pop('Y2', None)
            if old is not None:
                history_check['agree' if old == raw_median else 'disagree'] += 1
            elif raw_median is not None:
                history_check['restored_from_raw'] += 1
            if raw_median is not None:
                values[k]['Y2'] = raw_median
        if i % 1000 == 0:
            print(f'bid files {i}/{len(files)}', flush=True)
    for k, (win, latest, total, known) in times.items():
        if not win or k not in deadlines:
            continue
        values[k]['Y3'] = (deadlines[k] - win).total_seconds() / 60
        # A missing rival time can change the latest minute: leave unknown.
        if total == known:
            values[k]['Y3_LAST'] = int(win == latest)
    print(f'Y3 ready; actual submission field counts {dict(fields)}; Y2 history/raw {dict(history_check)}', flush=True)

    # Original contract -> its opening via the exact Bids.opening link, including
    # supplier-aware lots and order fallback. One small representative per target.
    lc = load('new_lc', 'korea-label-checks.py')
    bids = lc.Bids(base / 'bid-features-2026-11-02.sqlite', Path('/nonexistent'))
    db = connect(base / 'opnstd.sqlite')
    reps = {}
    notices = {k[0] for k in targets}
    for no, signed, n, o, supplier, amount, total in db.execute(
            'SELECT cntrct_no,signed,notice_no,notice_ord,supplier_bizrno,amount,total_amount FROM versions WHERE ord=0'):
        n = (n or '').strip()
        if n not in notices or not date(signed):
            continue
        opening = bids.opening(n, (o or '').strip(), supplier)
        k = (str(opening['notice']), str(opening['ord']).zfill(3)) if opening is not None else None
        if k in targets:
            rank = (total or amount or 0, no)
            if k not in reps or rank > reps[k][0]:
                reps[k] = (rank, (date(signed) - targets[k][0]).days)
    for k, (_, lag) in reps.items():
        values[k]['Y4_NEGATIVE' if lag < 0 else 'Y4'] = lag
    db.close()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    columns = [*NAMES.values(), 'Y4_NEGATIVE']
    with args.out.open('w') as f:
        f.write('\t'.join(['notice', 'ord', *columns]) + '\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in columns)]) + '\n')
    print(f'-> {args.out}; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB')
    for c in columns:
        print(c, dict(Counter(targets[k][1] for k, v in values.items() if c in v)))


def original_scan(db, labels, buyer_mode, target_notices):
    """lc.scan's same buyers/window, retaining only original versions.

    prepare() excludes amendment-only contracts from labels and comparisons;
    none of Y1–Y4/K6 uses an amendment-derived field. This is a memory reduction,
    not a change to known-measure records or the label representative rule.
    All linked label contracts are retained for representative/one-per-case
    selection. Comparisons with no target notice have all five measures unknown
    and are reduced to one unknown comparison per buyer/year. This also preserves
    pp.bootstrap's buyer universe, which includes unknown checks.
    """
    cons = [connect(d) for d in ([db] if isinstance(db, (str, Path)) else db)]  # lc.prepare may pass 2010+ and 1995–2009
    cols = ['cntrct_no', 'ord', 'signed', 'method', 'amount', 'total_amount', 'business_type', 'buyer_code',
            'demand_code', 'supplier_bizrno', 'notice_no', 'notice_ord', 'legal_ref', 'reserve_price',
            'term_type', 'period', 'supplier_kind']
    wanted = {n for lab in labels.values() for n in lab['contracts']}
    marks = {}
    query = f'SELECT {", ".join(cols)} FROM versions WHERE cntrct_no IN ({",".join("?" * len(wanted))})'
    for con in cons:
        for rec in con.execute(query, sorted(wanted)):
            r = dict(zip(cols, rec))
            marks.setdefault(r['cntrct_no'], r)
    key_col = 'buyer_code' if buyer_mode == 'contract' else 'demand_code'
    buyers = {r[key_col] for r in marks.values() if r[key_col]}
    years = [date(r['signed']).year for r in marks.values() if date(r['signed'])]
    lo, hi = f'{min(years) - 3}-01-01', f'{max(years) + 1}-12-31'
    versions = defaultdict(list)
    unknown_buyeryears = set()
    seen = set()
    for rec in (rec for con in cons for rec in con.execute(
            f'SELECT {", ".join(cols)} FROM versions WHERE signed BETWEEN ? AND ? AND (ord=0 OR ord IS NULL)', (lo, hi))):
        if rec[cols.index(key_col)] not in buyers or (rec[0], rec[1]) in seen:
            continue
        seen.add((rec[0], rec[1]))
        relevant = rec[0] in wanted or (rec[cols.index('notice_no')] or '').strip() in target_notices
        if not relevant:
            day = date(rec[cols.index('signed')])
            by = (rec[cols.index(key_col)], day.year) if day else None
            if by is None or by in unknown_buyeryears:
                continue
            # pp.bootstrap draws the buyers of all rows, including unknowns.
            # Keep one otherwise-unknown comparison per buyer/year to preserve
            # that exact bootstrap buyer universe after prepare's year filter.
            unknown_buyeryears.add(by)
        r = dict(zip(cols, rec))
        versions[r['cntrct_no']].append(r)
    for con in cons:
        con.close()
    return versions, key_col


def rate(args):
    cv = load('new_curves', 'korea-curves.py')
    cv.GROUP_COLUMNS.update(NAMES)
    cv.BIDDER_LIKE.update({'Y2-BID-LEVEL', 'Y3-LAST-SUBMISSION', 'Y3-LATEST-YES'})
    cv.MEASURES.update({n: (cv.group_measure(c), False) for n, c in NAMES.items()})
    cv.NEEDS_BIDS.update(NAMES)
    target_values = cv.read_group(args.group)
    target_notices = {n for n, _ in target_values}
    cv.lc.scan = lambda db, labels, buyer: original_scan(db, labels, buyer, target_notices)

    def make_checks(names, bids_path=None, group_path=None):
        def make(contracts):
            # All five measures share one opening lookup; no buyer-year totals
            # are needed for these measures. The link is exactly Bids.opening.
            bids = cv.lc.Bids(bids_path, Path('/nonexistent'))
            def evaluate(c):
                o = bids.opening(c['notice'], c.get('notice_ord', ''), c.get('supplier')) if c['notice'] else None
                k = (str(o['notice']), str(o['ord']).zfill(3)) if o is not None else None
                row = target_values.get(k, {})
                ch = {n: row.get(NAMES[n]) for n in names}
                ch['_amount'] = c['amount']
                ch['_bids'] = o['bids'] if o is not None else None
                ch['_type'] = c['business'] or 'unknown'
                ch['_k6'] = cv.price_ratio(c, {})
                if k in target_values:
                    lag = (c['date'] - date(o['day'])).days
                    ch['Y4-FAST-SIGNATURE'] = lag if lag >= 0 else None
                    ch['_negative_y4'] = lag if lag < 0 else None
                else:
                    ch['Y4-FAST-SIGNATURE'] = None
                return ch
            return evaluate
        return make

    cv.make_checks = make_checks
    original_curve = cv.curve

    def extra_control(rows, measure, lo, hi, factors):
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
        if measure == 'Y3-LATEST-YES':
            d = cv.Data(rows, measure)
            out = {'labelled': int(d.lab.sum()), 'cases': d.nc, 'comparisons': int((~d.lab).sum()),
                   'range': {'cv_best': [0.5, float('inf')], 'accepted': True,
                             'rated': cv.rated(rows, measure, [('latest minute (ties yes)', .5, float('inf'))]),
                             'value_controlled': cv.value_controlled(d, .5, float('inf'), f'{measure} range'),
                             'bidders_controlled': cv.bidders_controlled(d, .5, float('inf'), f'{measure} range')}}
            cv.table(out['range']['rated'])
            print(json.dumps(out['range'], ensure_ascii=False))
        else:
            out = original_curve(rows, measure, size_like, two_range, counter)
        if measure == 'Y4-FAST-SIGNATURE':
            out['negative_lags'] = dict(Counter('label' if 'combined' in r['groups'] else 'comparison'
                                                for r in rows if r['checks'].get('_negative_y4') is not None))
            if 'range' in out:
                lo, hi = out['range']['cv_best']
                out['range']['value_type_controlled'] = extra_control(rows, measure, lo, hi, ['value', 'type'])
                print('Within business type (value x type):', json.dumps(out['range']['value_type_controlled']))
        if measure == 'Y2-BID-LEVEL':
            matched = [dict(r, checks={**r['checks'], 'K6': r['checks']['_k6']}) for r in rows if r['checks'][measure] is not None]
            pairs = [(r['checks'][measure], r['checks']['K6']) for r in matched
                     if 'combined' not in r['groups'] and r['checks']['K6'] is not None]
            out['comparison_correlation_with_K6_ratio'] = (float(cv.np.corrcoef(cv.np.array(pairs).T)[0, 1])
                                                         if len(pairs) > 1 else None)
            out['K6_same_coverage'] = cv.rated(matched, 'K6', [('>=95% reserve', .95, float('inf'))])[0]
            out['K6_same_coverage']['bidders_controlled'] = extra_control(matched, 'K6', .95, float('inf'), ['bidders'])
            out['K6_same_coverage']['value_controlled'] = extra_control(matched, 'K6', .95, float('inf'), ['value'])
            print('K6 same Y2 coverage:', json.dumps(out['K6_same_coverage']))
        if 'range' in out:
            basis = ('bidders_controlled' if measure in cv.BIDDER_LIKE else
                     'value_type_controlled' if measure == 'Y4-FAST-SIGNATURE' else 'value_controlled')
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
    p.add_argument('stage', choices=('build', 'rate'))
    p.add_argument('--base', type=Path, default=BASE)
    p.add_argument('--out', type=Path)
    p.add_argument('--group', type=Path)
    p.add_argument('--family', choices=('collusion', 'corruption'), default='collusion')
    p.add_argument('--court-links', type=Path, default=BASE / 'prec/extract/links.jsonl')
    p.add_argument('--json', type=Path)
    args = p.parse_args()
    if args.stage == 'rate' and args.json is None:
        p.error('rate requires --json')
    args.out = args.out or args.base / 'group/measures-y.tsv'
    args.group = args.group or args.base / 'group/measures-y.tsv'
    (build if args.stage == 'build' else rate)(args)
    print(f'Peak RSS: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB', file=sys.stderr)


if __name__ == '__main__':
    main()
