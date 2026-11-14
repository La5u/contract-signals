# Ukraine investigator patterns — full cohort
Input: 11462 rows (original cohort 11462); 11462 cached tender reads; 0 unavailable. Observed history restricted to input rows. Sample results prove execution only. Checks 4/7a/7b/8 use a separate same-buyer direct-award comparison. Unknown is never zero. Ranges use comparison percentiles and nested case/buyer-held-out CV; LR uses existing buyer weighting and bootstrap. No second range requested: no demonstrated need. Null range bounds mean open ends.
Direct comparison coverage: {"all_year_listings": 0, "buyer_years": 81, "candidate_scan_truncated": false, "comparison_contracts": 0, "eligible_labelled_contracts": 65, "inspected_candidates": 8326, "labelled_buyers": 55, "labelled_contracts": 67, "labelled_tenders": 67, "listed_candidates": 8326, "listing_gaps": 0, "uncached_candidates": 4881, "unknown_or_placeholder_buyer_contracts": 2}
Direct arm: 65 labelled, 0 comparison.
## all tenders: 2716 labelled, 8679 comparison; direct rows excluded from competitive arm: 67
| Measure | Chosen [a, b) | CV accepts | Labelled share | Comparison share | LR [95%] |
|---|---|---|---|---|---|
| 1 Failed rounds before direct (count) | unavailable | NA | NA | NA | No linked failed-round bidder/price history in contract-row cohort. |
| 2 Failed-round estimate increase (%) | unavailable | NA | NA | NA | No failed-round scope/version and estimate series in contract-row cohort. |
| 3 Buyer exact-ceiling share (%) | [1.3157894736842106, 25.0) | False | 11.8% (816/2637) | 11.5% (2634/8457) | 1.024 [0.987, 1.061] |
| 3-ratio Award / estimate (ratio) | [0.9473703743895822, 0.9999563132974916) | True | 61.6% (1587/2624) | 45.2% (4054/8448) | 1.36 [1.29, 1.437] |
| 4 Direct unit-price premium (%) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 5a Matched independent-supplier lines (count) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5a-spread Matched-line markup spread (percentage points) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5a-markup Minimum matched-line markup (%) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5b Exact bidder-price-ratio recurrence (events) | [2.0, 13.0) | True | 2.8% (102/2288) | 0.5% (100/5660) | 4.799 [2.743, 8.908] |
| 6 Amendment distance from applicable cap (percentage points) | unavailable | NA | NA | NA | No signed-to-final unit-price versions or applicable dated cap/review rule. |
| 7a Consecutive direct pair-years (years) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 7b Same-day direct pair (contracts) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 7b-limit Amount / applicable direct-award limit (ratio) | unavailable | NA | NA | NA | No validated dated applicable direct-award limit; historical bands removed. |
| 8 Sole-source winner competitive elsewhere | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 9 Competition to direct | binary | None | 0.0% (0/289) | 0.0% (0/551) | 0.102 [0.086, 0.123] |
| 9-offers Prior minus current offers (count) | [11.0, 18.0) | False | 1.0% (63/289) | 0.5% (147/551) | 1.207 [0.09, 1.782] |
| 10 Lowest-two bid gap (%) | [0.003853250206747048, 5.946132339235787) | True | 72.9% (1838/2527) | 63.9% (4362/6609) | 1.139 [1.093, 1.188] |
| 11 Prior cover losses before win (events) | [2.0, 6.0) | False | 9.4% (55/370) | 5.4% (59/754) | 1.605 [0.889, 2.932] |
| 12 Lone bids with restrictive clause (count) | unavailable | NA | NA | NA | Document metadata is not restrictive-clause text matched to each lot. |
| 13 Winner age (days) | [-inf, 7315.84) | False | 90.7% (2059/2269) | 84.3% (5846/6798) | 1.076 [1.05, 1.102] |
| 14 Signing during exclusion | binary | None | NA | NA | None |
| 15 Cheaper rejected bids below highest winner (count) | [3.0, inf) | False | 2.8% (59/2527) | 1.1% (72/6609) | 2.31 [1.46, 3.767] |
| 16 Extra quantity with unawarded valid lot (%) | unavailable | NA | NA | NA | Fewer than two scorable folds or no eligible range |
| 17 Days since nearest prior design award (days) | unavailable | NA | NA | NA | Fewer than two scorable folds or no eligible range |
| 18 Related reciprocal subcontractor | binary | None | NA | NA | None |
| 19 Bidders share contact or address | binary | None | 8.4% (195/2608) | 0.6% (105/8369) | 13.832 [9.586, 22.475] |
| 20 Dates in wrong order | binary | None | 0.0% (0/2687) | 0.0% (0/8547) | 0.009 [0.009, 0.009] |
| 21 Upheld complaint on awarded lot | binary | None | 0.0% (0/2643) | 0.0% (0/8591) | 0.009 [0.009, 0.009] |
| 22 Buyer missing-key-field share (%) | [-inf, 25.0) | True | 99.8% (2645/2716) | 97.0% (8361/8679) | 1.029 [1.02, 1.04] |
Direct arm: 16 labelled, 0 comparison.
## one per case: 873 labelled, 8679 comparison; direct rows excluded from competitive arm: 67
| Measure | Chosen [a, b) | CV accepts | Labelled share | Comparison share | LR [95%] |
|---|---|---|---|---|---|
| 1 Failed rounds before direct (count) | unavailable | NA | NA | NA | No linked failed-round bidder/price history in contract-row cohort. |
| 2 Failed-round estimate increase (%) | unavailable | NA | NA | NA | No failed-round scope/version and estimate series in contract-row cohort. |
| 3 Buyer exact-ceiling share (%) | [0.6493506493506493, 14.285714285714286) | True | 15.3% (225/834) | 8.9% (2355/8457) | 1.7 [1.526, 1.872] |
| 3-ratio Award / estimate (ratio) | [0.9473703743895822, 0.9999909144642353) | True | 60.4% (508/832) | 46.0% (4139/8448) | 1.309 [1.219, 1.402] |
| 4 Direct unit-price premium (%) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 5a Matched independent-supplier lines (count) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5a-spread Matched-line markup spread (percentage points) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5a-markup Minimum matched-line markup (%) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 5b Exact bidder-price-ratio recurrence (events) | [2.0, 13.0) | False | 1.3% (19/717) | 0.5% (100/5660) | 2.198 [0.777, 4.62] |
| 6 Amendment distance from applicable cap (percentage points) | unavailable | NA | NA | NA | No signed-to-final unit-price versions or applicable dated cap/review rule. |
| 7a Consecutive direct pair-years (years) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 7b Same-day direct pair (contracts) | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 7b-limit Amount / applicable direct-award limit (ratio) | unavailable | NA | NA | NA | No validated dated applicable direct-award limit; historical bands removed. |
| 8 Sole-source winner competitive elsewhere | unavailable | NA | NA | NA | No cached same-buyer comparison direct awards |
| 9 Competition to direct | binary | None | 0.0% (0/87) | 0.0% (0/551) | 0.238 [0.185, 0.313] |
| 9-offers Prior minus current offers (count) | [11.0, 18.0) | False | 2.7% (33/87) | 0.5% (147/551) | 2.702 [0.196, 4.084] |
| 10 Lowest-two bid gap (%) | [0.003853250206747048, 4.5130431678189185) | False | 70.1% (550/787) | 60.8% (4163/6609) | 1.151 [1.084, 1.219] |
| 11 Prior cover losses before win (events) | [2.0, 3.0) | False | 11.7% (9/83) | 3.6% (42/754) | 2.729 [1.248, 5.391] |
| 12 Lone bids with restrictive clause (count) | unavailable | NA | NA | NA | Document metadata is not restrictive-clause text matched to each lot. |
| 13 Winner age (days) | [-inf, 9653.0) | False | 99.5% (707/710) | 97.6% (6661/6798) | 1.02 [1.011, 1.028] |
| 14 Signing during exclusion | binary | None | NA | NA | None |
| 15 Cheaper rejected bids below highest winner (count) | [3.0, inf) | False | 2.9% (20/787) | 1.1% (72/6609) | 2.389 [1.245, 4.309] |
| 16 Extra quantity with unawarded valid lot (%) | unavailable | NA | NA | NA | Fewer than two scorable folds or no eligible range |
| 17 Days since nearest prior design award (days) | unavailable | NA | NA | NA | No known values in both eligible groups |
| 18 Related reciprocal subcontractor | binary | None | NA | NA | None |
| 19 Bidders share contact or address | binary | None | 9.6% (71/826) | 0.6% (105/8369) | 15.744 [10.431, 25.814] |
| 20 Dates in wrong order | binary | None | 0.0% (0/865) | 0.0% (0/8547) | 0.018 [0.017, 0.019] |
| 21 Upheld complaint on awarded lot | binary | None | 0.0% (0/844) | 0.0% (0/8591) | 0.018 [0.017, 0.019] |
| 22 Buyer missing-key-field share (%) | [-inf, 25.0) | True | 99.8% (834/873) | 97.0% (8361/8679) | 1.029 [1.02, 1.039] |
Elapsed: 594.39 seconds. Contract measures contain hashes only.

