# Colombia investigator patterns: continuous measures, 2026-11-13

Progress: definitions 22/22 reviewed; 10 continuous measures and one binary fact implemented; sample 200/200 completed at 71.0 rated contracts/second including cache loading and rating; ETA complete; last error none. Initial artifact saving failed because the cache is read-only in this sandbox; the successful run uses stdout and writes no temporary artifacts. No full rating run performed. If work exceeds ten minutes, this authorized plan file is its status file.

## Existing labels and rating

Import `colombia-conviction-checks.py` unchanged. Read leads using its exact outcome/label filter; call `load_years`, `resolve` and `analysis_rows` unchanged, including the one-per-case selection. Restore each row's case from the last resolved label for its UID, exactly matching `analysis_rows`' label assignment. Case keys are prefixed strings so case zero is not false/missing. No label definitions, ambiguity rules, weights, cohort or UID policies are reimplemented. Historical helper checks computed by `analysis_rows` are discarded.

Import `korea-curves.py`; each numeric measure calls its `Data`, `cv_range` feasibility check and `curve`. That reuses comparison-percentile candidate endpoints, `best_range`, whole-case labelled folds and buyer comparison folds, nested held-out gain against no split, the one-SE acceptance rule, case/buyer endpoint bootstrap, `rated` and the existing buyer-weighted LR and intervals. Country-specific cutoffs and minimum counts are absent. The shared algorithm's quantile grid, folds, smoothing, bootstrap settings and mathematical requirement of two scorable folds for an SE are retained. The shared rater's measured minimum of two buyers is retained; no extra minimum is imposed. Bins are shared-curve diagnostics, not additional scoring ranges. No second range is requested: this smoke test provides no evidence for one.

For every measure the report contains the selected half-open interval, nested CV acceptance, labelled/comparison buyer-weighted shares inside it, shrunk LR and its 95% interval. Non-estimable measures explicitly report unknown interval and a reason, rather than inventing a cutoff. A rejected range earns no calibrated points, regardless of its descriptive in-sample LR. The chosen interval is also rated on the existing one-per-case subset without selecting it again. Binary facts use the existing Colombia `report_rows`. Unknown input is `None`, excluded from rating, never coerced to zero. An observed zero count/share remains zero.

## Definitions replacing the rules

All quantities are emitted per selected contract as raw values. Buyer-year summaries are repeated on that buyer-year's contracts. Text stays in memory. Exact normalized nonempty object equality has no minimum title length. Scope words use normalized whitespace tokens minus the existing generic stopwords and design/production terms; there is no minimum token length or required word overlap. Procedure/category placeholders remain unknown. Positive denominator and nonnegative amendment validation express domain validity, not learned signal cuts.

