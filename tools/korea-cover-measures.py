#!/usr/bin/env python3
"""Research only, offline: Z1–Z3 fixed 2026-11-03 16:00 in korea-labels-plan.md.

Same targets and notice/order joins as korea-new-measures.py. build streams all
bids/bids/*/*.jsonl.gz twice, one worker: only packed per-firm count arrays in
pass 1; per-target maxima in pass 2. No losing identities are written. --days N
uses the first N sorted day-file paths in BOTH passes (an incomplete smoke test,
not research estimates). Reads notices, group/openings.jsonl.gz, targets.tsv,
bid-features-2026-11-02.sqlite and opnstd.sqlite. All sources are read-only.
Empty cells are unknown. Output defaults to group/measures-z.tsv; redirect --out
when the cache is read-only. rate uses --group (default that same TSV).

Literal readings where the plan is silent: rejected/missing-status bids count
as losses whenever sucsfYn != 'Y'; no deduplication or historical cutoff. Counts
and >=50 qualification are separate for the >=10 and >=1000 amount samples.
Digits are of whole KRW (truncate fractional KRW); parse decimal amounts exactly,
never through float. Percentiles are label-blind mid-ranks (below + half tied)/N,
as in korea-group-pairs.py. A target's losing bidder need not have an eligible
amount at T itself: its firm-wide percentile suffices. Match target opening date
as well as notice/order, as in Y2/Y3; take the maximum over all matching rows.

Z3 uses the latest notice order per notice, even if T has an older order (as
korea-bid-features.py); equal-order duplicates take the last sorted-file row.
Province names include historical/current aliases; districts are ignored. An
unrecognisable eligible list or supplier province is unknown, not outside.
For multiple contracts of T, use the largest original competitive contract
(total_amount or amount, then contract number, as Y4), linked through Bids.opening
and belonging to T's single winner from group/openings. Its supplier region is
from its latest version, as build-korea-site.py reads it. Z3_MOVED is a derived
0/1 on Z3 hits: the same winner has a DIFFERENT contract signed in T's opening
year with an inside province in ANY version; amendments are not other contracts.
No observed inside contract means 0. Missing region on the representative is
unknown (do not substitute an older version). Latest supplier must still be w.

rate registers Z1/Z2 (continuous, high suspicious) in korea-curves.py in memory,
reusing its unchanged folds, single CV range, gate, bootstrap and controls.
Bidder reweighting chooses their ranges; bidder-controlled points decide. Z3 is
fixed yes/no (no fitted range or gate), with value-controlled deciding points and
bidder control also reported. Moved-firm shares are unweighted record shares
among labelled/comparison hits, for each existing rating universe separately.
Only competitive contracts with a bid opening receive values when rating;
build also leaves Z1/Z2 unknown without an original competitive linked contract.
"""
import argparse
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
import json
import math
from pathlib import Path
import resource
import sys

sys.dont_write_bytecode = True
# Reuse the Y tool's read-only IO and reduced original-contract scan verbatim.
import importlib.util
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('cover_new', ROOT / 'tools/korea-new-measures.py')
ny = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ny)
BASE = ny.BASE
NAMES = {'Z1-COVER-BENFORD': 'Z1', 'Z2-COVER-LAST-DIGITS': 'Z2', 'Z3-OUT-OF-REGION': 'Z3',
         # owner 2026-11-04 ("too natural"): the most conforming losing bidder (minimum percentile), which bidder
         # count biases the other way from the maximum (more bidders, lower minimum)
         'Z1-MOST-NATURAL': 'Z1_MIN', 'Z2-MOST-NATURAL': 'Z2_MIN'}
BANDS = ('50–99', '100–199', '200–499', '>=500')
BENFORD = tuple(math.log10(1 + 1 / d) for d in range(10, 100))


def bizno(value):
    return ny.re.sub(r'\D', '', str(value or ''))


def digits(value):
    """(first-two, last-two) for the two eligible samples; exact whole KRW."""
    try:
        amount = Decimal(str(value or '').replace(',', '').strip())
        if not amount.is_finite() or amount < 10:
            return None, None
        # Format fixed-point, avoiding scientific notation and binary floats.
        whole = format(amount, 'f').split('.')[0].lstrip('0')
        return int(whole[:2]), int(whole[-2:]) if amount >= 1000 else None
    except (InvalidOperation, ValueError):
        return None, None


def count_band(n):
    return None if n < 50 else 0 if n < 100 else 1 if n < 200 else 2 if n < 500 else 3


