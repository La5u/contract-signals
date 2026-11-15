# Cross-country test matrix

Owner rule (2026-10-24): **every check is tested in every country that has labels and the needed fields**, whatever
country it came from. A check that works in Korea may work in Ukraine and the reverse; one that failed in one country
may work in another. Each country is still tested on its own labels, and one country's result never moves another
country's points ([docs/indicators.md](../../docs/indicators.md)).

Rows are concepts; cells give the country's own ID and its result. Letter IDs are local to each country's plan and
collide across countries (Ukraine's K1–K8 are collusion checks, Korea's K1–K6 Korean-law checks; Ukraine uses R1–R3 for
both size and related-party checks), so always read the ID together with its column.

Legend: **pts** earned points by that country's decision rule · **no** tested, no points · **~** mixed (passes in some
label sets only, or passes but not valid/adopted) · **see** tested, result in the linked file · **·** not tested yet,
data available or likely · **–** no data (field missing; say which when testing).

Label sets: Korea = KFTC bid rigging (collusion), court convictions, Board of Audit findings (separate families,
[korea-labels-plan.md](korea-labels-plan.md)); Ukraine = court convictions and AMCU collusion decisions
([ukraine-candidate-indicators.md](ukraine-candidate-indicators.md), `ukraine-amcu-*`); Romania = Competition Council
bid-rigging decisions; Colombia = convictions ([romania-colombia-results-2026-10-15-audit.md](romania-colombia-results-2026-10-15-audit.md)).
Korea results are the collusion family unless noted ([korea-collusion-results.md](korea-collusion-results.md)).

## Competition and procedure

| Concept | Korea | Ukraine | Romania | Colombia |
|---|---|---|---|---|
| Single offer | B1 no | `ua-single-offer` ~ (1 point after calibration) | no | – (no offers table) |
| Two or three bids | B2 pts; UA-C1 exactly two **pts (15–16, uncontrolled)** | C1 two-bidders no; B2 2–3 bids: AMCU **pts (1.6–1.8)**, convictions ~ (1 one per case, 0 all) [ukraine-round-amend.md](ukraine-round-amend.md) | offers [1, 7.4) CV yes, 1.16 [1.10, 1.25] (no labelled award had ≥ 8 offers; 2 or 3 not separately enriched) (2026-11-15) | – |
| Award close to the reserve / expected price | K6 pts; UA-C9 ≥ 98 % pts (6–7) | C9 small-price-drop no | P03 award / estimate [46.8, 119) CV no, 1.10 (2026-11-15) | P03 award / budget gap: range LR 4.5 but CV no (10 labelled, 7 cases) (2026-11-15) |
| Restricted or invited competition | K5 pts (courts too) | – (no restricted procedure type among competitive tenders) | no: restricted/invited 0.67 [0.43, 0.92] (counter-direction) (2026-11-15) | no: 0.95 [0.53, 1.50] (2026-11-15) |
| Direct / private contract | G2 no; UA-D2 no | D1 no; D2 ≥ UAH 200k pts | no | no |
| Repeated direct awards to one supplier | U2 no | – (needs supplier per tender for the buyer-years) | no | no |
| Better-ranked bidders disqualified | B6 no | C3 ~ | – (bid amounts and disqualifications absent in SEAP exports) | – |
| Short notice or tender period | N6 no | C4 no | notice → award notice days CV no, 1.10 (2026-11-15) | – (no notice or bid-closing timestamps in SECOP I) (2026-11-15) |
| Just below a threshold | K3 no, N7 no | C10 no; R3 ~ (not valid) | amount / buyer-year largest capped-procedure amount: 1.84 but 4 labelled, CV not estimable (2026-11-15) | amount / buyer-year largest minor-procedure amount: CV no (2 labelled) (2026-11-15) |
| Split contracts | K4 no | – (as above) | no: 2 labelled direct awards, CV no (2026-11-15) | CV no (8 labelled, 2 cases) (2026-11-15) |
| Complaint filed | – | C5 no | – (lot-linked complaint outcomes absent in SEAP exports) | – (complaint outcomes absent) (2026-11-15) |
| Late change of tender documents | – | C6 no | – (document-change history absent in SEAP exports) | – (document-change history absent) (2026-11-15) |
| Fast signature after award | Y4 no (value × business type, all and one/case) | C8 no | signature → award-notice days CV no, 1.07 (2026-11-15) | – (no award timestamp; upload time is not award time) (2026-11-15) |
| Only one valid bid among several | UA-C2 **pts (10–13, uncontrolled)** | C2 only-qualified-bidder no | – (bid validity absent in SEAP exports) | – |


