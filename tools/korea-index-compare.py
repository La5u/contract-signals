#!/usr/bin/env python3
"""Should the Korean bid-rigging and corruption indices stay separate? Research only (owner 2026-11-03: "test it").

Scores the calibration's rows with both label families (KFTC-rigged tenders and court-convicted contracts,
tools/korea-label-checks.py prepare(), `--family both`, contracting office) under several ways of combining the
site's two indices, and reports how well each ranks labelled contracts above the same offices' other contracts:

  max      the site's rule: each index alone, the record takes the higher one
  rigging  the bid-rigging index alone
  sum      bid rigging + corruption
  dedup    one index whose per-check points are the larger of the two indices' (a check in both counts once)
  pooled   one index refitted on both families together (--pooled: points from korea-bid-controls.py and
           korea-buyer-share-size.py run with --family both), if given
  merged   pooled points without B8; the clear side (B12 −11) only cancels bid and price points
  pooled, no clear side   pooled points without any negative points

AUC is the probability that a labelled contract outscores a comparison (ties half, label weights applied), for all
labels, each family alone (comparisons from that family's offices only) and one label per case. Intervals: 1,000
paired bootstraps resampling cases (labels) and offices (comparisons); "vs max" is the paired difference.
In-sample: the points were chosen on these labels, the pooled ones on exactly this union.
Written against the two-index site (checks-national.js before the 2026-11-03 merge); on the merged site both
"indices" read the one index, so rerun it from that version to reproduce compare.txt / compare2.txt.

  python3 tools/korea-index-compare.py [--pooled points.json] [--json out.json]
"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

ic = load('korea_index_check', 'tools/korea-index-check.py')
ko = ic.ko


def merged_index(checks, points):
    """One index (owner 2026-11-03 proposal): like scoring.js indexTotals, but the clear-side points (B12 −11: a win
    at the floor argues against a cartel, not against a bribe) can only cancel the bid and price families, never
    concentration or execution points."""
    st = lambda k: checks[k]['status']
    floor = st(ic.B12) in ('signal', 'clear')
    fam, neg = defaultdict(float), 0.0
    for k, (f, w, n) in points.items():
        if k == ic.K7 and floor:
            continue
        if st(k) == 'signal':
            fam[f] = max(fam[f], w)
        elif st(k) == 'clear' and n < 0:
            neg += n
    bids = max(0.0, fam.pop('competition', 0) + fam.pop('price', 0) + neg)
    return round(min(100.0, bids + sum(fam.values())), 1)


def hist_auc(pos, neg):
    """AUC from score histograms: pos/neg map score -> weight."""
    tot_n, tot_p = sum(neg.values()), sum(pos.values())
    if not tot_n or not tot_p:
        return None
    below, num = 0.0, 0.0
    for s in sorted(set(pos) | set(neg)):
        num += pos.get(s, 0) * (below + neg.get(s, 0) / 2)
        below += neg.get(s, 0)
    return num / (tot_p * tot_n)


def evaluate(rows, variants, title, reps=1000):
    lab = [r for r in rows if 'combined' in r['groups']]
    cmp_ = [r for r in rows if 'comparison' in r['groups']]
    # per case / per office score histograms for each variant, so the bootstrap only adds histograms
    by_case, by_buyer = defaultdict(lambda: defaultdict(Counter)), defaultdict(lambda: defaultdict(Counter))
    for r in lab:
        for v in variants:
            by_case[r['case']][v][r[v]] += r.get('weight', 1)
    for r in cmp_:
        for v in variants:
            by_buyer[r['buyer']][v][r[v]] += r.get('weight', 1)
    cases, buyers = sorted(by_case), sorted(by_buyer)

    def aucs(cs, bs):
        out = {}
        for v in variants:
            pos, neg = Counter(), Counter()
            for c in cs:
                pos.update(by_case[c][v])
            for b in bs:
                neg.update(by_buyer[b][v])
            out[v] = hist_auc(pos, neg)
        return out

    point = aucs(cases, buyers)
    rnd = random.Random(1)
    draws = [aucs([rnd.choice(cases) for _ in cases], [rnd.choice(buyers) for _ in buyers]) for _ in range(reps)]
    q = lambda xs: (xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1])
    res = {'title': title, 'labelled': len(lab), 'cases': len(cases), 'offices_compared': len(buyers),
           'comparisons': len(cmp_), 'variants': {}}
    print(f'\n### {title}: {len(lab)} labelled ({len(cases)} cases), {len(cmp_)} comparisons ({len(buyers)} offices)\n')
    print('| Rule | AUC [95 %] | vs max [95 %] |')
    print('|---|---|---|')
    for v in variants:
        ci = q(sorted(d[v] for d in draws))
        diff = q(sorted(d[v] - d['max'] for d in draws)) if v != 'max' else None
        print(f'| {v} | {point[v]:.3f} [{ci[0]:.3f}, {ci[1]:.3f}] | '
              f'{f"{point[v] - point["max"]:+.3f} [{diff[0]:+.3f}, {diff[1]:+.3f}]" if diff else "—"} |')
        res['variants'][v] = {'auc': point[v], 'ci': ci, 'diff_vs_max': point[v] - point['max'] if diff else 0,
                              'diff_ci': diff}
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--db', type=Path, default=ko.BASE / 'opnstd.sqlite')
    p.add_argument('--bids', type=Path, default=ko.BASE / 'bid-features-2026-11-02.sqlite')
    p.add_argument('--court-links', type=Path, default=ko.BASE / 'prec/extract/links.jsonl')
    p.add_argument('--pooled', type=Path, help='JSON {check name: [family, signal points, clear points]}')
    p.add_argument('--json', type=Path)
    args = p.parse_args()
    args.buyer, args.family = 'contract', 'both'

    rig, cor = ic.site_points('rigging'), ic.site_points('corruption')
    dedup = {k: (f, max(w, cor[k][1]), min(neg, cor[k][2])) for k, (f, w, neg) in rig.items()}
    points = {'rigging': rig, 'corruption': cor, 'dedup': dedup}
    if args.pooled:
        points['pooled'] = {k: tuple(v) for k, v in json.loads(args.pooled.read_text()).items()}
        # merged: pooled points without B8 (1.3 corruption points from 16 cases), clear side limited (merged_index)
        merged = {k: v for k, v in points['pooled'].items() if not k.startswith('B8 ')}
    for name, pts in points.items():
        print(f'{name}:', {k: v[1:] for k, v in pts.items() if v[1] or v[2]})

    def make_checks(contracts):
        return ko.build_checks(contracts, bids=ko.Bids(args.bids) if args.bids.exists() else None)

    rows_of, _, _ = ko.prepare(args, make_checks)
    rows = rows_of(lambda c: True, True)
    why = Counter()  # court labels the rigging index scores lower than the corruption index, and why
    for r in rows:
        s = {name: ic.index(r['checks'], pts) for name, pts in points.items()}
        if 'corruption' in r['groups']:
            b12_clear = r['checks'][ic.B12]['status'] == 'clear'
            why['court labels'] += 1
            why['B12 clear'] += b12_clear
            if s['corruption'] > s['rigging']:
                why['corruption > rigging'] += 1
                why['  of which B12 clear'] += b12_clear
        r['max'], r['rigging'], r['sum'], r['dedup'] = max(s['rigging'], s['corruption']), s['rigging'], \
            round(s['rigging'] + s['corruption'], 1), s['dedup']
        if 'pooled' in s:
            r['pooled'] = s['pooled']
            r['merged'] = merged_index(r['checks'], merged)
            r['pooled, no clear side'] = ic.index(r['checks'], {k: (f, w, 0) for k, (f, w, _) in merged.items()})
        del r['checks']
    print('court labels:', dict(why))
    variants = ['max', 'rigging', 'sum', 'dedup'] + (['pooled', 'merged', 'pooled, no clear side'] if args.pooled else [])

    def family(rs, fam):
        offices = {r['buyer'] for r in rs if fam in r['groups']}
        return [r for r in rs if fam in r['groups'] or ('comparison' in r['groups'] and r['buyer'] in offices)]

    sets = {'all labels (rigging + court)': rows,
            'rigging labels only': family(rows, 'collusion'),
            'court labels only': family(rows, 'corruption'),
            'one per case, all labels': ko.one_per_case(rows),
            'one per case, court labels only': family(ko.one_per_case(rows), 'corruption')}
    out = {'points': {k: v for k, v in points.items()}, 'sets': [evaluate(rs, variants, name) for name, rs in sets.items()]}
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