## #15 and #11 definition fix and bid-count strata (2026-11-14)

#15 was unknown (not 0) when the winner was not the highest bid or a cheaper bid was not rejected, so only tenders
showing the pattern (plus one-bid zeros) were rated; the earlier 2.46 [2.26, 2.68] was an artefact. Now: known whenever
>= 2 comparable bids, 0 when absent. #11 likewise is 0 (not unknown) when the winner lost earlier at the buyer but no
pair is a persistent cover. Result above: #15 range [3, inf) 2.31 [1.46, 3.77], CV not accepted (one per case 2.39,
CV no); #11 1.61, CV no.

#15 rated inside bid-count strata (range chosen per stratum; tools/ukraine-15-controls.py):

| Stratum | Range | CV | Labelled hits | Comparison hits | LR [95 %] | One per case |
|---|---|---|---|---|---|---|
| 2 bids | [min, 1) | yes | 1209/1348 | 3408/3953 | 1.10 [1.06, 1.14] | 1.06, CV no |
| 3 bids | [1, max) | yes | 117/512 | 196/1432 | 1.46 [1.14, 1.87] | 1.58 [1.13, 2.16], CV no |
| 4–5 bids | [3, max) | no | 50/490 | 66/927 | 1.57 [1.05, 2.32] | 1.69, CV no |
| 6+ bids | [0.4, 5.04) | no | 8/177 | 3/297 | 5.1 [1.6, 24] | 4.5 [0.2, 24.8] |