## Bids and bidders (collusion screens)

| Concept | Korea | Ukraine (AMCU labels) | Romania | Colombia |
|---|---|---|---|---|
| Low bid dispersion / tight bids | B4 pts (live; ~0 under controls); UA-K5 CV < 3 % no | K5 tight-bids see | – (losing bid amounts absent in SEAP exports) | – |
| Large first gap / close runner-up | B5 pts (stopgap; ≤ 2 controlled) | K6 close-runner-up see | – (losing bid amounts absent in SEAP exports) | – |
| All bids near the expected value | Y2 ~ (0 all; one/case collusion 15.1, audit 9.0 at the low end) | K7 see | – (losing bid amounts absent in SEAP exports) | – |
| Bids just above the lower limit | B3 no | – (Prozorro has no lower award limit) | – (losing bid amounts absent in SEAP exports) | – |
| Exact floor hit | B8 no | – (Prozorro has no lower award limit) | – (losing bid amounts absent in SEAP exports) | – |
| Bids submitted close in time | B7 no (0–2) | K4 close-submission see | – (bid times absent in SEAP exports) | – |
| Winner submits close to deadline | Y3 ~ (audit 2.8 all / 2.9 one/case; published timestamp quality problem; collusion/court 0) | hours before deadline: [49.8, 52.2) 2.65, CV no; one per case 1.24, CV no (2026-11-15) | – (bid times absent in SEAP exports) | – (no offers table) |
| Winner submits last, ties included | Y3 yes/no ~ (0 all; collusion one/case 3.6) | no: 0.91 [0.84, 0.98] (counter-direction) | – (bid times absent in SEAP exports) | – (no offers table) |
| Shared CEO / contact / address / owner | B9 shared CEO no | K1 contact, K2 address see; R1 shared owner ~ (AMCU only) | – (co-bidder IDs and contacts absent in SEAP exports) | – |
| Shared documents | – | K3 see | – | – |
| Empty cover bid | – | K8 see | – | – |
| Rotation of winners | B10 no | #57 co-bidders' wins against the winner at the buyer within ±365 days: [1, 10) CV yes, 1.78 [1.36, 2.35]; one per case 2.26 [1.54, 3.17], CV yes (2026-11-15); past only #57-past: [1, ∞) CV yes, 1.89 [1.32, 2.71]; one per case 2.48 [1.51, 3.84] (36 cases), CV yes — but under the joint-bidding control 0.73 [0.55, 0.93]: carried by repeated co-bidding, not rotation (withdrawn) | – (losing bidder IDs absent in SEAP exports) | – |
| Repeated co-bidding at the buyer | G1 CO-BID no (winner–rival joint bids above chance, ±365 days: CV no, bidder-controlled 1.16; Korean openings have dozens of bidders, so a plain ≥ 1 count is near-universal) | winner and a co-bidder bid together at the buyer in the 365 days before: [1, ∞) CV yes, 1.96 [1.65, 2.38]; one per case 2.56 [2.01, 3.20], CV yes; holds within bid-count and buyer-activity strata (2026-11-15) — **site candidate** | – (no co-bidder IDs) | – |
| Repeated quote pair | B11 no | = #5b exact bidder-price-ratio recurrence: not robust (2.2 [0.8, 4.6], one per case no) | – (losing bids absent in SEAP exports) | – |

## Size, concentration and suppliers

