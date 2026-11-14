#!/usr/bin/env python3
"""Research only: compact rows for the placebo test of the resampling methods (owner 2026-11-09).

  export OUT.tsv.gz   one line per decision-set row: id buyer group case weight value supplier year, then one status
                      letter (s/c/u) per check in CHECKS. Labels are the pooled rigging + court set.
  test OUT.json       fake cases with the real cases' sizes and office spread, built from comparisons, so no true effect;
                      known effects added at 1, 2, 5 points. For each resampling method (buyer; case with comparison
                      offices drawn apart, the trial; case and office drawn together): share of fakes given points, and
                      mean points. Raw rates, no value or type control.
  small OUT.json      (2026-11-11, owner: no arbitrary buyer minimum) the minimum labelled buyers and the shrinkage
                      prior, measured: G of the real labelled offices drawn at random (all their labels and cases kept),
                      hits simulated as test2 (office rate x effect x case factor at the real spread); buyer resampling,
                      points from the 25th percentile, no buyer minimum; per G and prior, the share of label sets given
                      points and mean points at no effect (false), and at +3 and +6 true points (kept).
"""
import argparse
import gzip
import json
import math
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

ks = load('korea_size', 'tools/korea-buyer-share-size.py')
PRIOR = 10   # pp.PRIOR_BUYERS
EFFECTS = (-5, -2, 0, 2, 5)   # true points injected
METHODS = ('buyer', 'case', 'both')
BANDS = ('F1 exact at the floor', 'F2 close to the floor', 'M1 contract changed', 'M2 coordinated bids', 'BID-COUNT 1', 'BID-COUNT 3',
         'BID-COUNT 4-5', 'BID-COUNT 6-10', 'BID-COUNT 11+')
QS = (0.25, 0.35, 0.5)   # share of resamples below the decision LR
CHECKS = ['G3 buyer share >= 5 %', 'G4 concentration', 'N4 supplier dependence >= 25 %', 'BID-COUNT 2',
          'BID-VALID only one valid of 2+', 'B5 large first gap', 'B8 exact floor hit', *ks.ko.PRICE_CHECKS]


def export(out, chosen=None, links=None):
    base = ks.ko.BASE
    CHECKS_ = list(chosen) if chosen else [*CHECKS, *BANDS]   # any check of korea-label-checks.py by exact name
    rows = ks.decision_rows(base / 'opnstd.sqlite', base / 'bid-features-2026-11-02.sqlite', 'both',
                            Path(links) if links else base / 'prec/extract/links.jsonl', CHECKS_)
    present = [c for c in CHECKS_ if c in rows[0]['checks']]
    print('checks:', present, file=sys.stderr)
    with gzip.open(out, 'wt', encoding='utf-8') as w:
        w.write('\t'.join(['id', 'buyer', 'group', 'case', 'weight', 'value', 'supplier', 'year', *present]) + '\n')
        for r in rows:
            ch = r['checks']
            w.write('\t'.join(str(x) for x in (r['id'], r['buyer'], 'label' if 'combined' in r['groups'] else 'comparison',
                                               r.get('case') or '', r.get('weight', 1), ch['_value'] or '',
                                               ch['_supplier'] or '', ch['_year'],
                                               *(ch[c]['status'][0] if ch[c]['status'] in ('signal', 'clear') else 'u'
                                                 for c in present))) + '\n')
    print(len(rows), 'rows ->', out, file=sys.stderr)


def load_rows(path):
    import csv
    rows = list(csv.DictReader(gzip.open(path, 'rt', encoding='utf-8'), delimiter='\t'))
    return rows, list(rows[0])[8:]


class Data:
    def __init__(self, rows, check):
        lab = [r for r in rows if r['group'] == 'label' and r[check] != 'u']
        comp = [r for r in rows if r['group'] != 'label' and r[check] != 'u']
        self.offices = sorted({r['buyer'] for r in comp})
        ox = {b: i for i, b in enumerate(self.offices)}
        self.o = np.array([ox[r['buyer']] for r in comp])
        self.y = np.array([int(r['year'] or 0) for r in comp])
        firms = {}
        self.f = np.array([firms.setdefault(r['supplier'], len(firms)) for r in comp])
        self.hit = np.array([r[check] == 's' for r in comp])
        order = np.lexsort((np.arange(len(comp)), self.y, self.o))
        self.o, self.y, self.f, self.hit = self.o[order], self.y[order], self.f[order], self.hit[order]
        self.nrow, self.nhit = np.bincount(self.o, minlength=len(ox)), np.bincount(self.o, self.hit, len(ox))
        self.start = np.r_[0, np.cumsum(self.nrow)]
        self.frows = {}
        for i, fi in enumerate(self.f):
            self.frows.setdefault(int(fi), []).append(i)
        self.fsize = np.array([len(self.frows[i]) for i in range(len(firms))])
        self.profile = {}
        for r in lab:
            self.profile.setdefault(r['case'], Counter())[r['buyer']] += 1
        self.profile = sorted((sorted(v.values(), reverse=True) for v in self.profile.values()), key=lambda v: -sum(v))
        self.real = lab