def firm_percentiles(counts):
    """Replace packed counts with two percentiles, keeping no bid amount lists."""
    scores = [defaultdict(list), defaultdict(list)]
    for firm, bins in counts.items():
        pair = []
        for j, (start, end, expected) in enumerate(((0, 90, BENFORD), (90, 190, (0.01,) * 100))):
            n = sum(bins[start:end])
            band = count_band(n)
            mad = sum(abs(bins[start + i] / n - p) for i, p in enumerate(expected)) / len(expected) if band is not None else None
            pair.append((band, mad))
            if mad is not None:
                scores[j][band].append(mad)
        counts[firm] = pair
    for j in range(2):
        for band in range(4):
            scores[j][band].sort()
        print(f'Z{j + 1} firms >=50 by count band: ' + str({BANDS[b]: len(scores[j][b]) for b in range(4)}), flush=True)
    for firm, pair in counts.items():
        ranks = []
        for j, (band, mad) in enumerate(pair):
            s = scores[j][band] if band is not None else []
            ranks.append((bisect_left(s, mad) + bisect_right(s, mad)) / (2 * len(s)) if s else None)
        counts[firm] = tuple(ranks)
    return counts


ALIASES = {
    '서울': ('서울특별시', '서울'), '부산': ('부산광역시', '부산직할시', '부산'),
    '대구': ('대구광역시', '대구직할시', '대구'), '인천': ('인천광역시', '인천직할시', '인천'),
    '광주': ('광주광역시', '광주직할시', '광주'), '대전': ('대전광역시', '대전직할시', '대전'),
    '울산': ('울산광역시', '울산'), '세종': ('세종특별자치시', '세종'),
    '경기': ('경기도', '경기'), '강원': ('강원특별자치도', '강원도', '강원'),
    '충북': ('충청북도', '충북'), '충남': ('충청남도', '충남'),
    '전북': ('전북특별자치도', '전라북도', '전북'), '전남': ('전라남도', '전남'),
    '경북': ('경상북도', '경북'), '경남': ('경상남도', '경남'),
    '제주': ('제주특별자치도', '제주도', '제주')}
PROVINCE = ny.re.compile(r'(?<![가-힣])(' + '|'.join(sorted(
    (a for aliases in ALIASES.values() for a in aliases), key=len, reverse=True)) + r')(?=$|[^가-힣])')
CANON = {a: p for p, aliases in ALIASES.items() for a in aliases}


def provinces(text):
    return {CANON[m[1]] for m in PROVINCE.finditer(str(text or ''))}


def region_flag(restricted, eligible, region):
    inside, supplier = provinces(eligible), provinces(region)
    if restricted != 'Y' or not inside or len(supplier) != 1:
        return None
    return int(not supplier <= inside)


def region_values(base, targets, winners, values):
    notices = {}
    wanted = {n for n, _ in targets}
    for i, path in enumerate(sorted((base / 'bids/opnstd-notices').glob('*.jsonl.gz')), 1):
        for r in ny.lines(path, wanted):
            n, o = ny.key(r)
            if n in wanted and (n not in notices or int(o) >= notices[n][0]):
                notices[n] = (int(o), r.get('rgnLmtYn'), r.get('prtcptPsblRgnNm'))
        if i % 2000 == 0:
            print(f'notice files {i}', flush=True)
    lc = ny.load('cover_lc', 'korea-label-checks.py')
    bids = lc.Bids(base / 'bid-features-2026-11-02.sqlite', Path('/nonexistent'))
    db = ny.connect(base / 'opnstd.sqlite')
    pre = base / 'opnstd-pre2010.sqlite'  # 2008-07..2009 openings have bids too (owner 2026-11-04: old labels count)
    dbs = [db] + ([ny.connect(pre)] if pre.exists() else [])
    reps, where = {}, {}
    competitive = set()
    query = '''SELECT cntrct_no,notice_no,notice_ord,supplier_bizrno,
                      total_amount,amount,method FROM versions WHERE ord=0'''
    for src, no, n, o, supplier, total, amount, method in (
            (d, *rec) for d in dbs for rec in d.execute(query)):
        n = (n or '').strip()
        if n not in wanted or method not in lc.COMPETITIVE:
            continue
        opening = bids.opening(n, (o or '').strip(), supplier)
        k = (str(opening['notice']), str(opening['ord']).zfill(3)) if opening is not None else None
        if k in targets:
            competitive.add(k)
        if k not in targets or not winners.get(k) or bizno(supplier) != winners[k]:
            continue
        rank = (total or amount or 0, no)
        if k not in reps or rank > reps[k]:
            reps[k] = rank
            where[no] = src
    for k in values.keys() - competitive:
        for c in ('Z1', 'Z2', 'Z1_MIN', 'Z2_MIN'):
            values[k].pop(c, None)
    hits = {}
    for k, (_, no) in reps.items():
        latest = where[no].execute(
            'SELECT v.supplier_region,v.supplier_bizrno FROM contracts c JOIN versions v '
            'ON v.cntrct_no=c.cntrct_no AND v.ord=c.last_ord WHERE c.cntrct_no=?', (no,)).fetchone()
        region = latest[0] if latest and bizno(latest[1]) == winners[k] else None
        notice = notices.get(k[0])
        if not notice:
            continue
        flag = region_flag(notice[1], notice[2], region)
        if flag is not None:
            values[k]['Z3'] = flag
        if flag == 1:
            values[k]['Z3_MOVED'] = 0
            hits.setdefault((winners[k], targets[k][0].year), []).append((k, no, provinces(notice[2])))
    # Scan version regions once; fetch original years only for hit suppliers.
    hit_firms = {firm for firm, _ in hits}
    original_year = {}
    for no, supplier, region in db.execute('SELECT cntrct_no,supplier_bizrno,supplier_region FROM versions'):
        firm = bizno(supplier)
        if firm not in hit_firms:
            continue
        if no not in original_year:
            original = db.execute('SELECT signed FROM versions WHERE cntrct_no=? AND ord=0', (no,)).fetchone()
            day = ny.date(original[0]) if original else None
            original_year[no] = day.year if day else None
        candidates = hits.get((firm, original_year[no]))
        if candidates:
            p = provinces(region)
            for k, own, eligible in candidates:
                if no != own and len(p) == 1 and p <= eligible:
                    values[k]['Z3_MOVED'] = 1
    db.close()
    bids.con.close()


