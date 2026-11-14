#!/usr/bin/env python3
"""Research only: an empirical-Bayes rating of every Korean check, tested against today's rule (owner 2026-11-11:
no arbitrary numbers; plan in research/calibration/untested-checks-plan.md, "Empirical-Bayes rating").

Rows: tools/korea-case-placebo.py export files (one status letter per check per decision-set row, pooled rigging +
court labels), several files with the same rows in the same order, read side by side.

Per check, on a set of labelled cases:
  raw     ln LR = ln(sum of labelled buyers' hit rates / sum of the same buyers' comparison rates); each labelled buyer
          counts once (its tenders weighted by label weight within it); comparison rate per buyer (h + 1/2)/(n + 1)
          (Jeffreys). Half a buyer at LR 1 is added to both sums so that a check with no labelled hit stays finite.
          Standard error by linearisation over buyers (the buyer is the resampling unit, as on the site).
  today   the site's rule: LR shrunk by PRIOR_BUYERS buyers towards 1, the 25th percentile of BOOT buyer resamples,
          at most the shrunk LR, floored at LR 1 (no negative points).
  eb      empirical Bayes: the distribution of true ln LR over all checks estimated from the checks' raw estimates
          and errors (nonparametric maximum likelihood on a fine grid, no shape assumed); a check's ln LR is its
          posterior mean. eb+ floors it at 0 as the site does; eb-normal assumes a normal distribution instead.
Test: leave one case out. Every case in turn is held out, every rating is fitted on the other cases, and the held-out
case's labelled tenders are scored by the log-likelihood of their check outcomes given the predicted hit probability
(the buyer's comparison odds x LR, so it stays below 1; a proper scoring rule; each held-out buyer counts once). Reported as the gain over
LR 1 (no information), summed over checks and cases; the method with the larger gain predicts unseen cases better.

  python3 -I tools/korea-eb-rating.py ROWS.tsv.gz [ROWS2.tsv.gz ...] --json OUT.json
  python3 -I tools/korea-eb-rating.py --controls CONTROLS.json --json OUT.json
      the same prior and posterior on tools/korea-bid-controls.py output (its unshrunk ln LR and buyer-resampled SE
      per check), one prior per control model, fitted on that model's checks (exact duplicates counted once).
"""
import argparse
import csv
import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load  # noqa: E402

pp = load('pp', 'tools/propose-indicator-points.py')
GRID = np.linspace(-6, 6, 1201)      # ln LR grid for the nonparametric prior; resolution only, not a modelling choice
TO_POINTS = pp.PDO / math.log(2)     # points = PDO x log2 LR


def read(paths):
    """The files side by side (same rows, same order), each turned into an int8 block as it is read: holding every
    file's rows as Python lists took several GB on the 800k-row audit exports (2026-11-13). Same S as before."""
    cols, meta, blocks = [], None, []
    table = np.zeros(256, dtype=np.int8)
    table[ord('s')], table[ord('c')], table[ord('u')] = 2, 1, 0
    for p in paths:
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            r = csv.reader(f, delimiter='\t')
            head = next(r)
            k = len(head) - 8
            letters, n, first = [], 0, not blocks
            if first:
                meta = []
            for i, x in enumerate(r):
                if first:
                    meta.append(x[:8])
                elif i >= len(meta) or x[:4] != meta[i][:4]:
                    sys.exit(f'{p}: rows differ from {paths[0]}')
                st = ''.join(x[8:])
                if len(st) != k or st.strip('scu'):
                    sys.exit(f'{p}: row {i + 2} has unexpected status values')
                letters.append(st)
                n += 1
        if blocks and n != len(meta):
            sys.exit(f'{p}: rows differ from {paths[0]}')
        cols += head[8:]
        raw = ''.join(letters).encode('ascii')
        blocks.append(table[np.frombuffer(raw, dtype=np.uint8)].reshape(n, k) if raw else np.zeros((n, k), dtype=np.int8))
        del letters
    S = np.concatenate(blocks, axis=1) if len(blocks) > 1 else blocks[0]
    buyers = {b: i for i, b in enumerate(sorted({m[1] for m in meta}))}
    lab = np.array([m[2] == 'label' for m in meta])
    cases = sorted({m[3] for m, l in zip(meta, lab) if l})
    cidx = {c: i for i, c in enumerate(cases)}
    return {'checks': cols, 'S': S, 'buyer': np.array([buyers[m[1]] for m in meta]), 'label': lab,
            'case': np.array([cidx[m[3]] if l else -1 for m, l in zip(meta, lab)]),
            'weight': np.array([float(m[4] or 1) for m in meta]), 'nbuyers': len(buyers), 'ncases': len(cases)}


