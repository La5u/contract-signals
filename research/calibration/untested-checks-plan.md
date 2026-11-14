# Untested and new checks across Ukraine, Romania and Colombia — plan (fixed 2026-10-15, before any was computed)

Owner request (2026-10-15): test the checks that carry points but were never measured against labelled cases, and new candidates. Labels, comparisons and method as in the country plans: [Ukraine](ukraine-candidate-indicators-plan.md), [Romania](romania-bid-rigging-plan.md), [Colombia](colombia-convictions-plan.md) (buyer-weighted hit rates first, LR shrunk toward 1 by 10 buyers, buyer-resampled intervals, points = 10 × log2(LR), no proposal below 10 labelled buyers, buyer-half holdout). Research only.

## Existing checks, never measured

| ID | Rule (as scored in the explorer) | Where testable |
| --- | --- | --- |
| U1 repeated single offer | This award is a single offer in a competitive procedure, and the same buyer and supplier have ≥ 3 distinct single-offer procedures in the buyer's data for the award year and the years before and after. | Romania (offer counts in SEAP 2007–2022) |
| U2 repeated award without competition | This award is without competition (Romania: negotiation without prior publication; Colombia: Contratación Directa), and the same buyer and supplier have ≥ 3 distinct such awards in the same window (Colombia: the signing year, the only year downloaded per entity). | Romania, Colombia |

Concentration was measured (Romania RO3, Colombia CO5); direct award was measured in all three.

## New candidates

| ID | Rule | Where testable |
| --- | --- | --- |
| N1 December signature | The contract is signed in December (year-end spending). Already tested for Ukraine as C7. | Romania, Colombia |
| N2 weekend signature | The contract is signed on a Saturday or Sunday. | Ukraine, Romania, Colombia |
| N3 long duration | Declared duration ≥ 36 months (Ukraine `durationMonths`; Colombia `plazo_de_ejec_del_contrato` with its unit). | Ukraine, Colombia |
| N4 supplier dependence | The winner receives ≥ 25 % of the buyer's contract value for that year (value-based, all procedures). | Romania, Colombia |
| N5 first-time supplier | The winner has no contract with this buyer in the three preceding years of data (requires those years to be loaded). | Romania (SEAP from 2007; procedures from 2010 on) |

Expected, stated in advance: U1/U2 and N4 overlap with concentration and with buyer share (R1/RO2/CO4); N2 is rare and mostly reflects data-entry dates; N5 may favour cartels that rotate winners. Results are reported per country; points stay per jurisdiction and nothing changes without the owner.

## Round-number and digit checks (owner idea, added 2026-10-24; first tested in Korea)

Kept here to be tested in other countries and datasets: the owner has seen them work elsewhere, and Korea's prices
mostly come from formal cost calculations (원가계산, design estimates), which may hide the effect there. "A" = amounts.
Rules as implemented in `tools/korea-label-checks.py` (`round_checks`); a new country should first measure where its own
amounts heap (on all records, before looking at labels), as Korea did, and keep the same structure.

| ID | Rule | Data needed |
| --- | --- | --- |
| A1 round-percentage increase | A price increase between consecutive contract versions that is an exact whole percentage of the previous amount (e.g. +5 %, +15 %) and whose ratio new/old is not a fraction with denominator ≤ 9 (those heaps, +50 %, +33.3 %, +11.1 %, are quantity or period changes). Report also all whole-percent increases, and without +10 % where 10 % is a VAT rate. | Amount per amendment (Korea opnstd versions; Ukraine Prozorro contract changes; France DECP modifications; Paraguay DNCP amendments) |
| A2 same step repeated | Two or more increases of the same percentage (to 0.01, at least 1 %) in one contract. | as A1 |
| A3 / A4 round contract amount | The original contract amount has one (A3) or exactly two (A4) significant digits. | Contract amount |
| A5 / A6 round budget | The buyer's budget or estimated value has one (A5) or exactly two (A6) significant digits; tiny placeholder values (Korea: < 1M KRW, e.g. 10) are unknown. Variants worth reporting: multiple of 10M / 100M in local currency, "nice" values (1, 2, 2.5, 3, 5 × 10^k). | Budget / estimated value per notice (Korea asignBdgtAmt; Ukraine `value.amount`; Romania SEAP estimated value; Colombia SECOP II `valor estimado`) |
| A7 Benford deviation per supplier | Mean absolute deviation of the first two digits of a supplier's contract amounts from Benford's law (Nigrini MAD), as a percentile among suppliers with a similar number of contracts (≥ 50). A firm-level check: one amount cannot deviate. Better suited to invented numbers (invoice lines, unit prices, losing bids) than to awarded amounts. | ≥ 50 amounts per supplier |