def build(args):
    targets = {}
    for line in (args.base / 'group/targets.tsv').read_text().splitlines():
        n, o, d, role = line.split('\t')
        k = (n, o)
        if k in targets:
            raise ValueError(f'duplicate target {k}')
        targets[k] = (ny.dt.date.fromordinal(int(d)), role)
    winners = {}
    for r in ny.lines(args.base / 'group/openings.jsonl.gz'):
        k = (r['notice'], r['ord'])
        if k in targets:
            ws = [bizno(b) for b, _, won in r['bidders'] if won]
            if len(ws) == 1:
                winners[k] = ws[0]
    files = sorted((args.base / 'bids/bids').glob('*/*.jsonl.gz'))
    if args.days is not None:
        files = files[:args.days]
        print(f'INCOMPLETE --days smoke test: {len(files)} bid day files per pass', flush=True)
    counts = {}
    for i, path in enumerate(files, 1):
        for r in ny.lines(path):
            if r.get('sucsfYn') == 'Y':
                continue
            firm = bizno(r.get('bidprcCorpBizrno'))
            first, last = digits(r.get('bidprcAmt'))
            if not firm or first is None:
                continue
            bins = counts.get(firm)
            if bins is None:
                bins = counts[firm] = array('I', [0]) * 190
            bins[first - 10] += 1
            if last is not None:
                bins[90 + last] += 1
        if i % 200 == 0:
            print(f'pass 1 {i}/{len(files)}; firms {len(counts)}', flush=True)
    firm_percentiles(counts)
    values = {k: {} for k in targets}
    wanted = {n for n, _ in targets}
    for i, path in enumerate(files, 1):
        for r in ny.lines(path, wanted):
            k = ny.key(r)
            if k not in targets or r.get('sucsfYn') == 'Y' or ny.date(r.get('opengDate')) != targets[k][0]:
                continue
            ranks = counts.get(bizno(r.get('bidprcCorpBizrno')))
            if ranks:
                for c, rank in zip(('Z1', 'Z2'), ranks):
                    if rank is not None:
                        values[k][c] = max(values[k].get(c, rank), rank)
                        values[k][c + '_MIN'] = min(values[k].get(c + '_MIN', rank), rank)
        if i % 200 == 0:
            print(f'pass 2 {i}/{len(files)}', flush=True)
    del counts
    region_values(args.base, targets, winners, values)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    columns = [*NAMES.values(), 'Z3_MOVED']
    with args.out.open('w', encoding='utf-8') as f:
        f.write('\t'.join(['notice', 'ord', *columns]) + '\n')
        for k in sorted(targets):
            f.write('\t'.join([*k, *(str(values[k].get(c, '')) for c in columns)]) + '\n')
    assert len(values) == len(targets)
    print(f'{len(values)} keys = {len(targets)} targets.tsv keys -> {args.out}', flush=True)
    print('target roles:', dict(Counter(v[1] for v in targets.values())))
    for c in columns:
        known = Counter(targets[k][1] for k, v in values.items() if c in v)
        print(c, 'known by target role:', {role: known[role] for role in sorted({'label', 'comparison'} | set(known))})


def moved_shares(rows):
    out = {}
    for label, name in ((True, 'labelled'), (False, 'comparison')):
        hits = [r for r in rows if ('combined' in r['groups']) == label and r['checks'].get('Z3-OUT-OF-REGION') == 1]
        known = [r for r in hits if r['checks'].get('_moved') is not None]
        moved = sum(r['checks']['_moved'] == 1 for r in known)
        out[name] = {'hits': len(hits), 'known': len(known), 'moved': moved,
                     'share': moved / len(known) if known else None}
    return out