| Concept | Korea | Ukraine | Romania | Colombia |
|---|---|---|---|---|
| Buyer share ≥ 5 % of yearly procurement | G3 pts (size-like) | R1 pts | ~ (passes; not adopted, framework ceilings) | pts |
| Supplier dependence ≥ 25 % | N4 pts | – (census has no supplier; ~19 h fetch) | ~ (passes; not adopted) | no |
| Concentration (one supplier wins most) | G4 pts | `ua-concentration` – (as above) | no | no |
| First-time supplier | N5 no (audit pilot 2–6) | – (as above) | no | no |
| Individual (sole-trader) supplier | UA-C15 no | C15 no | no: 0 labelled individual winners (2026-11-15) | no: 0.55 (counter-direction; most comparisons are personal-service contracts) (2026-11-15) |
| Young winner (registered < 1 year) | Y1 no (continuous business age; registry selection bias) | R3 young-winner no | – (supplier registration date absent in SEAP exports) | – (registration date absent) (2026-11-15) |
| Buyer official owns the winner | – | R2 official-owner no (never fires) | – | – |

## Timing and execution

| Concept | Korea | Ukraine | Romania | Colombia |
|---|---|---|---|---|
| December signature | N1 no | C7 no | no | no |
| Weekend signature | N2 no | no: 0.70 [0.34, 1.22] | no | no |
| Three or more amendments | G5 no (2.6 one per case earlier) | `ua-contract-amendments` **pts**: convictions 4.1 all / 8.3 one per case, AMCU 3.1 / 4.0 (same as the `propose-indicator-points` tables) | – | – |
| Amount increase > 20 % | G6 no; UA-C11 any increase no | C11 price change no; R2 near the 10 % cap no; G6 > 20 % no (0/249 convictions; AMCU 1 %, ≤ 0.2) | – | P06 amendment size: CV no (2026-11-15) |
| Term extension | – (`period` empty in ~97 % of versions) | C12 pts | – | `secop2-term-extension` · |
| Quantity cut | UA-C13 amount cut no | C13 no | – | – |
| Early termination | UA-C14 cut below 90 % no (no termination field; read through amounts) | C14 no | – | planned end vs liquidation: not estimable (too few labelled) (2026-11-15) |
| Published long after the contract | – | – | `late-publication` · | – |

## Round numbers and digits (A, owner idea 2026-10-24; definitions in [untested-checks-plan.md](untested-checks-plan.md))

| Concept | Korea | Ukraine | Romania | Colombia |
|---|---|---|---|---|
| A1 round-percentage increase | no (too rare) | no (0–3 labels; signed → final only); A1b any whole percent ~ (AMCU one per case 1.9, all 0) | – | not estimable (too few labelled additions) (2026-11-15) |
| A2 same step repeated | no (2 tenders) | – (no amount per contract version) | – | – (no amendment list) (2026-11-15) |
| A3/A4 round contract amount | no | no (rarer among labels, ×0.4–1.0) | no (labels not rounder) (2026-11-15) | CV no (2026-11-15) |
| A5/A6 round budget | no (within buyer: ×1.07 cartel, ×0.2–0.5 courts) | no (rarer among labels: ×0.3–0.9) | no (labels not rounder) (2026-11-15) | CV no (2026-11-15) |
| A7 Benford deviation per supplier | no (labelled firms deviate less) | – (needs ≥ 50 amounts per supplier) | CV no (1.17, range only excludes extreme deviations) (2026-11-15) | CV no (2026-11-15) |

## From the owner's investigations and the case reading (2026-11-13; [investigator-patterns-2026-11-13.md](../investigator-patterns-2026-11-13.md))

Numbers are the rows of that file. Ukraine, Romania, Colombia and France filled 2026-11-13 by tools/<country>-pattern-checks.py (results in research/calibration/<country>-pattern-checks-results.md; LR [95 %]; "0 labelled hits" = too little data, not evidence against). Ukraine/Romania/Colombia/France cells: raw measures, one CV-chosen range each (owner 2026-11-13: no fixed cut-offs); "CV yes" = range accepted by cross-validation. Korean cells: same method on all pooled labels (804,491 rows, 2026-11-13 night), holdout (fold 0) confirmation 2026-11-14 in korea-collusion-results.md: only #6 holds. France: all BOAMP award notices 2015–2026 (470,551) joined to DECP by exact keys (reference; buyer + winner SIREN + amount; + date; unique both sides): 25,688 contracts linked but only 12 labelled ones, so the BOAMP-based checks (1, 3a, 8, 9a, 18, 20) stay "too few labelled buyers"; the French admin-court labels rarely reach BOAMP-published awards. "· (fields?)" means the field list still has to be checked before testing.