A weak signal (~1.5) inside 3–5-bid tenders, not robust per case: not a site candidate.

## Direct-award arm (#4, #7a, #7b, #8): blocked (2026-11-14)

The same-buyer direct-award comparison fetched all 8,326 candidates (4.5 h), but 0 were direct awards: the prozorro.gov.ua
search's year window (date[tender]) drops direct awards (they have no tender period), so the buyer/year listings held
competitive tenders only. Without the date filter, buyer[] + proc_type[]=reporting/negotiation does list direct awards,
but the search stops at 1,000 results (50 pages of 20), newest first, and no other date filter applies to them
(date[enquiry]/date[award] give 0, unknown date fields are ignored, tenderID-prefix text search gives 0). For large
buyers that reaches only the latest year or two, while the 67 labelled direct awards are mostly 2016-2020, so a
comparison from it would be time-confounded. Needs another source of old direct awards (Prozorro CDB API feed or a bulk
OCDS export) - not started.

### Update: unblocked through the CDB feed index (2026-11-14, provisional)

tools/fetch-prozorro-feed-index.py indexes every tender from the public CDB API feed (ids, buyer EDRPOU, method,
status, dates; no contacts); `tools/ukraine-pattern-checks.py --feed-index DIR` takes the comparison from it: the
labelled buyers' complete reporting/negotiation tenders in the labelled buyer-years (rated), plus every earlier year of
those buyers since 2015 as history only (not rated, so #7a sees whole runs). Provisional run on the first 1.68M index rows
(the feed is ordered by last modification, so tenders modified after early 2018 are still missing): 13,088 candidates
fetched, 6,234 rated comparison + 6,850 history-only; 65 labelled direct awards (16 cases).

| Check | All tenders: range, CV, labelled vs comparison hits, LR | One per case |
|---|---|---|
| 7a consecutive direct pair-years | [-inf, 2): CV no; 52/65 vs 3,783/6,234; 1.23 [1.08, 1.42] | 1.23 [0.98, 1.62], CV no |
| 7b same-day direct pairs | [-inf, 2): CV yes; 58/65 vs 2,662/6,234; 1.53 [1.30, 1.82] | [-inf, 6): 1.24, CV no |
| 4 direct unit-price premium | no values | no values |
| 8 sole source but competes elsewhere | no values | no values |

Both rated measures point the other way from the pattern: labelled direct awards are more often one-off (no run of
years, no same-day sibling) than the same buyers' other direct awards. Not a candidate (counter-direction, weak, one-per-
case not accepted). #4 and #8 need the winner's competitive wins anywhere in Prozorro: neither CDB feed returns
suppliers (opt_fields tested on tenders and contracts), the site search reportedly ignores supplier codes, and no free
bulk source with supplier EDRPOU was found (Terra 2026-11-14; paid APIs exist, owner decision). #8 additionally found no
direct award citing absence of competition. Final run after the full index: rerun the same command.
