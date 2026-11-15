Romania investigator patterns: full run

| Measure (unit) | Chosen [a, b) | CV accepts | Labelled share | Comparison share | LR [95% interval] |
|---|---|---|---|---|---|
| P03-RATIO (%) | [46.82209528, 119) | False | 100.00% | 86.80% | 1.103 [1.065, 1.146] |
| P03-BUYER-GAP (percentage points) | not estimable | False | NA | NA | NA |
| P07-YEARS (years) | [-inf, 1) | False | 98.50% | 86.80% | 1.113 [1.051, 1.208] |
| P09-TRANSITION (binary) | true | None | 0.00% | 1.20% | 0.846 [0.687, 0.917] |
| P09-OFFER-DROP (offers) | [-5, 4.88) | False | 100.00% | 98.90% | 1.006 [1.002, 1.012] |
| P09-DAYS (days) | [-inf, 725.95) | False | 100.00% | 87.40% | 1.026 [1.007, 1.074] |
| P17-DAYS (days) | not estimable | False | NA | NA | NA |
| P17-WORDS (words) | not estimable | False | NA | NA | NA |
| P20-REVERSED (binary) | true | None | 0.00% | 0.00% | 0.253 [0.250, 0.256] |
| P22-MISSING (%) | not estimable | False | NA | NA | NA |

```json
{
  "sample_candidate_cap_per_year": null,
  "years": [
    2007,
    2008,
    2009,
    2010,
    2011,
    2012,
    2013,
    2014,
    2015,
    2016,
    2017,
    2018,
    2019,
    2020,
    2021,
    2022,
    2023,
    2024,
    2025
  ],
  "normalized_buyer_rows": 182639,
  "rating_rows": 9769,
  "labelled_rows": 75,
  "comparison_rows": 9694,
  "labelled_buyers": 31,
  "linking": {
    "unresolved: none": 15,
    "resolved by notice": 24,
    "unresolved: notice": 26,
    "resolved by reviewed choice": 35,
    "resolved by buyer name + winner": 21,
    "unresolved: ambiguous": 20,
    "unresolved: no notice match": 1,
    "resolved by buyer CUI + winner": 5,
    "resolved by buyer name + winner + date": 2
  },
  "raw_records_examined": 4134194,
  "conflicting_raw_joins": 9677,
  "raw_matched_contracts": 172960,
  "elapsed_seconds": 386.87,
  "peak_rss_mib": 920.8
}
```

Shares are buyer weighted. Unlabelled comparisons are not proven clean.
One interval per numeric measure; no second range requested without evidence of a second mode.
Observed histories and buyer denominators are truncated in sample mode.
Missing histories remain unknown; a measured streak is limited by observed coverage.

## Matrix cells from SEAP fields (2026-11-15)

Eight cross-country matrix concepts added to tools/romania-pattern-checks.py (M-* measures) and rated on the same
labelled universe (75 labelled awards, 31 buyers, 9,694 comparisons; rule: weighted by appeal outcome, all procedures;
one CV range per numeric measure, CV only, no frozen holdout). Full run
/mnt/data/contract-signals/patterns-1113/romania-1115.* (old P-rows unchanged).

| Measure | Known labelled / comparison | Range, CV | Labelled vs comparison | LR [95 %] |
|---|---|---|---|---|
| M-OFFERS offers, competitive procedures | 61 / 5,337 | [1, 7.4), CV yes (gain 0.049 ± 0.030) | 100 % vs 83.4 % | 1.16 [1.10, 1.25] |
| M-RESTRICTED restricted or invited procedure | 75 / 9,694 | binary | 18.4 % vs 32.6 % | 0.67 [0.43, 0.92] |
| M-NOTICE-DAYS participation notice → award notice | 69 / 8,521 | [45, 1312), CV no | 100 % vs 89.9 % | 1.10 |
| M-SIGN-GAP signature → award-notice publication | 71 / 9,137 | [1, 711), CV no | 100 % vs 92.6 % | 1.07 |
| M-SPLIT earlier direct awards, same buyer/winner/CPV group, 365 days | 2 / 586 | CV no | – | 1.01 |
| M-ROUND-AMOUNT trailing zeros of amount | 75 / 9,687 | no enriched interval (labels not rounder) | – | – |
| M-ROUND-EST trailing zeros of estimate | 59 / 5,216 | no enriched interval | – | – |
| M-INDIVIDUAL 13-digit personal-number winner | 75 / 9,691 | binary | 0 % vs 0 % | – |

Reading: only the offer count passes CV, and its range says "fewer than about eight offers" (no labelled award had
eight or more, against 17 % of comparisons) with LR 1.16: real but too weak for meaningful points, and the single-offer
end is not enriched (RO0 single offer 0.8). Restricted or invited procedures go the other way (rigged procedures were
mostly open tenders). Split contracts cannot be rated: only 2 labelled direct awards. Round amounts and estimates are
not more common among labels. Individual suppliers do not appear among labelled winners.

Last two Romania matrix cells (run /mnt/data/contract-signals/patterns-1113/romania-1115c.*; other rows unchanged):

| Measure | Known labelled / comparison | Range, CV | Labelled vs comparison | LR [95 %] |
|---|---|---|---|---|
| M-BENFORD winner's first-digit MAD over its cohort contracts (A7) | 75 / 9,691 | [0.016, 0.183), CV no (gain −0.016 ± 0.032) | 98.9 % vs 82.0 % | 1.17 |
| M-THRESHOLD amount / buyer-year largest amount in the same value-capped procedure | 4 / 941 | [0.19, ∞), CV not estimable (one scorable fold) | 100 % vs 21.4 % | 1.84 [1.25, 2.88] |

Neither is a candidate. Benford: the CV range only excludes extreme deviations (suppliers with very few contracts).
Threshold: all 4 labelled awards in capped procedures sit in the upper 80 % of their buyer-year's range, but 4 awards
cannot be cross-validated. The supplier history for Benford is limited to the labelled buyers' rows.
