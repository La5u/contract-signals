# Colombia investigator pattern checks

```json
{
  "sample_cap": null,
  "rated_contracts": 24432,
  "loaded_contracts": 24432,
  "entity_years": 30,
  "resolution": {
    "ambiguous": 9,
    "resolved": 30,
    "entity-year not downloaded": 41,
    "not found": 55
  },
  "label_counts_loaded": {
    "first-instance": 29,
    "final": 1
  },
  "elapsed_seconds": 7.813,
  "peak_rss_mib": 350.4,
  "temp": "/home/lasu/.cache/contract-signals/spill",
  "rating_min_buyers": 2,
  "bootstrap_draws": 2000,
  "range_bootstrap_draws": 200,
  "evaluable": {
    "P03 award estimate gap": 21896,
    "P03 buyer mean absolute estimate gap": 24420,
    "P04 direct monthly premium": 0,
    "P06 amendment size": 24229,
    "P07 consecutive direct years": 6483,
    "P08 other open buyers": 118,
    "P09 previous open award": 0,
    "P17 previous design": 7,
    "P17 design word overlap": 7,
    "P22 missing data share": 24432,
    "P08 direct exclusivity claim": 19704
  },
  "measure_units": {
    "P03 award estimate gap": "percentage points: 100 * (award / process budget - 1)",
    "P03 buyer mean absolute estimate gap": "percentage points: buyer-year mean absolute award estimate gap",
    "P04 direct monthly premium": "percent above median matched open monthly price",
    "P06 amendment size": "percent of original amount added",
    "P07 consecutive direct years": "consecutive observed calendar years ending in signing year",
    "P08 other open buyers": "distinct other cached buyers for supplier/category",
    "P09 previous open award": "days since latest earlier open award for buyer/category/object",
    "P17 previous design": "days since latest earlier design for buyer/supplier/category",
    "P17 design word overlap": "shared non-generic normalized object words with that design",
    "P22 missing data share": "percent of buyer-year contracts missing procedure or usable amount"
  }
}
```
10 labelled records with a value (7 cases), 21886 comparisons, 18 buyers

Cross-validated balanced log-loss by number of bins (lower is better):

| K asked | Bins after merging | Mean loss | SE |
|---|---|---|---|
| 2 | 2 | 0.5958 | 0.0703 |
| 3 | 2 | 0.5958 | 0.0703 |
| 4 | 2 | 0.5958 | 0.0703 |
| 5 | 2 | 0.5958 | 0.0703 |
| 6 | 2 | 0.5958 | 0.0703 |
| 8 | 2 | 0.5958 | 0.0703 |
| 10 | 2 | 0.5958 | 0.0703 |
| 12 | 3 | 0.5922 | 0.0727 |
| 15 | 3 | 0.6180 | 0.0758 |
| 20 | 3 | 0.5410 | 0.0591 |

Chosen K = 2 (smallest within one SE of the best, 0.5410 + 0.0591)

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| award estimate gap [min, 0) | 71.4% (5/10, 7 buyers) | 17.9% (1923/21886, 18 buyers) | 2.094 [1.18, 3.57] | 10.7 [2.4, 18.4] | 8.1 points |
| award estimate gap [0, max) | 28.6% (5/10, 7 buyers) | 82.1% (19963/21886, 18 buyers) | 0.734 [0.56, 0.97] | 0.0 [0.0, 0.0] | no points |

One range (cross-validated): P03 award estimate gap in [-0.5432, -0.0003889); nested held-out gain over no split 0.0668 (SE 0.1779): NOT accepted: no better than no split, 0 points; per training fold [-0.5432, -0.0003889), [-0.5432, -0.0003889), [-0.5432, -0.0003889), [-0.19, -0.0003889), [-0.5432, -0.04885); bootstrap (200): lower bound open (min) in 0%, else median -0.5432 [-0.5432, -0.19]; upper bound open (max) in 0%, else median -0.0003889 [-0.19, -0.0003889]

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| award estimate gap [-0.5432, -0.0003889) (cross-validated range) | 71.4% (5/10, 7 buyers) | 5.1% (875/21886, 18 buyers) | 4.524 [1.98, 8.32] | 21.8 [9.8, 30.6] | no points (range not accepted) |

Value-band control (reported): observed 5.0 / expected 1.4, LR 2.07 [1.24, 3.27] -> 0 points (range not accepted)
29 labelled records with a value (9 cases), 24391 comparisons, 18 buyers

Cross-validated balanced log-loss by number of bins (lower is better):

| K asked | Bins after merging | Mean loss | SE |
|---|---|---|---|
| 2 | 2 | 0.7321 | 0.0140 |
| 3 | 3 | 0.7379 | 0.0918 |
| 4 | 4 | 0.7537 | 0.0253 |
| 5 | 5 | 0.6469 | 0.0313 |
| 6 | 6 | 0.7033 | 0.0618 |
| 8 | 8 | 0.8832 | 0.0759 |
| 10 | 10 | 0.7072 | 0.0806 |
| 12 | 10 | 0.7426 | 0.0065 |
| 15 | 13 | 0.6437 | 0.0685 |
| 20 | 14 | 0.6822 | 0.0979 |

