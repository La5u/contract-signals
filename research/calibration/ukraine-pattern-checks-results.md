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

## Direct-award arm (#4, #7a, #7b, #8): first attempt blocked (2026-11-14; resolved below)

The same-buyer direct-award comparison fetched all 8,326 candidates (4.5 h), but 0 were direct awards: the prozorro.gov.ua
search's year window (date[tender]) drops direct awards (they have no tender period), so the buyer/year listings held
competitive tenders only. Without the date filter, buyer[] + proc_type[]=reporting/negotiation does list direct awards,
but the search stops at 1,000 results (50 pages of 20), newest first, and no other date filter applies to them
(date[enquiry]/date[award] give 0, unknown date fields are ignored, tenderID-prefix text search gives 0). For large
buyers that reaches only the latest year or two, while the 67 labelled direct awards are mostly 2016-2020, so a
comparison from it would be time-confounded. Needs another source of old direct awards (Prozorro CDB API feed or a bulk
OCDS export) - not started.

### Update: unblocked through the CDB feed index (2026-11-14; provisional runs, final below)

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

Second provisional run (2026-11-14 20:21, index read to 23M rows / feed at 2024-11): 43,237 candidates fetched, 24,767
rated comparison + 18,452 history-only; 65 labelled (16 cases). #7a < 2 years 1.14 [1.01, 1.28] (CV yes), one per case
1.06, CV no; #7b < 6 same-day 1.13 [1.07, 1.19] (CV yes), one per case 1.15, CV no; #4/#8 no values. With the larger
comparison both effects shrink toward 1: still counter-direction, negligible. Final run after the full index.

**Final run (2026-11-14 21:49, full index: 30,889,388 tenders to 2026-11-13).** 43,381 candidates, all fetched (0
uncached): 24,911 rated comparison + 18,452 history-only; 65 labelled direct awards (16 cases). Output (outside the
repository) /mnt/data/contract-signals/patterns-1113/ukraine-direct-final.{md,json}.

| Check | All tenders | One per case |
|---|---|---|
| 7a consecutive direct pair-years | [-inf, 2): CV yes; 47/65 vs 11,710/24,911; 1.14 [1.01, 1.28] | [-inf, 4): 1.06 [1.02, 1.10], CV no |
| 7b same-day direct pairs | [-inf, 6): CV yes; 63/65 vs 18,476/24,911; 1.13 [1.07, 1.19] | [-inf, 6): 1.15 [1.07, 1.26], CV no |
| 4 direct unit-price premium | no values | no values |
| 8 sole source but competes elsewhere | no values | no values |

Verdict: #7a and #7b are not candidates (counter-direction, LR ≈ 1.1, not accepted per case). #4 and #8 remain untested
for lack of supplier-level history (owner decision on a paid API).

**#4-buyer (2026-11-15): same-buyer variant of #4, any supplier.** Direct-award unit price ÷ the same buyer's latest
earlier competitive price for the same item (CPV + unit + exact description), the price being the item unit value or,
for a single-item contract, value ÷ quantity. References: the cohort's competitive lines plus all 31,360 complete
competitive tenders of the labelled buyers from the feed index (48 buyers, 11,357 priced contracts). Result: 240 of the
24,911 comparison direct awards get a value (median premium -1.6 %), **0 of the 65 labelled** - not ratable. Unit
prices are rare in Prozorro contracts (~9 % of items) and exact item descriptions seldom recur, so #4 stays untested in
Ukraine with or without supplier history.

## Bid timing and weekend signature (2026-11-15)