| Pattern | Raw measure definition and unit | Former fixed rule removed / availability |
|---|---|---|
| P01 | Unavailable | Failed-round links, past bidder identities and rejected prices missing. |
| P02 | Unavailable | Linked failed-round estimates and scope versions missing. |
| P03 | Contract gap = `100 * (award / process_budget - 1)` percentage points; buyer-year mean absolute gap over eligible contracts, percentage points | Replaces award/budget [0.98, 1.0001], >=80% near-estimate share and >=5 eligible awards. No fixed inner proximity band remains. Budget must identify a single loaded award: a shared process total is not an individual award estimate. This identity constraint is retained, not a statistical count minimum. |
| P04 | Direct award's monthly-price premium = `100 * ((amount/duration) / median(open reference monthly prices) - 1)`, percent | Replaces >20% premium and same-year reference window. Reference: same supplier hash, category, exact object and contract type across all cached years. Median is the statistical reference, not a signal threshold. Non-direct or absent comparable price is unknown. |
| P05 | Unavailable | Item markups/prices and independent suppliers' all-bid vectors missing. |
| P06 | `100 * added_amount / original_amount`, percent | Replaces [49%, 50%) amendment band. Zero observed additions stays zero; missing additions stays unknown. No legal-cap assertion. |
| P07 | Consecutive direct-award calendar-year run ending in the contract signing year, years | Replaces three-year test. Walk back the same buyer/supplier's observed direct-award years without a lookback window. Run is known only if a downloaded predecessor buyer-year establishes its end; missing predecessor history means unknown. Non-direct applicability is unknown. No amount/threshold-splitting test: statutory thresholds/applicability missing. |
| P08 | Distinct other cached buyers where supplier/category won an open procedure, count, conditional on the direct exclusivity claim | Replaces existence cutoff and same-year window with the raw count over the cache. A separate binary fact records the direct award's explicit exclusivity/no-plurality reason, without a number. Missing procedure/reason is unknown; missing supplier/category makes count unknown. Zero means no observed other cached buyer, not national absence. |
| P09 | Days since latest strictly earlier open award matching buyer/category/exact object, for a current direct award | Replaces y-1 matching and previous-year requirement. Search all cached dated history. Missing earlier matching award is unknown, not zero. No bidder/specification-collapse test: fields absent. |
| P10 | Unavailable | All-bid prices missing. |
| P11 | Unavailable | Losing bidders and longitudinal bid outcomes missing. |
| P12 | Unavailable | Bid counts and specifications/clause text missing; selected proponents are not all offers. |
| P13 | Unavailable | Incorporation dates, employees, revenue and reference-job values missing. |
| P14 | Unavailable | Historical sanctions/exclusion intervals missing. |
| P15 | Unavailable | Bid prices and disqualification outcomes missing. |
| P16 | Unavailable | Tendered/awarded line quantities missing. |
| P17 | Days since latest strictly earlier design for buyer/supplier/category; shared non-generic normalized object-word count with that design | Replaces <=548 days, >=2 shared words and previous-year coverage gate. Production wording and design wording remain categorical facts. Search all cached dated designs; no matching design is unknown. For tied latest dates, report largest observed overlap. Word overlap may be zero; these are separate measures, each selecting one interval, not two ranges of the same measure. |
| P18 | Unavailable | Subcontractor identities/addresses/shares missing. |
| P19 | Unavailable | All-bidder contacts/staff and estimate-quote sources missing. |
| P20 | Unavailable | Notice publication, bid closing and award timestamps missing; upload is not notice publication. |
| P21 | Unavailable | Lot-linked upheld complaint decisions missing. |
| P22 | `100 * missing_contracts / buyer_year_contracts`, percent; missing = unknown procedure or unusable amount | Replaces >=10% missingness flag. Does not pretend an absent all-offers schema is per-contract missing offer count. |

P03's buyer mean absolute gap measures buyer-level estimate proximity without first inventing a per-award near-estimate cutoff. P17 uses the most recent design independently of overlap so word count does not silently become a matching threshold. P04 uses the existing duration conversion (days/30 to nominal months), which is a unit convention, not a signal cutoff.

## Sampling, privacy and limits

`--sample N` caps rated rows, not context: retain the existing deterministic label-first, comparison buyer-round-robin sampler. Sample results are deliberately biased smoke tests, not population estimates or adopted calibration. Read the small cached gzip files sequentially through the unchanged loader; no network or row-wise random reads. Cache gaps make these observed-history proxies, not nationwide completeness claims. Full historical price references and buyer-year summaries can include later contracts: this is retrospective research, not a prospective prediction claim. Monthly prices do not adjust scope, inflation or taxes.

`--temp` defaults to `~/.cache/contract-signals/spill`, controls Python temporary storage and `TMPDIR`, and rejects `/tmp`. This in-memory implementation creates no spill files on the current cache. `--out PREFIX` writes aggregate `.json`/`.md` and `PREFIX-measures.jsonl` containing only hashed contract/buyer/case IDs and numeric/binary/null measures. Open endpoints serialize as `-inf`/`inf`, undefined statistics as null, using strict JSON. `--out -` emits the aggregate object plus raw-measure rows as JSON to stdout without creating files. Output paths under `/tmp` are rejected. No source references, names, phones, emails or addresses are emitted. Bytecode writing is disabled.