| Concept | Korea | Ukraine | Romania | Colombia | France |
|---|---|---|---|---|---|
| 1 Failed tender(s), then private/direct contract to a past bidder | K2 no (ground 국가 제27조①/지방 제26조①: 7 of 738 pooled labels, as common as in comparisons); K1 no; "to a past bidder": too few labels (a subset of the 7 labels with the ground; not ratable, 2026-11-15) | – (no field) | – (no field) | – (no field) | too few labelled buyers |
| 2 Estimate raised between failed rounds | change [0, ∞): 1.01, CV no | – (no field) | – | – (no field) | – (no field) |
| 3 Awards ≈ 100 % of estimate, per buyer | winner rate ≥ 92.1 %: 3.07, CV yes, but holdout 1.40 [0.80, 2.16] (≈ existing PRICE-RATIO); buyer prior mean [93.4, 95.3): 2.16, CV no | **award ÷ estimate [0.947, 1.000): 1.36 [1.29, 1.44], CV yes, also one per case 1.31**; buyer exact-ceiling share: one per case 1.70 [1.53, 1.87] (CV yes), all 1.02 | award ÷ estimate [47 %, 119 %): 1.10, CV no | award below estimate [−0.54, −0.0004) pp: 4.5 [2.0, 8.3], CV no (10 labelled); buyer mean gap [0.75, 2.6): 1.39 [1.15, 1.66] | too few labelled buyers |
| 4 Same supplier, same item, dearer without competition (unit price) | no (goods lines 2002–2025, tools/korea-line-checks.py: private-contract unit price ÷ nearest earlier competitive price, own supplier (116 labelled) or any supplier (191): no range accepted, holdout ≈ 1.0) | no values: same supplier needs supplier history (no free source); same-buyer any-supplier variant: 0 of 65 labelled get a price match (2026-11-15) | – (no field) | 0 labelled hits | too few labelled buyers |
| 5a Same % markup on every line / across suppliers | no (spread of line log ratios to the item's yearly median, 220 labelled: not accepted, holdout 0.83; mean log ratio holdout 0.56) | · (0 known) | – | – | – (no field) |
| 5b Cover bids at a fixed % above the winner, repeated | days since pair [210, 331): 1.81 [1.09, 2.63], CV no; ratio gap, repeats ≈ 1.0 | **ratio repeats [2, 13): 4.8 [2.7, 8.9], CV yes**; one per case 2.2 [0.8, 4.6], CV no | – | – | – (no field) |
| 6 Amendment just under a cap or crossing a review rule | **last amendment ≥ 336 days after signing: 3.06 [2.15, 4.15], CV yes; holdout 3.10 [1.29, 6.18]; single-year contracts only 2.08 [1.11, 3.19]; within the top amount quartile 2.12, single-year there 1.57 [0.92, 2.30] (mostly size/duration)**; change [0.26 %, 9.7 %): 1.54, CV no | – (no field) | – | 0 labelled hits | change ≥ −20 %: 1.08, CV no |
| 7a Same pair, direct awards year after year | years [7, 15): 1.32, CV no | counter-direction, negligible: < 2 years 1.14 (one per case 1.06, CV no; full CDB feed index) | years < 1: 1.11, CV no | 0 labelled hits | ≥ 1 year: 1.28, CV no |
| 7b Same-day direct awards just under a threshold | ≈ 1.0, CV no | counter-direction, negligible: < 6 same-day 1.13 (one per case 1.15, CV no; full CDB feed index) | – (no field) | – (no field) | same-day count [2, 3]: 1.98 [1.03, 3.0], CV no |
| 8 "No other supplier" while it wins open tenders elsewhere | competes elsewhere [49, 121) days: 3.08, CV yes, but holdout 0 labelled hits | no values: needs supplier history; no sole-source cause found | – (no field) | 0 labelled hits | too few labelled buyers |
| 9 Recurring service: competition → direct, or bidders 5 → 1 | [10, 168) days after a competitive award: 2.40 [1.52, 3.29], CV no | competition → direct 0 of 289; offers drop [11, 18): 1.2, CV no | drop / days: ≈ 1.0, CV no; transition 0 labelled hits | 0 labelled hits | too few labelled buyers |
| 10 Two lowest bids nearly identical | gap ≥ 0.49 %: 1.44 [1.31, 1.58], CV no | gap [0.004 %, 5.9 %): 1.14 [1.09, 1.19], CV yes; one per case CV no | – | – | – (no field) |
| 11 Persistent cover bidder, then rotation | ~ (G3 COVER no, B10 rotation no, P1 no) | prior cover losses [2, 6): 1.61 [0.89, 2.93], CV no; one per case 2.73 [1.25, 5.39], CV no (absent = 0 since 2026-11-14) | – (no field) | – | – (no field) |
| 12 Repeated single bids + restrictive clauses | ~ (S1–S4, SPEC-AUTHOR/TEMPLATE); clause scan 2026-11-14 (2.28M spec texts, 397 labelled with text): total density ≥ 7/10k CV yes but holdout 1.22 [0.88, 1.56]; single-bid sole-supplier wording 2.8 on 8 holdout labels, CV no → no | – (no field) | – (no field) | – (no field) | – (no field) |
| 13 Supplier far bigger than its record | V1 ~ (court 3.7, audit 1.8, rigging 0), V2 no; N5, Y1 no | age < 7,316 days: 1.08, CV no | – (no field) | – (no field) | age [235, 240] months: 3.9 [0.9, 7.6], CV no |
| 14 Debarred supplier signing or paid | – (debarment list holds only current debarments: 580 from 2022 on) | – (no field) | – (no field) | – (no field) | – (no field) |
| 15 Highest bid wins after cheaper ones disqualified | B6 no | ≥ 3 cheaper bids rejected (highest wins): 2.31 [1.46, 3.77], CV no (after the 2026-11-14 definition fix; the earlier 2.46 was an artefact); 3-bid tenders 1.46, CV yes, per case no | – (no field) | – | – (no field) |
| 16 Awarded quantity above tendered | no (awarded ÷ notice quantity, single-product notices, 470 labelled: not accepted, holdout 0.91 [0.78, 1.03]) | 0 labelled hits | – | – | – (no field) |
| 17 Design contract, then production to same supplier | [2,047, 3,224) days: 2.04 [0.77, 4.0], CV no | too little data (3 of 784) | 0 labelled hits | 0 labelled hits | 0 labelled hits |
| 18 Related subcontractor | – (no national subcontract data; only a few agencies' yearly files) | – (no field) | – (no field) | – | too few labelled buyers |
| 19 Bidders share phone/e-mail/address | [588, 692) days: 1.85 [0.92, 2.99], CV no | **yes: 13.8 [9.7, 21.6]** (= K1/K2) | – (no field) | – | – (no field) |
| 20 Dates in the wrong order | yes/no: 0.04 (0 labelled hits) | 0 labelled hits | 0 labelled hits | – (no field) | too few labelled buyers |
| 21 Upheld complaint on the lot | – (no complaint field; advance-spec objections S3/S4 tested) | 0 labelled hits | – (no field) | – (no field) | – (no field) |
| 22 Missing key fields per buyer | yes/no: 0.80 [0.57, 1.05] | missing share < 25 %: 1.03, CV yes (negligible) | not estimable | 0 labelled hits | [0.110, 0.130): 1.71 [0.95, 2.49], CV no |

## Next tests, by expected value

1. Ukraine: K6 award close to expected price is already C9 (no); test B2-style "2–3 bids" on court labels, the A
   series (expected values set by hand), K5-like restricted procedures if Prozorro has one, N4/N5 supplier checks.
2. Korea: done 2026-10-24 for C1, C2, C9, C11, C13, C15, D2, K5 (`korea-collusion-results.md`); C1/C2 need the
   bidder-count controls; Y1–Y4 tested 2026-11-03 (research only, see the new-indicator section in [Korea results](korea-collusion-results.md)); still open: C12 (needs another period source).
   Ukraine next: Korea's winners B2-style counts are C1 there (no); test K5 restricted procedures, B5 gap, A series.
3. Romania and Colombia: B2/B4/B5/K6 need bids or reserve prices (SEAP offer counts for Romania), the A series.
4. United States: first labels tested 2026-11-15 ([US results](us-pattern-checks-results.md)): DOJ rigging cases, tier B
   restricted to case products (5,781 labelled awards, 11 collusion cases, design folds; 442,518 same office/year/PSC
   comparisons). Single offer 1.34 [1.24, 1.45] on the design folds but 0.34 on the frozen holdout (2 cases); not
   competed / only one source go the other way (0.34 / 0.25); offers, growth, solicitation days: CV not accepted.
   Nothing confirmed: too few cases (40 of 68 DOJ cases do not reach FPDS: subcontractors, foreign firms, pre-2009).

### Investigator patterns: where they stand (2026-11-14, owner decides adoption)

Candidates for the site, strongest first (Korea #6 downgraded 05:05 by the amount control) (nothing changed on the site):
- Ukraine #15 (highest bid wins after cheaper bids are rejected): **no longer a candidate**. Definition bug fixed
  2026-11-14 (absent pattern was unknown, not 0); now ≥ 3 rejected: 2.31 [1.46, 3.77], CV not accepted; inside
  3–5-bid tenders ~1.5, not robust per case. Details in ukraine-pattern-checks-results.md.
- **Korea #6**, last amendment ≥ 343 days after signing (works): holds on the frozen holdout, 3.10 [1.29, 6.18]. Partly
  explained by duration: single-year contracts only 2.08 [1.11, 3.19] (holdout 2.24 [0.63, 5.16]); signed ≥ 3 years
  before the data end 2.81. **Amount control (2026-11-14 05:05): mostly size/duration.** Labelled hits sit almost only
  in the top amount quartile (quartiles 1–3: LR 0.17–1.14); inside the top quartile 2.12 [1.57, 2.75], holdout 2.03
  [1.06, 3.33]; single-year top quartile 1.57 [0.92, 2.30]. At most a weak review-priority signal for large works,
  not a scored check.
- **Ukraine #3**, award ÷ estimate in [0.947, 1.000): 1.36 [1.29, 1.44], CV yes, one per case 1.31. Small; overlaps C9
  (award close to the expected price), which was "no" with a fixed cut-off. Worth re-rating C9 with this range.
- Ukraine #19 is the existing K1/K2.

No site candidate remains from the investigator patterns so far (2026-11-14 05:25); the rest above are at most
review-priority hints. Not candidates: Ukraine #5b (one per case 2.2 [0.8, 4.6], CV no: carried by a few multi-contract cases); Ukraine #10
(1.14, negligible); Korea #3 (holdout 1.40 [0.80, 2.16], ≈ PRICE-RATIO) and #8 (0 holdout hits); Romania, Colombia and
France: label-limited (no range accepted; France reaches 12 labelled BOAMP awards).

Ukraine #7a/#7b: tested through the full CDB feed index (24,911 same-buyer direct awards): counter-direction, LR ≈ 1.1, not candidates; #4/#8: no values, need supplier history (see ukraine-pattern-checks-results.md); Korea #4/#5a/#16
from the goods lines were tested 2026-11-14: nothing (few labelled goods contracts); then a French cartel-label source (Autorité de la
concurrence decisions) to get past the 12 labelled awards.

Pipeline faults checked 2026-11-14: Ukraine bid_id/bidID (0 rejections added); Romania 1 January dates (no change);
Colombia duplicate UIDs (one file per buyer-year; 177 in-file duplicates, the only labelled one is 6 identical copies, so
no label changes); shrunk LR below 1 when neither side has a hit is display-only (signal points are floored at 0);
the France SIRENE link points to data moved to the Drive archive (needed only to rerun france-label-checks.py).