Matrix rows "winner submits close to deadline", "winner submits last" (Korea Y3) and "weekend signature" (Korea N2),
added to tools/ukraine-pattern-checks.py and run on the full cohort (2,716 labelled, 8,679 comparison competitive
awards; output /mnt/data/contract-signals/patterns-1113/ukraine-1115.*; earlier checks unchanged, e.g. #15 2.31).

| Check | All tenders: range / CV, labelled vs comparison, LR [95 %] | One per case |
|---|---|---|
| Y3-deadline winner bid hours before the deadline | [49.8, 52.2) h, CV no; 2.3 % vs 0.8 %; 2.65 [1.42, 4.83] | [2.0, 23.7) h, CV no; 50.8 % vs 40.9 %; 1.24 [1.10, 1.37] |
| Y3-last winner submitted last, ties included | 47.4 % vs 52.2 %; 0.91 [0.84, 0.98] | 0.87 [0.78, 0.96] |
| N2 contract signed on a weekend | 0.8 % vs 1.1 %; 0.70 [0.34, 1.22] | 1.04 [0.38, 1.93] |

Not candidates: the deadline range is a narrow band that CV rejects (the one-per-case range differs entirely), the
winner is slightly *less* often the last bidder among labelled awards, and weekend signatures are equally rare.

## Rotation of winners, #57 (2026-11-15)

Matrix row "rotation of winners" (Korea B10). For a competitive award with at least two identified bidders and one
winner among them: the number of other tenders at the same buyer, dated within 365 days on either side, in which this
winner bid and one of today's co-bidders won. A count with one CV-chosen range. Full cohort run
/mnt/data/contract-signals/patterns-1113/ukraine-1115b.* (earlier checks unchanged, e.g. #15 2.31, #7a 1.14).

| Scope | Range, CV | Labelled vs comparison | LR [95 %] |
|---|---|---|---|
| All tenders | [1, 10), CV yes | 4.9 % (307/2,288) vs 2.7 % (398/5,660) | 1.78 [1.36, 2.35] |
| One per case | [1, 10), CV yes | 6.3 % (66/717) vs 2.7 % | 2.26 [1.54, 3.17] |

The first new Ukraine check in this batch that CV accepts in both scopes, with the same range in each. The
comparisons come from the labelled buyers' own buyer-years, so buyer size is partly held fixed. Caveats: the window
uses tenders up to a year *after* the award (research only, as Korea B10); a site version would need a past-only
variant and its own run. No frozen holdout exists for this Ukraine cohort, so the result is CV-only. Korea B10 was
not robust; this Ukraine result is the reason to keep it in the matrix.

Past-only variant #57-past (site-usable: only tenders 1–365 days *before* the award), full run
/mnt/data/contract-signals/patterns-1113/ukraine-1115c.* (other rows unchanged, #15 2.31, #57 1.78):

| Scope | Range, CV | Labelled vs comparison | LR [95 %] |
|---|---|---|---|
| All tenders | [1, ∞), CV yes | 2.8 % (187/2,288) vs 1.4 % (228/5,660) | 1.89 [1.32, 2.71] |
| One per case | [1, ∞), CV yes | 3.7 % (36/717 cases) vs 1.4 % | 2.48 [1.51, 3.84] |

The signal does not depend on future tenders: the past-only count holds at the same strength, CV accepts it in both
scopes, and 36 separate cases hit (so it is not one large case). It is rare (about 3 % of labelled awards), so its
points would be small but real. Candidate for a Ukraine site check once the owner decides; still CV-only (no frozen
holdout in this cohort).

### Controls: rotation is really repeated co-bidding (2026-11-15)

Full run /mnt/data/contract-signals/patterns-1113/ukraine-1115d.* with three control counts per competitive award
(earlier tenders at the buyer in the 365 days before: all with ≥ 2 bids `_buyer_past`; those where the winner and one of
today's co-bidders both bid `_cobid_past`; today's bid count `_nbids`) and a row dump (hashed ids) analysed with
tools/ukraine-rotation-controls.py (observed / expected labelled hits within control strata, strata = comparison
quartiles, case bootstrap) and tools/ukraine-dump-rate.py (the tool's own CV-range rating; reproduces #57-past exactly).

#57-past under controls (observed / expected):

| Control | All tenders | One per case |
|---|---|---|
| bid count | 2.01 [1.45, 2.73] | 1.24 [0.83, 1.68] |
| buyer activity | 2.59 [1.92, 3.34] | 1.85 [1.26, 2.51] |
| earlier joint bids (chance to rotate) | **0.73 [0.55, 0.93]** | 0.78 [0.57, 1.01] |

Among awards whose winner had bid together with a co-bidder before, labelled awards rotate *less* (28 % vs 35 %). So
#57-past is not a rotation signal: it is carried by the earlier joint bidding itself. Rotation as such is withdrawn
as a site candidate.

Repeated co-bidding, `_cobid_past` (winner and a co-bidder bid together at this buyer in the year before), rated with
the tool's procedure:

| Scope | Range, CV | Labelled vs comparison (buyer-weighted) | LR [95 %] | Controlled: bid count / buyer activity |
|---|---|---|---|---|
| All tenders | [1, ∞), CV yes (gain 0.0063 ± 0.0014) | 10.8 % vs 5.4 % | 1.96 [1.65, 2.38] | 2.55 [2.19, 2.93] / 3.20 [2.93, 3.47] |
| One per case | [1, ∞), CV yes (gain 0.0131 ± 0.0026) | 14.1 % vs 5.4 % | 2.56 [2.01, 3.20] | 1.61 [1.35, 1.91] / 2.27 [1.93, 2.65] |

The strongest new Ukrainian check of this batch, past-only (site-usable), CV well clear of its SE in both scopes, and
it holds within bid-count and buyer-activity strata. Caveats: AMCU often finds rings because the same firms meet
repeatedly, so some of the enrichment is how cases are found (the one-per-case figures limit this); a ring's earlier
tenders count, as they would on the site. CV only (no frozen holdout in this cohort). Site candidate; owner decides.

Repeated co-bidding, holdout-style check (2026-11-15): the range [1, ∞) needs no fitting, so it was rated separately on
case-hash fold 0 (labels by case hash, comparisons by buyer hash, as Korea's frozen holdout) and on folds 1–4.

| Scope | Fold 0: labelled vs comparison, LR [95 %] | Folds 1–4 | Cases with a hit |
|---|---|---|---|
| All tenders | 11.2 % vs 6.8 %, 1.56 [1.05, 2.36] | 2.14 [1.74, 2.66] | 213 of 636 |
| One per case | 17.6 % vs 6.8 %, 2.37 [1.43, 3.73] | 2.74 [2.09, 3.57] | 112 of 604 |

It holds on the held-out fold in both scopes and is spread over many cases, not carried by a few large ones.

### #15 held-out fold and bid-count control (2026-11-15)

From the 1115d row dump, the existing #15 range [3, ∞) (three or more cheaper rejected bids below the highest winner;
CV did not accept it) rated on case-hash fold 0 vs folds 1–4, and observed / expected labelled hits within bid-count
strata (comparison quartiles: 2, 3, ≥ 4 bids; bid count from the rotation step, else #9 offers; 2,207 of 2,527
labelled known), case bootstrap:

| Scope | Fold 0 | Folds 1–4 | Bid-count controlled |
|---|---|---|---|
| All tenders | 2.3 % vs 0.7 %, 2.51 [0.98, 6.14] | 2.03 [1.22, 3.52] | 1.65 [1.20, 2.17] (43 observed / 26.0 expected) |
| One per case | 2.49 [0.37, 6.99] | 2.16 [1.04, 3.91] | 1.78 [0.90, 2.74] (14 / 7.9) |

Same direction on the held-out fold, but its interval reaches 1, and about a third of the effect is bid count (the
check needs at least four bids). #15 stays a research check: rare (≈ 2–3 % of labelled awards), CV not accepted.