Chosen K = 5 (smallest within one SE of the best, 0.6437 + 0.0685)

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| buyer mean absolute estimate gap [min, 0.7525) | 0.0% (0/29, 9 buyers) | 16.7% (3469/24391, 18 buyers) | 0.526 [0.43, 0.67] | 0.0 [0.0, 0.0] | no points |
| buyer mean absolute estimate gap [0.7525, 2.605) | 47.5% (9/29, 9 buyers) | 24.8% (5681/24391, 18 buyers) | 1.389 [1.15, 1.66] | 4.7 [2.0, 7.3] | 3.6 points |
| buyer mean absolute estimate gap [2.605, 76) | 6.8% (11/29, 9 buyers) | 32.0% (5408/24391, 18 buyers) | 0.624 [0.46, 0.90] | 0.0 [0.0, 0.0] | no points |
| buyer mean absolute estimate gap [76, 450) | 22.2% (5/29, 9 buyers) | 16.7% (2887/24391, 18 buyers) | 1.098 [0.50, 1.50] | 1.3 [0.0, 5.8] | no points |
| buyer mean absolute estimate gap [450, max) | 23.5% (4/29, 9 buyers) | 9.9% (6946/24391, 18 buyers) | 1.452 [0.62, 1.84] | 5.4 [0.0, 8.8] | 3.4 points |

One range (cross-validated): P03 buyer mean absolute estimate gap in [0.7525, 2.605); nested held-out gain over no split -0.0626 (SE 0.0844): NOT accepted: no better than no split, 0 points; per training fold [138, 1,388), [0.7525, max), [76, 1,388), [0.7525, 2.605), [138, 1,164); bootstrap (200): lower bound open (min) in 0%, else median 1.541 [0.4771, 450]; upper bound open (max) in 14%, else median 161 [0.8848, 1,388]

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| buyer mean absolute estimate gap [0.7525, 2.605) (cross-validated range) | 47.5% (9/29, 9 buyers) | 24.8% (5681/24391, 18 buyers) | 1.389 [1.14, 1.68] | 4.7 [1.9, 7.5] | no points (range not accepted) |

Value-band control (reported): observed 4.3 / expected 2.1, LR 1.49 [1.18, 1.88] -> 0 points (range not accepted)
P04 direct monthly premium: not estimable: no known labelled values or no known comparisons
29 labelled records with a value (9 cases), 24200 comparisons, 18 buyers

Cross-validated balanced log-loss by number of bins (lower is better):

| K asked | Bins after merging | Mean loss | SE |
|---|---|---|---|
| 2 | 2 | 0.6935 | 0.0002 |
| 3 | 2 | 0.6935 | 0.0002 |
| 4 | 2 | 0.6935 | 0.0002 |
| 5 | 2 | 0.6935 | 0.0002 |
| 6 | 3 | 0.6953 | 0.0090 |
| 8 | 3 | 0.6967 | 0.0035 |
| 10 | 3 | 0.6970 | 0.0034 |
| 12 | 4 | 0.6954 | 0.0119 |
| 15 | 4 | 0.6942 | 0.0138 |
| 20 | 5 | 0.6958 | 0.0154 |

Chosen K = 2 (smallest within one SE of the best, 0.6935 + 0.0002)

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| amendment size [min, 0) | 0.0% (0/29, 9 buyers) | 0.0% (0/24200, 18 buyers) | 0.526 [0.43, 0.67] | 0.0 [0.0, 0.0] | no points |
| amendment size [0, max) | 100.0% (29/29, 9 buyers) | 100.0% (24200/24200, 18 buyers) | 1.013 [1.01, 1.02] | 0.2 [0.1, 0.2] | 0.2 points |

One range (cross-validated): P06 amendment size in [min, 42); nested held-out gain over no split -0.0084 (SE 0.0030): NOT accepted: no better than no split, 0 points; per training fold [25, 28), [25, 28), [25, 28), [25, 28), [min, 50); bootstrap (200): lower bound open (min) in 29%, else median 25 [25, 25]; upper bound open (max) in 0%, else median 28 [8.333, 28]

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| amendment size [min, 42) (cross-validated range) | 100.0% (29/29, 9 buyers) | 97.8% (22258/24200, 18 buyers) | 1.024 [1.01, 1.04] | 0.3 [0.2, 0.6] | no points (range not accepted) |

Value-band control (reported): observed 9.0 / expected 8.3, LR 1.04 [1.02, 1.06] -> 0 points (range not accepted)
P07 consecutive direct years: not estimable: fewer than two scorable case/buyer folds (SE undefined)
P08 other open buyers: not estimable: no known labelled values or no known comparisons
P09 previous open award: not estimable: no known labelled values or no known comparisons
P17 previous design: not estimable: no known labelled values or no known comparisons
P17 design word overlap: not estimable: no known labelled values or no known comparisons
30 labelled records with a value (10 cases), 24402 comparisons, 19 buyers