Inherited limitations remain: selected downloaded buyer-years; table-local UID deduplication without source namespacing; first duplicate source wins; the resolver can map several leads to a UID and grouping retains the last label; comparison contracts are unlabelled, not proven clean. Resolver matching heuristics are retained because label loading is explicitly reused, not investigator-pattern cutoffs being calibrated here.

Sample command actually run:

```sh
python tools/colombia-pattern-checks.py --sample 200 --temp ~/.cache/contract-signals/spill --out -
```

The stdout JSON was parsed in memory and checked for 200 raw-measure rows, hashed identifiers and explicit unknown values. Synthetic in-memory assertions passed for a 25% premium, a raw amendment percentage, a four-year run, a 1,461-day switch, a 1,096-day design gap with only one shared word, observed zero counts, missing/censored unknowns, short object titles, shared-budget exclusion and strict JSON. No test fixtures or temporary files were written.

Exact full-run command (NOT executed):

```sh
python tools/colombia-pattern-checks.py --temp ~/.cache/contract-signals/spill --out ~/.cache/contract-signals/spill/colombia-pattern-continuous-full
```

Estimate for the unchanged 24,432-contract cache: 30–180 seconds, 0.4–0.8 GiB peak RSS. This extrapolates the sample's measured cache loading and shared-curve rating, allowing more intervals to become estimable in full rating; it is not a full-run benchmark. A larger cache or slower mounted reads can increase both. The sample remained well below 3 GB and ten minutes.

## Measured sample run

```json
{
  "sample_cap": 200,
  "rated_contracts": 200,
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
  "elapsed_seconds": 2.816,
  "peak_rss_mib": 351.4,
  "temp": "/home/lasu/.cache/contract-signals/spill",
  "rating_min_buyers": 2,
  "bootstrap_draws": 2000,
  "range_bootstrap_draws": 200,
  "evaluable": {
    "P03 award estimate gap": 154,
    "P03 buyer mean absolute estimate gap": 190,
    "P04 direct monthly premium": 0,
    "P06 amendment size": 190,
    "P07 consecutive direct years": 16,
    "P08 other open buyers": 1,
    "P09 previous open award": 0,
    "P17 previous design": 0,
    "P17 design word overlap": 0,
    "P22 missing data share": 200,
    "P08 direct exclusivity claim": 120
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

| Measure | Known labels / comparisons | Chosen interval | CV accepted | Label share | Comparison share | LR [95%] |
|---|---:|---|---|---:|---:|---|
| P03 award estimate gap | 10 / 144 | [-0.6689620000000005, -0.003578367933056319] | False | 0.714 | 0.075 | 3.562 [1.623, 6.427] |
| P03 buyer mean absolute estimate gap | 29 / 161 | [0.657622861529781, 2.595237360813411] | False | 0.475 | 0.241 | 1.412 [1.166, 1.69] |
| P04 direct monthly premium | 0 / 0 | unknown | False: no known labelled values or no known comparisons | NA | NA | NA |
| P06 amendment size | 29 / 161 | unknown | False: no eligible enriched interval across held-out folds | NA | NA | NA |
| P07 consecutive direct years | 2 / 14 | unknown | False: fewer than two scorable case/buyer folds (SE undefined) | NA | NA | NA |
| P08 other open buyers | 0 / 1 | unknown | False: no known labelled values or no known comparisons | NA | NA | NA |
| P09 previous open award | 0 / 0 | unknown | False: no known labelled values or no known comparisons | NA | NA | NA |
| P17 previous design | 0 / 0 | unknown | False: no known labelled values or no known comparisons | NA | NA | NA |
| P17 design word overlap | 0 / 0 | unknown | False: no known labelled values or no known comparisons | NA | NA | NA |
| P22 missing data share | 30 / 170 | [0.19603567346063286, 0.2926205207527713] | False | 0.261 | 0.07 | 1.926 [0.556, 3.413] |
