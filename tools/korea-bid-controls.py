#!/usr/bin/env python3
"""Research only: Korean checks against labelled tenders (KFTC bid rigging or court convictions), controlled for bidder count, value, business type,
period and winner size.

Same labels, buyer modes, label weights and comparisons as tools/korea-label-checks.py (decision set "weighted, all
linked tenders, all contracts"). Instead of the raw comparison rate, each labelled tender is compared with the
comparison contracts of its own stratum (indirect standardisation): expected hit = the stratum's buyer-weighted
comparison rate (each comparison buyer's own rate in the stratum, averaged over the buyers that have one, as the
decision rule weights buyers), smoothed (sum + 0.5) / (buyers + 1). A stratum with fewer than MIN_BUYERS_CELL
comparison buyers or MIN_CELL comparisons falls back to the next coarser model (last factor dropped). Buyer-weighted as the decision rule: per labelled buyer the mean observed and
mean expected hit; LR = observed / expected, shrunk by 10 buyers towards 1; points 10 x log2 of the LR at the
25th percentile of 2,000 buyer resamples (all buyers redrawn, stratum rates recomputed per draw).

Factors: bidder count of the contract's opening (none without one), value band (labelled amounts divided by 1.3,
owner rule 2026-10-20: rigged contracts are assumed overpriced), business type, period (2008-12, 2013-16, 2017-19,
2020+), buyer (within-buyer model: the label's own buyer's comparisons only), winner size (supplier's original contract value with every buyer in the three previous years, opnstd
`contracts`; it includes the cartel's own awards, so it can over-control), price slot (the tender's K7 and B12
results: whether a check adds to the price slot or repeats it).

2026-11-02: labels, weights and comparisons now come from korea-label-checks.prepare(), so `--family corruption`
controls the court-conviction labels the same way.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import random
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('lc', ROOT / 'tools/korea-label-checks.py')
lc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lc)
pp = lc.pp

OVERPRICING = 1.3
MIN_CELL = 30
MIN_BUYERS_CELL = 5
BIDDER_BINS = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 7), (8, 10), (11, 15), (16, 20), (21, 30), (31, 50),
               (51, 100), (101, 200), (201, 500), (501, 10**9)]
VALUE_EDGES = [20e6, 50e6, 100e6, 300e6, 1e9, 3e9, 10e9]
SIZE_EDGES = [1, 100e6, 1e9, 10e9]
MODELS = {
    'raw (no control)': [],
    'bidders': ['bidders'],
    'bidders x value': ['bidders', 'value'],
    'bidders x value x type': ['bidders', 'value', 'type'],
    'bidders x value x type x period': ['bidders', 'value', 'type', 'period'],
    'bidders x value x type x winner size': ['bidders', 'value', 'type', 'winner'],
    'value x type x period x winner size (no bidders)': ['value', 'type', 'period', 'winner'],
    'within buyer: buyer x bidders x value': ['buyer', 'bidders', 'value'],
    # 2026-11-02: does a price check add anything once the price slot (K7 / B12) has scored? (UA-C9 vs K7)
    'price slot (K7 x B12)': ['price'],
    'price slot x value x type': ['price', 'value', 'type'],
    # 2026-11-02: control only for the bid count the site scores (exactly two bids or not), so a check loses only what
    # BC2 already gives; the 15 bidder bins also took away the 4-5 and 11+ bid evidence that the site never scores.
    'two bids': ['two'],
    'two bids x value x type x period': ['two', 'value', 'type', 'period'],
    # Sol's review 2026-11-02: baseline controls without any bid count for the competition checks, and for the price
    # checks the baseline plus the competition family's realised state (BC2 and B5, the two competition checks with
    # points), which is what the site's family sum has already scored.
    'value x type x period': ['value', 'type', 'period'],
    'competition state (BC2 x B5) x value x type x period': ['comp', 'value', 'type', 'period'],
}


def band(x, edges):
    return sum(x >= e for e in edges)


def bidder_bin(n):
    if not n:
        return 'none'
    return next(f'{lo}-{hi}' if lo != hi else str(lo) for lo, hi in BIDDER_BINS if lo <= n <= hi)


def period(y):
    return '2008-12' if y <= 2012 else '2013-16' if y <= 2016 else '2017-19' if y <= 2019 else '2020+'


def supplier_values(db, suppliers):
    """(supplier, year) -> original contract value signed that year, every buyer."""
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    out = Counter()
    for s, y, v in con.execute('SELECT last_supplier_bizrno, substr(signed, 1, 4), original_amount FROM contracts '
                               'WHERE last_supplier_bizrno IS NOT NULL AND signed IS NOT NULL'):
        if s in suppliers and v:
            out[(s, int(y))] += v
    return out


def analyse(units, check, factors, rng_seed):
    """units: (buyer, is_label, weight, status, strata dict). Returns the controlled result for one check and model."""
    ev = [u for u in units if u[3] in ('signal', 'clear')]
    levels = [tuple(factors[:k]) for k in range(len(factors), -1, -1)]  # finest first
    buyers = sorted({u[0] for u in units})
    bidx = {b: i for i, b in enumerate(buyers)}
    # Comparison counts per buyer and stratum, for every level.
    cells = []
    for lev in levels:
        keys = {}
        for u in ev:
            keys.setdefault(tuple(u[4][f] for f in lev), len(keys))
        H = np.zeros((len(buyers), len(keys)))
        N = np.zeros((len(buyers), len(keys)))
        for u in ev:
            w = u[2] if not u[1] else 0.0
            if w:
                k = keys[tuple(u[4][f] for f in lev)]
                N[bidx[u[0]], k] += w
                H[bidx[u[0]], k] += w * (u[3] == 'signal')
        P = (N > 0).astype(float)
        R = np.divide(H, N, out=np.zeros_like(H), where=N > 0)
        cells.append((lev, keys, R, P, N))
    labels = [u for u in ev if u[1]]
    if not labels:
        return None
    # Level per label: finest with at least MIN_CELL comparisons in the full sample.
    lab_level, lab_key = [], []
    for u in labels:
        for li, (lev, keys, R, P, N) in enumerate(cells):
            k = keys[tuple(u[4][f] for f in lev)]
            # A buyer's own cell has one comparison buyer by construction: only its size counts.
            enough_buyers = 'buyer' in lev or P[:, k].sum() >= MIN_BUYERS_CELL
            if (N[:, k].sum() >= MIN_CELL and enough_buyers) or li == len(cells) - 1:
                lab_level.append(li)
                lab_key.append(k)
                break
    lab_buyer = np.array([bidx[u[0]] for u in labels])
    # CASE_RESAMPLE=1 (trial, see propose-indicator-points.py): labels redrawn by case (unit[5]), comparisons by buyer.
    by_case = os.environ.get('CASE_RESAMPLE') == '1' and all(len(u) > 5 and u[5] is not None for u in labels)
    if by_case:
        case_ids = sorted({str(u[5]) for u in labels})
        lab_case = np.array([case_ids.index(str(u[5])) for u in labels])
    lab_w = np.array([u[2] for u in labels])
    lab_hit = np.array([u[3] == 'signal' for u in labels], float)
    lab_level, lab_key = np.array(lab_level), np.array(lab_key)
    fell_back = int((lab_level > 0).sum())

    # Per labelled buyer, once (was a mask over all labels per buyer in every draw): its labels' positions, weights,
    # largest weight, weighted hits and weight sum. Same arrays, same order, so the same sums as before.
    groups = []
    for b in np.unique(lab_buyer):
        s = np.flatnonzero(lab_buyer == b)
        w0 = lab_w[s]
        groups.append((b, s, w0, w0.max(), (w0 * lab_hit[s]).sum(), w0.sum()))

    def stat(mult, cmult=None):
        e = np.empty(len(labels))
        for li, (lev, keys, R, P, N) in enumerate(cells):
            sel = lab_level == li
            if sel.any():
                rate = (mult @ R + 0.5) / (mult @ P + 1)
                e[sel] = rate[lab_key[sel]]
        O = E = W = 0.0
        for b, s, w0, wmax, o0, wsum in groups:
            if cmult is None:
                if not mult[b]:
                    continue
                ws = w0
                bw = wmax * mult[b]
                O += bw * o0 / wsum
                E += bw * (ws * e[s]).sum() / wsum
            else:   # by case: hits weighted by their case's multiplicity, buyer weight x mean multiplicity
                mc = cmult[lab_case[s]]
                if not (w0 * mc).sum():
                    continue
                bw = wmax * mc.mean()
                ws = w0 * mc
                O += bw * (ws * lab_hit[s]).sum() / ws.sum()
                E += bw * (ws * e[s]).sum() / ws.sum()
            W += bw
        if not W or not E:
            return None
        p0 = E / W
        return (O, E, W, ((O + pp.PRIOR_BUYERS * p0) / (W + pp.PRIOR_BUYERS)) / p0)

    full = stat(np.ones(len(buyers)))
    if not full:
        return None
    O, E, W, lr = full
    raw_draws = []   # unshrunk ln(O/E) per resample, for the empirical-Bayes rating (tools/korea-eb-rating.py)
    rng = random.Random(f'{rng_seed}-{check}')
    draws = []
    for _ in range(pp.BOOT):
        mult = np.bincount([rng.randrange(len(buyers)) for _ in buyers], minlength=len(buyers)).astype(float)
        cmult = (np.bincount([rng.randrange(len(case_ids)) for _ in case_ids], minlength=len(case_ids)).astype(float)
                 if by_case else None)
        r = stat(mult, cmult)
        if r:
            draws.append(r[3])
            h = 0.5 * r[1] / r[2]
            raw_draws.append(math.log((r[0] + h) / (r[1] + h)))
    draws.sort()
    q = lambda p: draws[min(len(draws) - 1, int(p * len(draws)))]
    n_lab_buyers = len({u[0] for u in labels})
    conf = min(q(pp.CONFIDENT_Q), lr)
    return {'observed': round(O, 2), 'expected': round(E, 2), 'buyers': n_lab_buyers, 'tenders': len(labels),
            'fell_back': fell_back, 'lr': round(lr, 3), 'lr_ci': [round(q(0.025), 3), round(q(0.975), 3)],
            'lr_confident': round(conf, 3), 'lr_q75': round(max(q(1 - pp.CONFIDENT_Q), lr), 3),  # cautious bound for a counter-range
            'points': pp.points(conf) if n_lab_buyers >= pp.MIN_BUYERS else 0.0,
            # Unshrunk ln LR (half a buyer at LR 1 keeps a check with no labelled hit finite) and its buyer-resampled SE.
            'ln_lr_raw': round(math.log((O + 0.5 * E / W) / (E + 0.5 * E / W)), 4),
            'ln_lr_se': round(float(np.std(raw_draws, ddof=1)), 4) if len(raw_draws) > 1 and n_lab_buyers >= pp.MIN_BUYERS else None}


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--db', type=Path, default=lc.BASE / 'opnstd.sqlite')
    p.add_argument('--buyer', choices=('contract', 'demand'), default='contract')
    p.add_argument('--family', choices=('collusion', 'corruption', 'both'), default='collusion',
                   help='labels as in korea-label-checks.py: KFTC bid rigging, court convictions, or both')
    p.add_argument('--court-links', type=Path, default=lc.BASE / 'prec/extract/links.jsonl')
    p.add_argument('--bids', type=Path, default=lc.BASE / 'bid-features-2026-10-28.sqlite')
    p.add_argument('--history', type=Path, default=lc.BASE / 'bid-history.sqlite')
    p.add_argument('--checks', default='B,K5,K6,K7,G3,G5,N4,UA-C1,UA-C2,UA-C9,UA-C11',
                   help='comma-separated check prefixes to run (B also covers BID-COUNT and BID-VALID)')
    p.add_argument('--clear', default='', help='comma-separated check prefixes also rated on their clear side '
                   '(a counter-range: B12 clear carries negative points)')
    p.add_argument('--case-folds', type=int, default=0,
                   help='also rate each check on N folds of labelled cases (sha256 of the case id mod N; fold 0 is the '
                   'frozen 20 %% holdout when N = 5, fixed 2026-11-11) and on all folds but 0; comparisons stay whole')
    p.add_argument('--fold-models', default='raw (no control)|two bids x value x type x period|value x type x period',
                   help='|-separated models rated per fold')
    p.add_argument('--models', help='|-separated models to rate (default all)')
    p.add_argument('--json', type=Path)
    args = p.parse_args()
    models = {k: v for k, v in MODELS.items() if not args.models or k in args.models.split('|')}

    bids = lc.Bids(args.bids, args.history)
    k7, b12 = lc.PRICE_CHECKS

    def make_checks(contracts):
        base = lc.build_checks(contracts, bids=bids)
        return lambda c: {**base(c), '_c': c}

    # Same labels, weights, buyer-years and comparisons as the decision set of korea-label-checks.py.
    rows, key_col, _ = lc.prepare(args, make_checks)
    rs = rows(lambda c: True, True)
    print(f"{sum('combined' in r['groups'] for r in rs)} labelled rows, {sum('comparison' in r['groups'] for r in rs)} "
          f'comparisons ({key_col})', flush=True)

    pool = {r['checks']['_c']['no']: r['checks']['_c'] for r in rs}
    sizes = supplier_values(args.db, {c['supplier'] for c in pool.values() if c['supplier']})
    pick = lambda prefixes: [k for k in lc.CHECKS if prefixes and any(k.startswith(x + ' ') or k.split(' ')[0].startswith(x)
                                                                       for x in prefixes.split(','))]
    wanted, clear_side = pick(args.checks), pick(args.clear)
    flip = {'signal': 'clear', 'clear': 'signal', 'unknown': 'unknown'}
    per_check = defaultdict(list)
    profile = defaultdict(Counter)
    strata_of = {}
    for r in rs:
        c, ch = r['checks']['_c'], r['checks']
        lab = 'combined' in r['groups']
        key = (c['no'], lab)
        if key not in strata_of:
            o = bids.opening(c['notice'], c.get('notice_ord', ''), c.get('supplier')) if c['notice'] else None
            amount = c['amount'] / OVERPRICING if lab else c['amount']
            prior = sum(sizes.get((c['supplier'], c['year'] - k), 0) for k in (1, 2, 3)) if c['supplier'] else 0
            strata_of[key] = {'bidders': bidder_bin(o['bids'] if o else None), 'value': band(amount, VALUE_EDGES),
                              'type': c['business'] or '', 'period': period(c['year']), 'winner': band(prior, SIZE_EDGES),
                              'buyer': c['buyer'], 'two': ch['BID-COUNT 2']['status'][0],
                              'comp': ch['BID-COUNT 2']['status'][0] + ch['B5 large first gap']['status'][0],
                              # The price slot's own result (K7 where no floor is stated, else B12): a check that
                              # keeps points within it adds to the price slot rather than repeating it.
                              'price': ch[k7]['status'][0] + ch[b12]['status'][0]}
            if o:
                for f in ('bidders', 'value', 'winner'):
                    profile[(f, 'labelled' if lab else 'comparison')][strata_of[key][f]] += 1
        strata = strata_of[key]
        for k in wanted:
            per_check[k].append((c['buyer'], lab, r.get('weight', 1.0), ch[k]['status'], strata, r.get('case') if lab else None))
        for k in clear_side:
            per_check[f'{k} (clear)'].append((c['buyer'], lab, r.get('weight', 1.0), flip[ch[k]['status']], strata,
                                              r.get('case') if lab else None))
    print('\nProfile of contracts with an opening (share of labelled / comparison):')
    for f in ('bidders', 'value', 'winner'):
        r, k = profile[(f, 'labelled')], profile[(f, 'comparison')]
        tr, tk = sum(r.values()) or 1, sum(k.values()) or 1
        keys = sorted(set(r) | set(k), key=lambda x: (isinstance(x, str) and x != 'none' and int(x.split('-')[0]), str(x)))
        print(f'  {f}: ' + ', '.join(f'{x}: {r[x] / tr * 100:.0f}/{k[x] / tk * 100:.0f}' for x in keys))

    out = {'buyer': key_col, 'family': args.family, 'models': {}}
    print('\n| Check | ' + ' | '.join(models) + ' |')
    print('|---|' + '---|' * len(models))
    for k in wanted + [f'{k} (clear)' for k in clear_side]:
        cellsout = []
        for name, factors in models.items():
            res = analyse(per_check[k], k, factors, pp.SEED)
            out['models'].setdefault(name, {})[k] = res
            cellsout.append('NA' if not res else f"{res['observed']:.1f}/{res['expected']:.1f} = {res['lr']:.2f} "
                            f"[{res['lr_ci'][0]:.2f}, {res['lr_ci'][1]:.2f}] → {res['points']:g}"
                            + (f" ({res['fell_back']} coarser)" if res['fell_back'] else ''))
        print(f'| {k} | ' + ' | '.join(cellsout) + ' |', flush=True)
    if args.case_folds:
        fold = lambda u: int(hashlib.sha256(str(u[5]).encode()).hexdigest(), 16) % args.case_folds
        sets = {f'fold {f}': (lambda u, f=f: fold(u) == f) for f in range(args.case_folds)}
        sets['all folds but 0'] = lambda u: fold(u) != 0
        print('\nCase folds (labelled tenders kept by case; comparisons whole):')
        for k in wanted + [f'{k} (clear)' for k in clear_side]:
            for name in args.fold_models.split('|'):
                for sname, keep in sets.items():
                    units = [u for u in per_check[k] if not u[1] or keep(u)]
                    res = analyse(units, k, MODELS[name], pp.SEED)
                    out.setdefault('folds', {}).setdefault(k, {}).setdefault(name, {})[sname] = res
                    print(f'| {k} | {name} | {sname} | ' + ('NA' if not res else
                          f"{res['observed']:.1f}/{res['expected']:.1f} = {res['lr']:.2f} [{res['lr_ci'][0]:.2f}, "
                          f"{res['lr_ci'][1]:.2f}] → {res['points']:g} ({res['buyers']} buyers, {res['tenders']} tenders, "
                          f"{len({str(u[5]) for u in units if u[1]})} cases)") + ' |', flush=True)
    if args.json:
        args.json.write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