class Check:
    """One check's comparison rates per buyer and its labelled tenders."""

    def __init__(self, d, j):
        s = d['S'][:, j]
        comp = ~d['label'] & (s > 0)
        n = np.bincount(d['buyer'][comp], minlength=d['nbuyers'])
        h = np.bincount(d['buyer'][comp], s[comp] == 2, d['nbuyers'])
        self.f0 = (h + 0.5) / (n + 1)
        self.has = n > 0
        keep = d['label'] & (s > 0) & self.has[d['buyer']]
        self.b, self.case, self.w = d['buyer'][keep], d['case'][keep], d['weight'][keep]
        self.hit = (s[keep] == 2).astype(float)

    def buyers(self, mask):
        """Per labelled buyer in mask: hit rate (label-weighted), comparison rate, buyer weight."""
        b, w, h = self.b[mask], self.w[mask], self.hit[mask]
        ub, inv = np.unique(b, return_inverse=True)
        sw = np.bincount(inv, w)
        f1 = np.bincount(inv, w * h) / np.maximum(sw, 1e-12)
        bw = np.zeros(len(ub))
        np.maximum.at(bw, inv, w)
        return f1, self.f0[ub], bw


def raw(f1, f0, bw):
    A, B = (bw * f1).sum(), (bw * f0).sum()
    half = 0.5 * B / max(bw.sum(), 1e-12)                      # half a buyer at LR 1
    A2, B2 = A + half, B + half
    n = len(f1)
    if n < 2:
        return math.log(A2 / B2), float('inf')
    z = bw * (f1 / A2 - f0 / B2)
    return math.log(A2 / B2), math.sqrt(n / (n - 1) * (z ** 2).sum())


def today(f1, f0, bw, rng):
    G = len(f1)
    if G < pp.MIN_BUYERS:
        return 0.0
    shr = lambda a, b, n: ((a + pp.PRIOR_BUYERS * b / n) / (n + pp.PRIOR_BUYERS)) / (b / n)
    W = bw.sum()
    point = shr((bw * f1).sum(), (bw * f0).sum(), W)
    T = rng.multinomial(G, np.full(G, 1 / G), pp.BOOT).astype(float) * bw
    lrs = np.sort(shr((T * f1).sum(1), (T * f0).sum(1), T.sum(1)))
    return max(0.0, math.log(min(lrs[int(pp.CONFIDENT_Q * len(lrs))], point)))


def npmle(y, s):
    ok = np.isfinite(s)
    L = np.exp(-0.5 * ((y[ok, None] - GRID[None]) / s[ok, None]) ** 2) / s[ok, None]
    pi = np.full(len(GRID), 1 / len(GRID))
    for _ in range(5000):
        post = L * pi
        post /= post.sum(1, keepdims=True)
        new = post.mean(0)
        if np.abs(new - pi).max() < 1e-10:
            pi = new
            break
        pi = new
    return pi


def posterior_mean(y, s, pi):
    w = pi * np.exp(-0.5 * ((y - GRID) / s) ** 2)
    return float((GRID * w).sum() / w.sum())


def normal_prior(y, s):
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    best = None
    for tau in np.linspace(0, 3, 3001):
        v = s ** 2 + tau ** 2
        mu = (y / v).sum() / (1 / v).sum()
        ll = -0.5 * (np.log(v) + (y - mu) ** 2 / v).sum()
        if best is None or ll > best[0]:
            best = (ll, mu, tau)
    return best[1], best[2]