def fake_cases(d, rng, kind):
    """Row indices and fake case number. firm: rows of one random firm with enough tenders; block: per office in the
    real case's profile, a run of neighbouring rows (same office, adjacent in time) from a random office."""
    idx, case = [], []
    for c, prof in enumerate(d.profile):
        n = sum(prof)
        if kind == 'firm':
            pool = np.flatnonzero(d.fsize >= n)
            f = int(rng.choice(pool)) if len(pool) else int(np.argmax(d.fsize))
            rs = np.array(d.frows[f])
            take = rs if len(rs) <= n else rng.choice(rs, n, replace=False)
            idx.extend(take.tolist()); case.extend([c] * len(take))
        else:
            for k, o in zip(prof, rng.choice(len(d.offices), len(prof), replace=False)):
                a, m = d.start[o], d.nrow[o]
                k = min(k, m)
                s = a + int(rng.integers(0, m - k + 1))
                idx.extend(range(s, s + k)); case.extend([c] * k)
    idx, keep = np.unique(np.array(idx), return_index=True)
    return idx, np.array(case)[keep]


def shrunk(h1, n1, h0, n0):
    p0 = (h0 + 0.5) / (n0 + 1)
    return ((h1 + PRIOR * p0) / (n1 + PRIOR)) / p0


def replicate(d, rng, kind, effect, B):
    idx, cs = fake_cases(d, rng, kind)
    hit = d.hit[idx].astype(float)
    off = d.o[idx]
    used, bu = np.unique(off, return_inverse=True)
    n_o = d.nrow[used] - np.bincount(bu)
    h_o = d.nhit[used] - np.bincount(bu, hit)
    ok = n_o > 0
    f0 = np.where(ok, h_o / np.maximum(n_o, 1), 0.0)
    p0 = max(f0[ok].mean(), 1e-6)
    if effect:
        L = 2 ** (effect / 10)
        g = rng.gamma(1.0, 1.0, cs.max() + 1)
        flip = np.minimum(1, g[cs] * max(0.0, p0 * (L - 1)) / max(1e-6, 1 - p0))
        hit = np.maximum(hit, rng.random(len(hit)) < flip)
    order = np.argsort(bu, kind='stable')
    bu, cs, hit = bu[order], cs[order], hit[order]
    cu, cs = np.unique(cs, return_inverse=True)
    starts = np.flatnonzero(np.r_[True, bu[1:] != bu[:-1]])
    size = np.diff(np.r_[starts, len(bu)])
    G, C = len(used), len(cu)
    f1 = np.add.reduceat(hit, starts) / size
    point = float(shrunk(f1.sum(), G, f0[ok].sum(), ok.sum()))
    out = {'point': point}
    T = rng.multinomial(G, np.full(G, 1 / G), B).astype(float)
    M = rng.multinomial(C, np.full(C, 1 / C), B).astype(float)[:, cs]
    sm = np.add.reduceat(M, starts, axis=1)
    fm = np.add.reduceat(M * hit, starts, axis=1) / np.maximum(sm, 1)
    bw = sm / size
    T2 = rng.multinomial(G, np.full(G, 1 / G), B).astype(float)
    stats = {'buyer': (T.sum(1), (T * f1).sum(1), T), 'case': (bw.sum(1), (bw * fm).sum(1), T2),
             'both': ((T * bw).sum(1), (T * bw * fm).sum(1), T)}
    for name, (n1, h1, Tc) in stats.items():
        lr = shrunk(h1, n1, (Tc * f0 * ok).sum(1), (Tc * ok).sum(1))
        q = float(np.sort(lr[np.isfinite(lr)])[int(0.25 * B)])
        out[name] = max(0.0, 10 * math.log2(min(q, point))) if G >= 10 else 0.0
    out['p0'], out['G'] = p0, G
    return out