Korea results (2026-10-24, `korea-collusion-results.md` "Round-number checks"; exploratory scripts `tools/korea-round-budget-test.py` and
`tools/korea-benford-test.py`): no
check earned points. A1/A2 are too rare among KONEPS-linked labels to rate (1–3 tenders). Rigged and convicted
contracts have fewer round amounts than others (≤ 2 significant digits: 6.7 % of 238 amounts printed in court
convictions vs 14.3 % of all contracts). Round budgets compared within the same buyer, year and business type:
cartel 60 cases, 1 digit ×1.07 once two artifact cases are removed (a 28-school robot purchase at exactly 40,000,000
and hospital drug tenders with a 10 KRW placeholder budget); court 10 cases ×0.2–0.5; audit pilot 10 cases ×0–0.8
(×100M ×3.8 on 2 hits). Benford: Korean amounts have too many leading 1s (34.9 % vs 30.1 %) and 9s (5.4 % vs 4.6 %)
from legal limits; labelled firms deviate less than other firms of their size (percentile 0.27 court-linked, 0.32
cartel winners, 0.41 fraud-type debarments, vs 0.50), because competitive bids give natural spreads while small direct
purchases cluster at limits. Next tests: Ukraine (court verdicts linked to Prozorro, expected values set by hand),
then Romania and Colombia; Benford on losing bids per firm.

## Ukraine: round numbers, amendments and bid counts (fixed 2026-10-28, before any was computed)

Owner request (2026-10-28): calibrate Ukraine's untested cells of [the cross-country matrix](cross-country-matrix.md)
while the Korean reruns finish. Offline only: cohort rows, the cached tender and contracting-module records and the
contract-change files already used for the v3.5 points. Tool: `tools/ukraine-round-amend-checks.py`.

Label sets, each as in its existing run: court convictions (`ukraine-verdict-plus-linked`, positives corruption and
fraud, all linked tenders and one tender per case) and AMCU bid rigging upheld in court (`ukraine-amcu-plus-linked`,
positives collusion, all tenders; one per case from `ukraine-amcu-one-per-case`). Competitive procedures and eligible
finality only. Statistics and decision as `tools/propose-indicator-points.py` (`analyse`, `decide`), buyer-half
holdout reported.

| ID | Rule |
| --- | --- |
| A1 round-percentage increase | Final contract amount above the signed amount by an exact whole percentage (≥ 1 %, computed in kopecks), and final/signed is not a fraction with denominator ≤ 9. The contracting record keeps only the current value, so several increases merge into one step. Clear when there is no increase; unknown without a contract record. |
| A1b any whole-percent increase | As A1 without the fraction exclusion. |
| A1c round-percentage increase, not +10 % or +20 % | As A1 without +10 % (the unit-price cap of Law 922-VIII art. 41) and +20 % (VAT rate). |
| A3 / A4 round contract amount | The signed amount (in kopecks) has one (A3) or exactly two (A4) significant digits. |
| A5 / A6 round budget | The expected value of the awarded lot (of the tender when it has no lots) has one (A5) or exactly two (A6) significant digits; below UAH 100 unknown (placeholder). |
| G5 3+ amendments | Three or more active changes in the contracting record (`ua-contract-amendments`). |
| G6 amount increase > 20 % | Final amount ≥ 1.2 × signed amount. |
| B2 two or three bids | 2 or 3 offers on the awarded lot. |

Before the labels are read, the share of A3–A6 among comparison tenders is reported, to see where Ukrainian amounts
heap.

Not testable offline (stated in advance): A2 same step repeated (no amount per contract version); A7 Benford, N4
supplier dependence, N5 first-time supplier, U2 repeated direct awards, split contracts and concentration need every
contract of the buyer with its supplier, and the census of the labelled buyer-years (67,957 listed tenders) carries no
supplier (~19 h of polite fetching to add it); K5 restricted competition has no Ukrainian procedure type among the
competitive cohort tenders; rotation and repeated quote pairs on AMCU labels would be inflated, since cartel cases are
found through the bidder links themselves (HANDOFF open item 12 d).

## Ukraine: Korea's 2026-11-09 merge and bid-count bands, out-of-country check (fixed 2026-11-10, before any was computed)

Owner request (2026-11-10): test the Korean results on another country so they are not an overfit. Ukraine is the
only other labelled country with bid times and amounts (Romania skipped for now; Colombia has no offers table). Seen
before: the Korean results, Ukraine's own K4, K5 and C1 results (2026-10-14), and its B2 two-or-three bids (2026-10-28).
Not seen: any merge or bid-count band in Ukraine. Floor bands F1/F2 have no Ukrainian counterpart (no legal floor).