def fit(checks, train_mask_of, rng):
    """All methods' ln LR per check on the training labels."""
    y, s, tod = [], [], []
    for c in checks:
        f1, f0, bw = c.buyers(train_mask_of(c))
        if len(f1) == 0:
            y.append(0.0); s.append(float('inf')); tod.append(0.0)
            continue
        a, b = raw(f1, f0, bw)
        y.append(a); s.append(b); tod.append(today(f1, f0, bw, rng))
    y, s = np.array(y), np.array(s)
    pi = npmle(y, s)
    mu, tau = normal_prior(y, s)
    # A check never evaluated on a labelled tender carries no evidence: 0, not the prior mean.
    eb = np.array([posterior_mean(a, b, pi) if np.isfinite(b) else 0.0 for a, b in zip(y, s)])
    ebn = np.array([a if not np.isfinite(b) else (a * tau ** 2 + mu * b ** 2) / (tau ** 2 + b ** 2) if tau > 0 else mu
                    for a, b in zip(y, s)])
    return {'raw': y, 'today': np.array(tod), 'eb': eb, 'eb+': np.maximum(eb, 0), 'eb-normal': ebn,
            'eb-normal+': np.maximum(ebn, 0), 'none': np.zeros(len(y))}, {'se': s, 'pi': pi, 'mu': mu, 'tau': tau}


def score(c, mask, lnlr):
    """Held-out log-likelihood of the labelled outcomes in mask, each buyer counting once."""
    b, h, w = c.b[mask], c.hit[mask], c.w[mask]
    if not len(b):
        return 0.0
    o = math.exp(lnlr) * c.f0[b]          # LR applied to the odds, so p stays below 1 (logistic link, same for every method)
    p = o / (o + 1 - c.f0[b])
    ub, inv = np.unique(b, return_inverse=True)
    ww = w / np.bincount(inv, w)[inv]
    return float((ww * (h * np.log(p) + (1 - h) * np.log(1 - p))).sum())