def test(path, reps, B, out):
    rows, checks = load_rows(path)
    res = {}
    for check in checks:
        d = Data(rows, check)
        print(check, 'offices', len(d.offices), 'label rows', len(d.real), file=sys.stderr, flush=True)
        for kind in ('firm', 'block'):
            for effect in EFFECTS:
                rng = np.random.default_rng(zlib.crc32(f'{check}-{kind}-{effect}'.encode()))
                rs = [replicate(d, rng, kind, effect, B) for _ in range(reps)]
                row = {'mean_point_lr': round(float(np.mean([r['point'] for r in rs])), 3),
                       'p0': round(float(np.mean([r['p0'] for r in rs])), 3)}
                for m in METHODS:
                    v = np.array([r[m] for r in rs])
                    row[m] = {'with_points': round(float((v > 0).mean()), 3), 'mean_points': round(float(v.mean()), 2),
                              'median_points': round(float(np.median(v)), 2)}
                res[f'{check}|{kind}|{effect}'] = row
                print(' ', kind, effect, row, file=sys.stderr, flush=True)
    Path(out).write_text(json.dumps(res, indent=1) + '\n')


def spread(hits, exp, cases):
    """Between-case spread of the hit rate beyond chance, as the variance of a mean-1 case factor (moments)."""
    r = hits.sum() / max(exp.sum(), 1e-9)
    e = r * exp
    O, E = np.bincount(cases, hits), np.bincount(cases, e)
    return max(0.0, float((((O - E) ** 2 - E * np.maximum(1 - E / np.maximum(np.bincount(cases), 1), 0)).sum()) / max((E ** 2).sum(), 1e-9)))


def test2(path, reps, B, out):
    """Real labels' offices and case structure; hits simulated from the office's own comparison rate x effect x case
    factor (gamma, mean 1, variance = the check's real between-case spread, or 0, or double). Neutral for every check."""
    rows, checks = load_rows(path)
    res = {}
    for check in checks:
        d = Data(rows, check)
        ox = {b: i for i, b in enumerate(d.offices)}
        lab = sorted((ox[r['buyer']], r['case'], r[check] == 's') for r in d.real if r['buyer'] in ox)
        o0 = np.array([x[0] for x in lab])
        cu, cs = np.unique([x[1] for x in lab], return_inverse=True)
        real = np.array([x[2] for x in lab], float)
        f = d.nhit / np.maximum(d.nrow, 1)
        V = spread(real, f[o0], cs)
        used, bu = np.unique(o0, return_inverse=True)
        f0 = f[used]
        G, C = len(used), len(cu)
        starts = np.flatnonzero(np.r_[True, bu[1:] != bu[:-1]])
        size = np.diff(np.r_[starts, len(bu)])
        print(check, 'offices', G, 'cases', C, 'spread', round(V, 2), file=sys.stderr, flush=True)
        for vname, var in (('none', 0.0), ('real', V), ('double', 2 * V)):
            for effect in EFFECTS:
                rng = np.random.default_rng(zlib.crc32(f'{check}-{vname}-{effect}'.encode()))
                L = 2 ** (effect / 10)
                pts = {(m, q): [] for m in ('buyer', 'case') for q in QS}
                lrs, neg = [], []
                for _ in range(reps):
                    g = rng.gamma(1 / var, var, C) if var > 0 else np.ones(C)
                    hit = (rng.random(len(lab)) < np.minimum(1, f[o0] * L * g[cs])).astype(float)
                    f1 = np.add.reduceat(hit, starts) / size
                    point = float(shrunk(f1.sum(), G, f0.sum(), G))
                    lrs.append(point)
                    T = rng.multinomial(G, np.full(G, 1 / G), B).astype(float)
                    T2 = rng.multinomial(G, np.full(G, 1 / G), B).astype(float)
                    M = rng.multinomial(C, np.full(C, 1 / C), B).astype(float)[:, cs]
                    sm = np.add.reduceat(M, starts, axis=1)
                    fm = np.add.reduceat(M * hit, starts, axis=1) / np.maximum(sm, 1)
                    bw = sm / size
                    sets = {'buyer': shrunk((T * f1).sum(1), T.sum(1), (T * f0).sum(1), T.sum(1)),
                            'case': shrunk((bw * fm).sum(1), bw.sum(1), (T2 * f0).sum(1), T2.sum(1))}
                    neg.append(min(0.0, 10 * math.log2(max(max(np.sort(sets['buyer'])[int(0.75 * B)], point), 1e-9))))
                    for m, v in sets.items():
                        v = np.sort(v)
                        for q in QS:
                            pts[(m, q)].append(max(0.0, 10 * math.log2(max(min(v[int(q * B)], point), 1e-9))))
                row = {'mean_lr': round(float(np.mean(lrs)), 3), 'p0': round(float(f0.mean()), 3)}
                for (m, q), v in pts.items():
                    v = np.array(v)
                    row[f'{m}@{q}'] = [round(float((v > 0).mean()), 3), round(float(v.mean()), 2)]
                row['buyer@neg'] = [round(float((np.array(neg) < 0).mean()), 3), round(float(np.mean(neg)), 2)]
                res[f'{check}|{vname}|{effect}'] = row
                print(' ', vname, effect, row, file=sys.stderr, flush=True)
        res[f'{check}|spread'] = V
    Path(out).write_text(json.dumps(res, indent=1) + '\n')