def rate(args):
    cv = ny.load('cover_curves', 'korea-curves.py')
    cv.lc.BASE = args.base
    cv.GROUP_COLUMNS.update(NAMES)
    cv.BIDDER_LIKE.update({'Z1-COVER-BENFORD', 'Z2-COVER-LAST-DIGITS', 'Z1-MOST-NATURAL', 'Z2-MOST-NATURAL'})
    cv.MEASURES.update({n: (cv.group_measure(c), False) for n, c in NAMES.items()})
    cv.NEEDS_BIDS.update(NAMES)
    target_values = cv.read_group(args.group)
    notices = {n for n, _ in target_values}
    cv.lc.scan = lambda db, labels, buyer: ny.original_scan(db, labels, buyer, notices)

    def make_checks(names, bids_path=None, group_path=None):
        def make(contracts):
            bids = cv.lc.Bids(bids_path, Path('/nonexistent'))
            def evaluate(c):
                o = bids.opening(c['notice'], c.get('notice_ord', ''), c.get('supplier')) if c['notice'] else None
                k = (str(o['notice']), str(o['ord']).zfill(3)) if o is not None else None
                row = target_values.get(k, {}) if c['method'] in cv.lc.COMPETITIVE else {}
                return {**{n: row.get(NAMES[n]) for n in names}, '_amount': c['amount'],
                        '_bids': o['bids'] if o is not None else None, '_moved': row.get('Z3_MOVED')}
            return evaluate
        return make
    cv.make_checks = make_checks
    original_curve = cv.curve

    def curve(rows, measure, size_like=False, two_range=(), counter=()):
        if measure == 'Z3-OUT-OF-REGION':
            d = cv.Data(rows, measure)
            out = {'labelled': int(d.lab.sum()), 'cases': d.nc, 'comparisons': int((~d.lab).sum()),
                   'category': {'rated': cv.rated(rows, measure, [('outside eligible provinces', .5, float('inf'))]),
                                'value_controlled': cv.value_controlled(d, .5, float('inf'), measure),
                                'bidders_controlled': cv.bidders_controlled(d, .5, float('inf'), measure)},
                   'moved_firm': moved_shares(rows)}
            cv.table(out['category']['rated'])
            print('Fixed category controls:', json.dumps(out['category'], ensure_ascii=False))
            print('Moved firm among Z3 hits:', json.dumps(out['moved_firm'], ensure_ascii=False))
            result = out['category']['value_controlled']
            out['decision_basis'] = 'value_controlled'
            out['points'] = result['points'] if result else 0.0
        else:
            out = original_curve(rows, measure, size_like, two_range, counter)
            out['decision_basis'] = 'bidders_controlled'
            result = out.get('range', {}).get('bidders_controlled')
            out['points'] = result['points'] if result and out['range']['accepted'] else 0.0
        print(f'Deciding basis {out["decision_basis"]}: {out["points"]:g} points')
        return out
    cv.curve = curve
    sys.argv = [str(ROOT / 'tools/korea-curves.py'), '--measures', ','.join(NAMES),
                '--db', str(args.base / 'opnstd.sqlite'), '--bids', str(args.base / 'bid-features-2026-11-02.sqlite'),
                '--group', str(args.group), '--family', args.family, '--court-links', str(args.court_links), '--json', str(args.json)]
    cv.main()


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('stage', choices=('build', 'rate'))
    p.add_argument('--base', type=Path, default=BASE)
    p.add_argument('--out', type=Path)
    p.add_argument('--group', type=Path)
    p.add_argument('--family', choices=('collusion', 'corruption', 'both'), default='collusion')
    p.add_argument('--court-links', type=Path)
    p.add_argument('--json', type=Path)
    p.add_argument('--days', type=int, help='incomplete build: first N sorted bid day files in both passes')
    args = p.parse_args()
    if args.days is not None and (args.days < 1 or args.stage != 'build'):
        p.error('--days must be positive and is only for build')
    if args.stage == 'rate' and args.json is None:
        p.error('rate requires --json')
    args.out = args.out or args.base / 'group/measures-z.tsv'
    args.group = args.group or args.base / 'group/measures-z.tsv'
    args.court_links = args.court_links or args.base / 'prec/extract/links.jsonl'
    # Never mutate the source cache, even via default output paths or symlinks.
    dest = args.out if args.stage == 'build' else args.json
    cache = BASE.parent.resolve()
    if dest.resolve().is_relative_to(cache):
        p.error('output under ~/.cache/contract-signals/korea is read-only; redirect --out/--json')
    (build if args.stage == 'build' else rate)(args)
    print(f'Peak RSS: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB', file=sys.stderr)


if __name__ == '__main__':
    main()