def controls(path, out_path):
    src = json.loads(Path(path).read_text())
    out = {'source': str(path), 'family': src.get('family'), 'models': {}}
    for model, res in src['models'].items():
        # Standard error: the buyer-resampled one, but at least the counting error of the labelled hits
        # (Poisson, Jeffreys: 1 / sqrt(hits + 1/2)); with no or few hits every resample looks alike and the
        # resampled error collapses towards 0.
        se_of = lambda r: max(r['ln_lr_se'], 1 / math.sqrt(r['observed'] + 0.5)) if r.get('ln_lr_se') is not None else None
        rows = {k: r for k, r in res.items() if r and se_of(r)}
        uniq = {}
        for k, r in rows.items():
            uniq.setdefault((r['ln_lr_raw'], se_of(r)), k)
        y = np.array([key[0] for key in uniq])
        s = np.array([key[1] for key in uniq])
        pi = npmle(y, s)
        mu, tau = normal_prior(y, s)
        print(f'\n## {model}: {len(rows)} checks ({len(uniq)} distinct); normal prior mean {mu * TO_POINTS:.1f} points, '
              f'sd {tau * TO_POINTS:.1f}\n')
        print('| Check | raw points (SE) | today | empirical Bayes | normal prior | buyers |')
        print('|---|---|---|---|---|---|')
        m = {}
        for k, r in res.items():
            if not r:
                continue
            se = se_of(r)
            eb = posterior_mean(r['ln_lr_raw'], se, pi) if se else 0.0
            ebn = (r['ln_lr_raw'] * tau ** 2 + mu * se ** 2) / (tau ** 2 + se ** 2) if se else 0.0
            m[k] = {'raw_points': round(r['ln_lr_raw'] * TO_POINTS, 1),
                    'raw_se_points': se and round(se * TO_POINTS, 1),
                    'today_points': r['points'], 'eb_points': round(eb * TO_POINTS, 1),
                    'eb_normal_points': round(ebn * TO_POINTS, 1), 'buyers': r['buyers']}
            print(f"| {k} | {m[k]['raw_points']} ({m[k]['raw_se_points']}) | {r['points']} | {m[k]['eb_points']} | {m[k]['eb_normal_points']} | {r['buyers']} |")
        out['models'][model] = {'prior_normal_points': [round(mu * TO_POINTS, 2), round(tau * TO_POINTS, 2)],
                                'npmle_support_points': [[round(float(g) * TO_POINTS, 1), round(float(q), 4)]
                                                         for g, q in zip(GRID, pi) if q > 1e-3],
                                'checks': m}
    Path(out_path).write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('rows', nargs='*')
    ap.add_argument('--controls', type=Path)
    ap.add_argument('--json', type=Path, required=True)
    a = ap.parse_args()
    if a.controls:
        return controls(a.controls, a.json)
    d = read(a.rows)
    checks = [Check(d, j) for j in range(len(d['checks']))]
    print(f"{len(d['checks'])} checks, {d['ncases']} cases, {int(d['label'].sum())} labelled rows", flush=True)
    rng = np.random.default_rng(pp.SEED)
    full, info = fit(checks, lambda c: np.ones(len(c.b), bool), rng)
    methods = list(full)
    gain = {m: np.zeros(len(checks)) for m in methods}
    per_case = {m: np.zeros(d['ncases']) for m in methods}
    for k in range(d['ncases']):
        est, _ = fit(checks, lambda c: c.case != k, rng)
        for j, c in enumerate(checks):
            mask = c.case == k
            if not mask.any():
                continue
            base = score(c, mask, 0.0)
            for m in methods:
                g = score(c, mask, est[m][j]) - base
                gain[m][j] += g
                per_case[m][k] += g
        if k % 10 == 0:
            print(f'case {k + 1}/{d["ncases"]}', flush=True)
    print('\nHeld-out log-likelihood gain over LR 1, leave one case out (higher is better; SE over cases):')
    out = {'checks': d['checks'], 'cases': d['ncases'], 'methods': {}, 'full_fit': {}}
    for m in methods:
        tot, se = per_case[m].sum(), per_case[m].std(ddof=1) * math.sqrt(d['ncases'])
        print(f'  {m:12s} {tot:9.2f}  (SE {se:.2f})')
        out['methods'][m] = {'gain': round(float(tot), 3), 'se': round(float(se), 3),
                             'per_check': {c: round(float(g), 3) for c, g in zip(d['checks'], gain[m])}}
    for m in ('eb', 'eb+', 'eb-normal'):
        diff = per_case[m] - per_case['today']
        print(f'  {m} minus today: {diff.sum():.2f} (SE {diff.std(ddof=1) * math.sqrt(len(diff)):.2f})')
        out['methods'][m]['minus_today'] = [round(float(diff.sum()), 3), round(float(diff.std(ddof=1) * math.sqrt(len(diff))), 3)]
    print(f"\nPrior fitted on all cases: normal mean {info['mu']:.3f}, sd {info['tau']:.3f} (ln LR)")
    print('\n| Check | raw points (SE) | today | eb | eb-normal | held-out gain today / eb |')
    print('|---|---|---|---|---|---|')
    for j, c in enumerate(d['checks']):
        r = {m: round(float(full[m][j]) * TO_POINTS, 1) for m in methods}
        out['full_fit'][c] = {**r, 'raw_se_points': round(float(info['se'][j]) * TO_POINTS, 1)}
        print(f"| {c} | {r['raw']} ({out['full_fit'][c]['raw_se_points']}) | {r['today']} | {r['eb']} | {r['eb-normal']} | "
              f"{gain['today'][j]:.2f} / {gain['eb'][j]:.2f} |")
    out['prior'] = {'normal_mean': info['mu'], 'normal_sd': info['tau'],
                    'npmle_support': [[round(float(g), 2), round(float(p), 4)] for g, p in zip(GRID, info['pi']) if p > 1e-3]}
    a.json.write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
