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