Cross-validated balanced log-loss by number of bins (lower is better):

| K asked | Bins after merging | Mean loss | SE |
|---|---|---|---|
| 2 | 2 | 0.7712 | 0.0426 |
| 3 | 3 | 0.7575 | 0.0236 |
| 4 | 4 | 0.7623 | 0.0217 |
| 5 | 5 | 0.7462 | 0.0259 |
| 6 | 6 | 0.7596 | 0.0369 |
| 8 | 8 | 0.7466 | 0.0390 |
| 10 | 8 | 0.7420 | 0.0228 |
| 12 | 10 | 0.7624 | 0.0540 |
| 15 | 10 | 0.7531 | 0.0312 |
| 20 | 11 | 0.7676 | 0.0563 |

Chosen K = 3 (smallest within one SE of the best, 0.7420 + 0.0228)

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| missing data share [min, 0.1641) | 42.8% (9/30, 10 buyers) | 56.4% (6206/24402, 19 buyers) | 0.881 [0.67, 1.07] | 0.0 [0.0, 1.0] | no points |
| missing data share [0.1641, 0.3094) | 26.1% (13/30, 10 buyers) | 10.1% (8381/24402, 19 buyers) | 1.579 [0.62, 2.15] | 6.6 [0.0, 11.0] | 4.8 points |
| missing data share [0.3094, max) | 31.1% (8/30, 10 buyers) | 33.5% (9815/24402, 19 buyers) | 0.953 [0.62, 1.27] | 0.0 [0.0, 3.5] | no points |

One range (cross-validated): P22 missing data share in [0.2212, 0.3094); nested held-out gain over no split -0.0469 (SE 0.0219): NOT accepted: no better than no split, 0 points; per training fold [0.214, 0.4202), [0.214, 0.2778), [0.214, 0.3094), [0.2212, 0.2778), [0.1641, 0.4202); bootstrap (200): lower bound open (min) in 11%, else median 0.214 [0.06388, 4.643]; upper bound open (max) in 27%, else median 0.4202 [0.1622, 4.643]

| Interval | Hit rate, labelled | Comparisons | LR shrunk [95 %] | Points [95 %] | Decision |
|---|---|---|---|---|---|
| missing data share [0.2212, 0.3094) (cross-validated range) | 16.1% (12/30, 10 buyers) | 6.4% (2064/24402, 19 buyers) | 1.442 [0.48, 2.12] | 5.3 [0.0, 10.8] | no points (range not accepted) |

Value-band control (reported): observed 1.6 / expected 1.1, LR 1.20 [0.48, 1.84] -> 0 points (range not accepted)

### Binary facts

| Check | Final | First instance | Combined (buyers) | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|
| P08 direct exclusivity claim | NA | 0% (0/9) | 0% (0/9) (3) | 1% (118/19695) | 0.769 [0.62, 0.91] | 0.833 / 0.909 | 0.0 [0.0, 0.0] | no points |

### Binary facts, one per case

| Check | Final | First instance | Combined (buyers) | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|---|---|
| P08 direct exclusivity claim | NA | 0% (0/2) | 0% (0/2) (2) | 1% (118/19695) | 0.833 [0.67, 0.91] | 0.909 / 0.909 | 0.0 [0.0, 0.0] | no points |

## Matrix cells from SECOP I fields (2026-11-15)

Cross-country matrix concepts added to tools/colombia-pattern-checks.py (M measures) and rated on the same conviction
labels (about 30 labelled contracts, 9–10 cases, 18–19 buyers; one CV range per numeric measure, CV only). Full run
/mnt/data/contract-signals/patterns-1113/colombia-1115.* (old P rows unchanged).

| Measure | Labelled (cases) | Result |
|---|---|---|
| M split contracts: earlier direct awards, same buyer/supplier/class, 365 days | 8 (2) | [min, 3), CV no |
| M near threshold: amount / buyer-year largest minor-procedure amount | 2 (2) | CV no |
| M early end: planned end minus liquidation date | – | not estimable (fewer than two scorable folds) |
| M round-percentage increase (A1) | – | not estimable (too few labelled additions) |
| M round amount (A3/A4) | 30 (10) | [2, 4) zeros, CV no |
| M round budget (A5/A6) | 29 (9) | [min, 5), CV no |
| M Benford deviation per supplier (A7) | 30 (10) | [0.183, max), CV no |
| M restricted or invited procedure (selección abreviada de menor cuantía, régimen especial; non-direct only) | 9 (9 cases, one per case) | 22 % vs 24 %, 0.95 [0.53, 1.50] |
| M individual supplier (cédula / persona natural) | 29 | 4 % vs 62 %, 0.55 (counter-direction: convicted contracts went to firms) |

None is a candidate. Colombia's labels are too few for most of these (2–10 cases); the individual-supplier result is a
strong counter-direction because most SECOP I direct awards are personal-service contracts with individuals.