SMALL_G = (3, 5, 8, 10, 15, 25, 50)
SMALL_PRIORS = (0, 5, 10, 20)
SMALL_EFFECTS = (0, 3, 6)


def small(path, reps, B, out):
    rows, checks = load_rows(path)
    res = {}

    def sh(h1, n1, h0, n0, prior):
        p0 = (h0 + 0.5) / (n0 + 1)
        return ((h1 + prior * p0) / (n1 + prior)) / p0

    for check in checks:
        d = Data(rows, check)
        ox = {b: i for i, b in enumerate(d.offices)}
        lab = sorted((ox[r['buyer']], r['case']) for r in d.real if r['buyer'] in ox)
        real = np.array([r[check] == 's' for r in sorted(d.real, key=lambda r: (ox.get(r['buyer'], -1), r['case']))
                         if r['buyer'] in ox], float)
        o_all = np.array([x[0] for x in lab])
        cu_all, cs_all = np.unique([x[1] for x in lab], return_inverse=True)
        f = d.nhit / np.maximum(d.nrow, 1)
        V = spread(real, f[o_all], cs_all)
        offices = np.unique(o_all)
        print(check, 'labelled offices', len(offices), 'spread', round(V, 2), file=sys.stderr, flush=True)
        res[f'{check}|offices'] = int(len(offices))
        for G in SMALL_G:
            if G > len(offices):
                continue
            for effect in SMALL_EFFECTS:
                rng = np.random.default_rng(zlib.crc32(f'small-{check}-{G}-{effect}'.encode()))
                L = 2 ** (effect / 10)
                pts = {pr: [] for pr in SMALL_PRIORS}
                for _ in range(reps):
                    pick = rng.choice(offices, G, replace=False)
                    sel = np.isin(o_all, pick)
                    o0, cs = o_all[sel], np.unique(cs_all[sel], return_inverse=True)[1]
                    g = rng.gamma(1 / V, V, cs.max() + 1) if V > 0 else np.ones(cs.max() + 1)
                    hit = (rng.random(len(o0)) < np.minimum(1, f[o0] * L * g[cs])).astype(float)
                    used, bu = np.unique(o0, return_inverse=True)
                    starts = np.flatnonzero(np.r_[True, bu[1:] != bu[:-1]])
                    f1 = np.add.reduceat(hit, starts) / np.diff(np.r_[starts, len(bu)])
                    f0 = f[used]
                    T = rng.multinomial(G, np.full(G, 1 / G), B).astype(float)
                    for pr in SMALL_PRIORS:
                        point = float(sh(f1.sum(), G, f0.sum(), G, pr))
                        v = np.sort(sh((T * f1).sum(1), T.sum(1), (T * f0).sum(1), T.sum(1), pr))
                        pts[pr].append(max(0.0, 10 * math.log2(max(min(v[int(0.25 * B)], point), 1e-9))))
                for pr, v in pts.items():
                    v = np.array(v)
                    res[f'{check}|G{G}|effect{effect}|prior{pr}'] = [round(float((v > 0).mean()), 3), round(float(v.mean()), 2)]
                print(' ', G, effect, {pr: res[f'{check}|G{G}|effect{effect}|prior{pr}'] for pr in SMALL_PRIORS},
                      file=sys.stderr, flush=True)
    Path(out).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('stage', choices=['export', 'test', 'test2', 'small'])
    p.add_argument('out')
    p.add_argument('--rows', default='/mnt/data/contract-signals/korea/case-trial/placebo-rows.tsv.gz')
    p.add_argument('--reps', type=int, default=300)
    p.add_argument('--boot', type=int, default=400)
    p.add_argument('--checks', help='export: exact check names, separated by |')
    p.add_argument('--links', help='export: court links file (default prec/extract/links.jsonl; e.g. court + audit links)')
    a = p.parse_args()
    {'export': lambda: export(a.out, a.checks and a.checks.split('|'), a.links), 'test': lambda: test(a.rows, a.reps, a.boot, a.out),
     'test2': lambda: test2(a.rows, a.reps, a.boot, a.out),
     'small': lambda: small(a.rows, a.reps, a.boot, a.out)}[a.stage]()
