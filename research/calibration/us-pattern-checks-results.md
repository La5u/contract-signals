# US pattern checks: results (research only)

Tool: tools/us-pattern-checks.py. Labels: DOJ rigging cases, tier B (case company at case agency, conduct
years, case products; tools/us-case-products.py). Comparisons: other vendors' base awards, same office,
fiscal year and PSC group. Ranges chosen on folds 1-4; "Holdout" rates the same range on frozen fold 0.

## collusion

Design: 5781 labelled awards (11 cases), 442518 comparisons. Holdout: 1169 labelled (2 cases).

| Check | Range | CV | Labelled hit | Comparison hit | LR [95 %] | Decision | Holdout LR |
|---|---|---|---|---|---|---|---|
| offers Offers received (count) | [7.0, 8.0) | no | 2.9% (199/5413, 421 offices) | 2.5% (16430/392050, 389 offices) | 1.132 [0.81, 1.511] | CV rejected; no points | 2.175 [0.871, 4.359] |
| single-offer Single offer, competed award | yes/no |  | 46.3% (1928/5306, 415 offices) | 34.3% (65482/372215, 384 offices) | 1.342 [1.238, 1.448] | 3.8 points | 0.342 [0.276, 0.444] |
| not-competed Not competed (extent competed B/C/G/NDO) | yes/no |  | 3.6% (122/5777, 427 offices) | 10.9% (25219/442336, 389 offices) | 0.341 [0.22, 0.493] | no points | 1.066 [0.401, 2.057] |
| one-source Only one source (SSS) | yes/no |  | 1.6% (53/5777, 427 offices) | 6.6% (15696/441969, 389 offices) | 0.253 [0.126, 0.432] | no points | 0.559 [0.244, 1.267] |
| mods Modifications after award (count) | | | | | | fewer than two scorable folds | |
| growth Total obligated / options value at award (ratio) | [0.9680755983905966, 1.0) | no | 3.1% (138/5780, 427 offices) | 1.7% (3732/442432, 389 offices) | 1.674 [1.033, 2.402] | CV rejected; no points | 0.363 [0.283, 0.48] |
| sol-days Solicitation to award (days) | [80.0, 189.0) | no | 7.2% (91/1383, 242 offices) | 5.0% (4831/36757, 267 offices) | 1.382 [0.892, 2.063] | CV rejected; no points | 0.714 [0.556, 0.909] |

## collusion, no indictment-only cases

Design: 5755 labelled awards (9 cases), 442518 comparisons. Holdout: 1168 labelled (1 cases).

| Check | Range | CV | Labelled hit | Comparison hit | LR [95 %] | Decision | Holdout LR |
|---|---|---|---|---|---|---|---|
| offers Offers received (count) | [7.0, 8.0) | no | 3.0% (199/5387, 418 offices) | 2.5% (16430/392050, 389 offices) | 1.144 [0.826, 1.544] | CV rejected; no points | 2.239 [0.94, 4.537] |
| single-offer Single offer, competed award | yes/no |  | 46.3% (1926/5290, 412 offices) | 34.3% (65482/372215, 384 offices) | 1.341 [1.234, 1.453] | 3.9 points | 0.353 [0.284, 0.462] |
| not-competed Not competed (extent competed B/C/G/NDO) | yes/no |  | 3.4% (112/5751, 424 offices) | 10.9% (25219/442336, 389 offices) | 0.328 [0.209, 0.47] | no points | 1.097 [0.434, 2.055] |
| one-source Only one source (SSS) | yes/no |  | 1.4% (44/5751, 424 offices) | 6.6% (15696/441969, 389 offices) | 0.228 [0.11, 0.388] | no points | 0.575 [0.25, 1.319] |
| mods Modifications after award (count) | | | | | | fewer than two scorable folds | |
| growth Total obligated / options value at award (ratio) | [0.9680755983905966, 1.0) | no | 3.1% (138/5754, 424 offices) | 1.7% (3732/442432, 389 offices) | 1.69 [1.077, 2.43] | CV rejected; no points | 0.373 [0.29, 0.489] |
| sol-days Solicitation to award (days) | [80.0, 189.0) | no | 7.2% (91/1383, 242 offices) | 5.0% (4831/36757, 267 offices) | 1.382 [0.873, 2.078] | CV rejected; no points | 0.714 [0.556, 0.909] |

## rigging incl. bribery

Design: 6914 labelled awards (15 cases), 442518 comparisons. Holdout: 1169 labelled (2 cases).

| Check | Range | CV | Labelled hit | Comparison hit | LR [95 %] | Decision | Holdout LR |
|---|---|---|---|---|---|---|---|
| offers Offers received (count) | [2.0, 3.0) | no | 14.8% (914/6535, 477 offices) | 13.9% (53461/392050, 389 offices) | 1.054 [0.897, 1.228] | CV rejected; no points | 1.057 [0.492, 1.829] |
| single-offer Single offer, competed award | yes/no |  | 43.4% (1973/5477, 461 offices) | 34.3% (65482/372215, 384 offices) | 1.259 [1.162, 1.361] | 2.9 points | 0.342 [0.276, 0.444] |
| not-competed Not competed (extent competed B/C/G/NDO) | yes/no |  | 7.2% (1073/6907, 483 offices) | 10.9% (25219/442336, 389 offices) | 0.657 [0.489, 0.855] | no points | 1.066 [0.401, 2.057] |
| one-source Only one source (SSS) | yes/no |  | 4.5% (993/6902, 481 offices) | 6.6% (15696/441969, 389 offices) | 0.673 [0.465, 0.92] | no points | 0.559 [0.244, 1.267] |
| mods Modifications after award (count) | | | | | | fewer than two scorable folds | |
| growth Total obligated / options value at award (ratio) | [0.7908488024589809, 1.0) | no | 3.9% (315/6911, 483 offices) | 3.2% (8157/442432, 389 offices) | 1.168 [0.838, 1.595] | CV rejected; no points | 0.424 [0.303, 0.636] |
| sol-days Solicitation to award (days) | [80.0, 189.0) | no | 7.3% (93/1392, 243 offices) | 5.0% (4831/36757, 267 offices) | 1.393 [0.906, 2.069] | CV rejected; no points | 0.714 [0.556, 0.909] |


## Reading (2026-11-15)

- No check is confirmed. The frozen holdout holds 2 cases (1,169 awards, mostly one case), so it cannot confirm a
  design result either way; the design folds hold 11 collusion cases, one of which contributes about 4,800 awards
  (each office counts once, but one case still dominates many offices).
- Single offer among competed awards: 1.34 [1.24, 1.45] on the design folds, 0.34 on the holdout. Not robust.
- Not competed (0.34) and only one source (0.25) go the other way: rigged awards were competed (cover bids need a
  competition), as in Korea's single-bid check.
- Modifications: no range could be scored (most awards have none; too few distinct comparison percentiles).
- Label gap: 40 of 68 DOJ cases have no FPDS recipient match (subcontractors, foreign or Afghan firms, pre-2009,
  buyers outside FPDS such as NATO, Amtrak, cities); FY2007, 2008, 2010 and 2012 databases are missing. More US
  cases (court dockets, GAO bid protests, suspension/debarment records) would be needed before any US points.