- **M2 coordinated bids:** K4 close submission (two bids < 10 minutes apart) or K5 tight bids (3+ bids, CV < 3 %), the
  Ukrainian versions of Korea's B7 and B4. Signal if either signals; clear only if both are clear; else unknown.
  Deciding set: tenders with 2+ offers (with fewer, both parts are clear by construction, which would make M2 a
  bid-count check); all tenders reported too.
- **BID-COUNT bands:** offers 1, 3, 4–5, 6–10, 11+ (cohort `offers`; 2 is C1, already rated), each against all
  other counts.
- **Labels and statistics:** AMCU bid rigging (`ukraine-amcu-plus-linked`, all tenders; one per case from
  `ukraine-amcu-one-per-case`) and court convictions (`ukraine-verdict-plus-linked`), competitive procedures,
  eligible finality, as `tools/ukraine-round-amend-checks.py`. `tools/propose-indicator-points.py`: buyer-weighted,
  shrunk LR, buyer resampling, points at the 25th percentile, MIN_BUYERS 10, buyer-half holdout reported. An LR below
  1 is also read at the 75th percentile, to compare with Korea's negative bands.
- **What counts as replication:** same direction as Korea and a 95 % interval excluding 1 in the AMCU set (the larger
  one). Ukraine's points stay Ukraine's; nothing moves either country's site points.

## Korea: frozen 20 % case holdout, and M2 on it (fixed 2026-11-11, before any rate)

Owner 2026-11-11: hold out a fifth of Korean cases for testing indicators. Split: a labelled tender's case id (KFTC
case, court case or Board of Audit finding, as `korea-label-checks.py` sets it), sha256 mod 5; fold 0 is the frozen
holdout, folds 1–4 the working set. Comparisons are not split (they carry no case). `tools/korea-bid-controls.py
--case-folds 5` rates each check on every fold and on folds 1–4.

M2 (B4 or B7) was designed after seeing every Korean case, so fold 0 is not blind for M2: it shows whether the
+3.4 rests on cases spread across the data or on a few. Read on the Nov 9 deciding basis (two bids × value × type ×
period, pooled rigging + court, buyer resampling, 25th percentile, MIN_BUYERS 10). Pass for M2: fold 0's LR above 1
and folds 1–4 not carrying the whole effect (at least 3 of the 5 folds with LR > 1). The one label family M2 never
saw, Board of Audit findings, is rated the same way as a truly unseen check (expected weaker: audit findings are not
bid rigging). From now on, new Korean indicators are designed on folds 1–4 only and confirmed on fold 0.

## Korea: the 10-buyer minimum and the 10-buyer prior, measured (fixed 2026-11-11, before any run)

Owner 2026-11-11: no arbitrary number limits. `tools/korea-case-placebo.py small`: for every check in the two placebo
row files, G = 3, 5, 8, 10, 15, 25, 50 of the real labelled offices drawn at random (500 draws, their labels and cases
kept), hits simulated from each office's comparison rate × true effect (0, +3, +6 points) × a case factor at the
check's real between-case spread; buyer resampling (400), points from the 25th percentile, no buyer minimum; priors
0, 5, 10, 20. Rule: if the share of no-effect label sets given points stays at or under the 25 % target at small G,
the minimum goes. If it rises, the percentile tightens with G by the measured amount instead of a cutoff. The prior is
chosen by the trade-off of false points (effect 0) against kept points (effects +3, +6).

## Korea: empirical-Bayes rating against today's rule (fixed 2026-11-11; an 18-check smoke run was seen before the full run)

Owner 2026-11-11: replace hand-picked numbers (25th percentile, 10-buyer prior, frozen 20 %) with something objective.
`tools/korea-eb-rating.py` on every Korean check's status (`tools/runs/korea-eb-export-1111.sh`, pooled rigging +
court decision set, raw rates). Methods: raw ln LR; today's rule (prior 10 buyers, 25th percentile, floored at 0);
empirical Bayes with a nonparametric prior (NPMLE) and with a normal prior, each with and without negatives. Test:
leave one case out; score = held-out log-likelihood of the case's check outcomes (buyer comparison odds × LR), gain
over LR 1, summed over checks and cases, SE over cases. Decision: the method with the larger held-out gain; a
difference under 2 SE is a tie, and a tie keeps the method with fewer chosen numbers. Remaining fixed choices, all
conventions rather than tuning: Jeffreys ½ in rates, half a buyer at LR 1 for zero-hit checks, the logistic link.
