# South Korea: checks against KONEPS tenders found rigged by the Fair Trade Commission — first results (2026-10-20, preparation run)

Plan and amendments: [korea-labels-plan.md](korea-labels-plan.md). Research only: no score, weight or dataset change without the owner.
Scripts: `tools/extract-korea-kftc-tenders.py` (tender tables read from decision images), `tools/match-korea-kftc-tenders.py`
(links to KONEPS notices), `tools/check-korea-kftc-finality.py` (court outcomes), `tools/korea-label-checks.py` (this table).

**Status: preparation, not a decision.** Decision rule as amended 2026-10-20 (owner: fewer, more lenient safeguards): all linked tenders, points from the LR we are 75 % sure of; see the plan. Collusion family only (court convictions not linked yet).
Finality: law.go.kr publishes 100 court rulings on KFTC bid-rigging
orders, and only 2 of them cite one of the 124 cases with linked tenders (both upheld). The other cases count as "no challenge
found", weight 1.

**Rerun 2026-10-22:** contracts whose original version (ord 0) is not in the data are no longer labels, comparisons or part of any total (their signing year and original amount are an amendment's); 3 linked notices drop out (721 with a contract; two have no original anywhere in the data), and comparisons fall from 432,515 to 409,522 (mostly contracts signed before the scan window, whose in-window changes had been taken for originals). Decision-rule points moved by at most 0.6 (G3 7.6 → 8.2, K5 3.5 → 3.7).
**Bid-level checks, 2026-10-22:** B1-B7 as fixed in the plan ("Bid-level checks"), from the KONEPS bid-opening results (`tools/fetch-korea-bid-results.py bids`, label days plus 24 sampled days per label year, 2010-2026; `tools/korea-bid-features.py`: 5,424 day files, 1,461,145 openings). A contract's B checks are unknown when its notice's opening is not in those days, so they are rated on 294 labelled tenders and 38,809 comparisons (buyer = contracting office). All other rows are unchanged. Under the decision rule B2 two or three bids earns 14.8 points, B5 large first gap 12.1 and B4 low bid dispersion 4.5; B1, B3, B6 and B7 earn none (B1 and B3 are rarer among rigged tenders than among comparisons; a cartel needs at least two bidders, so B1 cannot work on these labels, and G1 single offer stays uncomputed). The demanding-body sensitivity agrees (13.5, 12.0, 4.0). Size does not explain them: size-standardised, rigged values / 1.3, B2 16.2, B5 13.2, B4 4.7 ([korea-buyer-share-size-results.md](korea-buyer-share-size-results.md)); points use the lower, decision-rule values.
**Bid-level rerun and further checks, 2026-10-24:** bid openings now cover every day 2008-07..2019 plus the earlier sampled days (KONEPS API day files and Data Hub exports; `tools/korea-bid-features.py`: 13,192 day files, 3,212,914 openings), so B1-B9 are rated on 612 labelled tenders and 125,417 comparisons (buyer = contracting office). B10 and B11 come from `tools/korea-bid-history.py` (rolling 731-day bid history per opening; complete for openings to 2019, so 380 and 158 labelled tenders have a value). Decision-rule points of B1-B7 shift from the 2026-10-22 run: B2 14.8 → 12.1, B5 12.1 → 11.0, B4 4.5 → 1.0, B7 0 → 2.2 (demanding body: B2 11.4, B5 9.3, B4 0, B7 10.9, a large gap between the modes for B7); the live site still has the 2026-10-22 points (owner decision). The six further checks fixed 2026-10-22 earn no points in either mode: B8 exact floor hit 7 % vs 19 %, B9 shared CEO 1 % vs 6 %, B10 rotation 15 % vs 55 %, B11 repeated quote pair 6 % vs 12 %, N6 short notice period 44 % vs 52 %, N7 just below a threshold 1 % vs 2 %. Rigged tenders have few bidders (59 % have two or three, B2) and B3, B8-B11 fire more often the more bidders an opening has, so the raw rates are confounded by bidder count. Descriptive check, not the decision rule (unweighted, every opening with that number of bidders as comparison; exact count up to 20, then bins of 25): observed / expected hits among rigged tenders are B3 0.51 (65 / 128.6), B8 0.99 (59 / 59.5), B9 1.14 (6 / 5.3), B10 0.85 (128 / 150.3), B11 0.21 (7 / 33.3). So B8 and B9 carry no information once size is controlled (B9's 6 hits cannot separate 1.14 from 1), and B3, B10 and B11 are rarer on rigged tenders even at equal size: a cartel's designated winner bids well above the floor (which K6 already scores) and cover bids are not the repeated close quotes B11 looks for.

**Controls for bidder count, value, type, period and winner size, 2026-10-24 (research only, not the decision rule):** `tools/korea-bid-controls.py` (same labels, weights and comparisons as the decision set; output `~/.cache/contract-signals/korea/bid-controls-{contract,demand}-2026-10-24.{txt,json}`). Each rigged tender is compared with the buyer-weighted comparison rate of its own stratum (bidder count of the opening; value band, rigged amounts divided by 1.3; business type; period 2008-12/2013-16/2017-19/2020+; winner's contract value with every buyer in the three previous years), falling back to a coarser stratum under 30 comparisons or 5 comparison buyers; same shrinkage and 25th-percentile points rule. The uncontrolled column reproduces the decision rule (contracting office: B2 12.1, B5 10.7, B4 1, B7 2.2). Rigged tenders differ in exactly these factors: 2 bids 35 % vs 18 % of comparisons, ≥ 101 bids 0 % vs 9 %, value ≥ 300 M KRW 50 % vs 29 %, winner ≥ 10 bn KRW prior value 43 % vs 28 % (contracting office). Points (contracting office / demanding body):

| Check | Raw | Bidders | Bidders x value x type | + period | + winner size | Value x type x period x winner (no bidders) | Within buyer x bidders x value |
|---|---|---|---|---|---|---|---|
| B2 two or three bids | 12.1 / 11.5 | (by construction 0) | – | – | – | 8.3 / 7.3 | 8.7 / 8.5 |
| B5 large first gap | 10.7 / 9.3 | 1.0 / 0 | 1.9 / 0.9 | 2.0 / 1.1 | 0.9 / 0.4 | 6.1 / 6.0 | 0.7 / 0.4 |
| B4 low bid dispersion | 1.0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| B7 same-minute bids | 2.2 / 10.9 | 0 / 8.8 | 0 / 1.4 | 0 / 1.0 | 0 / 1.0 | 0 / 2.1 | 0 / 0 |
| K6 award >= 95 % of reserve | 11.7 / 10.3 | 9.5 / 9.1 | 6.2 / 5.4 | 5.6 / 4.9 | 5.4 / 5.4 | 5.8 / 4.1 | 9.5 / 8.3 |
| K5 restricted competition | 3.7 / 4.2 | 0 / 0.5 | 0 / 0.1 | 0 / 0.4 | 0 / 0 | 0.9 / 3.5 | 0.6 / 0.8 |
| G3 buyer share >= 5 % | 8.2 / 6.8 | 18.6 / 15.1 | 20.1 / 15.6 | 16.8 / 15.3 | 20.1 / 16.4 | 12.0 / 13.1 | 6.2 / 1.9 |

B1, B3, B6, B8-B11 earn no points under any control in either mode (B8 4.9 / 4.1 in the demanding-body mode under bidders and bidders x value only; gone once business type enters). Reading: B5's points are mostly B2 counted again (few bidders make a large first gap likely); what is left after bidder count is ≤ 2 points. B7's gap between the modes is business type: it vanishes once type is controlled. B2 keeps about 8 points after value, type, period and winner size, and within buyer. K6 loses about half its points to business type and value (works tenders sit near the reserve price more often). G3 rises under cross-buyer strata because which buyers fill a cell changes its rate; within buyer it is 6.2 / 1.9, consistent with the size control of 2026-10-20 (G3 is size-like and was already cut). Bidder count is partly an effect of rigging (cartels deter entry), so controlling the other checks for it is meant to avoid counting B2 twice, not to deny B2. Firm size from the Data Hub field 계약시점기업구분 (winners only): about 95 % of winners are small and medium firms, too little variation to control for; prior contract value is used instead and includes the cartel's own awards.



Labels: 1,218 KFTC bid-rigging decisions → 12,534 tenders read → 6,480 public tenders → 1,087 linked to one KONEPS notice
(416 by winner + amount, 269 by notice number, 249 by amount + buyer, 153 by winner + buyer + name; 109 ambiguous,
5,284 unmatched, mostly buyers outside KONEPS: DAPA, KEPCO, the Korea Expressway Corporation, KORAIL) → 740 notices in 106 cases.

Agency links (2026-10-24, `tools/match-korea-kftc-agencies.py`, research only, not yet in the label checks): the 5,284
unmatched tenders run through the same rules against DAPA contracts (domestic 2003–2026; facility to 2021-12 at the time;
foreign not yet downloaded), LH contracts 2007–2026 and KOGAS bid results 2009–2026. Agency-only limits on winner +
buyer + name: the tender needs its own date, and a known award ≥ 1M KRW must be within 5 % of the record (smaller
awards are unit prices). Result: 225 tenders linked (130 winner + amount, 74 winner + buyer + name, 21 amount + buyer;
DAPA 89, LH 75, KOGAS 61) → 122 agency notices; 33 decisions had no linked tender before; 238 ambiguous, 4,821 still
unmatched. Defence misses: about 40 % have no winner, amount or date read; many winners (military food at unit prices,
unit-run repair purchases) are not in the DAPA contract feed at all. Spot check of 16 links: all the same purchase.
These tenders have no KONEPS bid or contract data, so they can only feed checks computed inside each agency's own
records (K6 from DAPA planned price / KOGAS award rate, G3/N4 within the agency), which needs a plan amendment first.

MAS call-off links (2026-10-24, `tools/match-korea-kftc-mas.py`, research only, not yet in the label checks): the
three decisions on 다수공급자계약 second-stage competitions (14663 GRP pipe and manholes, 15581 PE-coated steel pipe,
14711 hume pipe; 646 tenders) award a shopping-mall delivery request (납품요구), not a contract, so no tender was in
the open-standard contracts. Source: PPS Data Hub report UI-ADOXFA-190R (특정품목 조달 내역, guest CSV export,
`tools/fetch-korea-datahub-items.py`), five goods classes × 2010–2016, 81,005 delivery requests, 1,557 flagged
이단계경쟁제안서제출여부 = Y. A request is its original version (변경차수 00) summed over all its item lines and
classes. Linked only on the award amount (± 0.05 %) plus tender-name similarity ≥ 0.3; 14663 prints awards without VAT
(request = award × 1.1), 15581 with VAT. Result: 572 of 646 linked (14663 230/268, 15581 206/230, 14711 136/148),
66 ambiguous, 8 unmatched; 572 distinct requests (none claimed twice), 204 demanding bodies, 2011–2016. Every decision
winner maps to exactly one business number, including renamed firms (한국화이바 = 스페이스프로, 서울강관 = 에스엘,
신이피엔씨 = 제우피엔씨) and the masked A사/B사. Name similarity alone was rejected: sister projects differ by one
character (군산/온산 처리구역). These are framework call-offs among a closed set of MAS suppliers: the bid-level
checks (B1–B11) and K5/K6 do not apply as defined for open tenders, so they need their own comparison set (other
second-stage requests of the same classes) before any rate is computed.

Debarment links (2026-10-24, `tools/match-korea-debarments.py`, research only): the current-sanctions snapshot
(580 rows from 2022-09) has 124 fraud-type sanction decisions on 121 firms, classed by legal ground: bad performance
36, forgery 40, collusion 29, fraud 13, bribery 6 (non-performance, refusal to sign, subcontracting and paperwork
grounds left out). A debarment does not name its contract, so candidates are the firm's contracts (business number)
with the sanctioning institution or its own sub-units (code, or a name starting with the institution's; a
province or metropolitan city does not cover its cities, counties and districts; 조달청 = any PPS office), signed in
the five years before the notice. 14 decisions leave exactly one contract (e.g. 코오롱생명과학 응집제 2022, collusion),
68 a firm-buyer pair with 2–113 contracts (1,071 contracts, 154 buyers in all), 17 only contracts with other buyers,
25 none in the data. Pairs by family: bad performance 28, collusion 21, forgery 21, fraud 7, bribery 5. The label
unit is the firm-buyer pair (or the single contract); firm-level labels would mostly mark the firm, not how a
contract was won, so collusion and bribery pairs are the ones closest to the checks.

## Buyer = contracting office (plan)

    740 linked notices in 106 cases; 721 with a contract in the data; 228 buyer-years (buyer_code); 432671 contracts
    finality: {'none': 699, 'upheld': 22} 

### weighted, one per case, all contracts (decision basis until 2026-10-20): 102 labelled (50 buyers), 409522 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 14% (8/102, 50 buyers) | 65% (180399/409522, 133 buyers) | 0.35 [0.23, 0.48] | 0.395 / 0.497 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 32% (18/102, 50 buyers) | 19% (514/409522, 133 buyers) | 1.551 [1.00, 2.37] | 1.43 / 1.488 | 6.3 [0.0, 12.4] | 4.2 points |
| G4 concentration | 15% (8/92, 41 buyers) | 16% (12570/409134, 105 buyers) | 0.949 [0.51, 1.47] | 0.966 / 0.909 | 0.0 [0.0, 5.5] | no points |
| G5 3+ changes | 7% (4/84, 41 buyers) | 3% (16401/385595, 133 buyers) | 1.861 [0.35, 3.91] | 1.589 / 1.598 | 9.0 [0.0, 19.7] | 2.6 points |
| G6 amount increase > 20 % | 7% (4/84, 41 buyers) | 3% (26557/385587, 133 buyers) | 1.621 [0.33, 3.28] | 0.507 / 2.304 | 7.0 [0.0, 17.2] | 0.6 points |
| N1 December signature | 12% (17/102, 50 buyers) | 10% (48275/409522, 133 buyers) | 1.204 [0.52, 1.97] | 1.402 / 0.836 | 2.7 [0.0, 9.7] | no points |
| N2 weekend signature | 1% (1/102, 50 buyers) | 1% (2460/409522, 133 buyers) | 0.948 [0.15, 3.22] | 0.27 / 1.467 | 0.0 [0.0, 16.9] | no points |
| N4 supplier dependence >= 25 % | 21% (12/102, 50 buyers) | 22% (4873/409522, 133 buyers) | 0.969 [0.59, 1.47] | 1.052 / 0.867 | 0.0 [0.0, 5.5] | no points |
| N5 first-time supplier | 38% (16/58, 31 buyers) | 49% (82443/296398, 97 buyers) | 0.818 [0.58, 1.08] | 0.927 / 0.752 | 0.0 [0.0, 1.2] | no points |
| U2 repeated private contract | 6% (3/102, 50 buyers) | 29% (96289/409522, 133 buyers) | 0.339 [0.17, 0.55] | 0.359 / 0.522 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/102, 50 buyers) | 0% (2167/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/102, 50 buyers) | 2% (18626/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/102, 50 buyers) | 0% (348/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 2% (1/102, 50 buyers) | 1% (2242/409522, 133 buyers) | 1.205 [0.15, 3.60] | 0.27 / 1.978 | 2.7 [0.0, 18.5] | no points |
| K5 restricted competition | 45% (45/102, 50 buyers) | 26% (137859/409522, 133 buyers) | 1.615 [1.17, 2.10] | 1.411 / 1.633 | 6.9 [2.3, 10.7] | 5.5 points |
| K6 award >= 95 % of reserve | 64% (49/73, 33 buyers) | 26% (175613/309409, 129 buyers) | 2.072 [1.57, 2.62] | 1.867 / 1.85 | 10.5 [6.5, 13.9] | 9.2 points |
| B1 single bid | 5% (2/73, 38 buyers) | 5% (39761/125417, 119 buyers) | 1.012 [0.19, 2.35] | 0.849 / 1.127 | 0.2 [0.0, 12.3] | no points |
| B2 two or three bids | 60% (52/73, 38 buyers) | 22% (34159/125417, 119 buyers) | 2.326 [1.76, 3.00] | 2.032 / 2.146 | 12.2 [8.1, 15.9] | 10.9 points |
| B3 just above the lower limit | 17% (15/71, 37 buyers) | 42% (30668/125027, 119 buyers) | 0.54 [0.33, 0.77] | 0.629 / 0.613 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 12% (3/20, 16 buyers) | 10% (5337/50613, 112 buyers) | 1.067 [0.43, 2.01] | 1.47 / 0.704 | 0.9 [0.0, 10.1] | no points |
| B5 large first gap | 38% (6/20, 16 buyers) | 10% (6151/50613, 112 buyers) | 2.654 [1.17, 4.50] | 2.219 / 2.061 | 14.1 [2.3, 21.7] | 10.7 points |
| B6 better bids disqualified | 0% (0/71, 37 buyers) | 2% (2216/124868, 119 buyers) | 0.213 [0.17, 0.27] | 0.333 / 0.37 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 9% (10/73, 38 buyers) | 4% (6135/125417, 119 buyers) | 1.861 [0.46, 3.75] | 1.019 / 2.24 | 9.0 [0.0, 19.1] | 3.5 points |
| B8 exact floor hit | 17% (15/71, 37 buyers) | 19% (23131/125027, 119 buyers) | 0.912 [0.47, 1.40] | 0.999 / 0.854 | 0.0 [0.0, 4.8] | no points |
| B9 shared CEO | 0% (1/72, 38 buyers) | 6% (2942/68379, 118 buyers) | 0.223 [0.18, 0.28] | 0.323 / 0.391 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 17% (6/43, 26 buyers) | 55% (12645/63441, 99 buyers) | 0.495 [0.33, 0.71] | 0.594 / 0.616 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 8% (1/24, 13 buyers) | 12% (2463/49810, 97 buyers) | 0.792 [0.37, 1.67] | 0.972 / 0.667 | 0.0 [0.0, 7.4] | no points |
| N6 short notice period | 40% (16/68, 34 buyers) | 52% (73229/281552, 127 buyers) | 0.811 [0.58, 1.04] | 0.794 / 0.912 | 0.0 [0.0, 0.5] | no points |
| N7 just below a threshold | 3% (2/75, 39 buyers) | 2% (6669/283202, 127 buyers) | 1.313 [0.19, 3.89] | 0.323 / 1.843 | 3.9 [0.0, 19.6] | no points |

### weighted, all linked tenders, all contracts (decision rule, amendment 2026-10-20): 721 labelled (139 buyers), 409522 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 29% (102/721, 139 buyers) | 65% (180399/409522, 133 buyers) | 0.483 [0.39, 0.58] | 0.463 / 0.581 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 38% (84/721, 139 buyers) | 19% (514/409522, 133 buyers) | 1.901 [1.55, 2.43] | 2.036 / 1.6 | 9.3 [6.3, 12.8] | 8.2 points |
| G4 concentration | 32% (66/659, 99 buyers) | 16% (12570/409134, 105 buyers) | 1.854 [1.47, 2.41] | 1.721 / 1.796 | 8.9 [5.6, 12.7] | 7.7 points |
| G5 3+ changes | 3% (21/679, 130 buyers) | 3% (16401/385595, 133 buyers) | 0.865 [0.20, 1.72] | 0.631 / 0.954 | 0.0 [0.0, 7.8] | no points |
| G6 amount increase > 20 % | 2% (21/679, 130 buyers) | 3% (26557/385587, 133 buyers) | 0.674 [0.21, 1.38] | 0.581 / 0.721 | 0.0 [0.0, 4.6] | no points |
| N1 December signature | 9% (80/721, 139 buyers) | 10% (48275/409522, 133 buyers) | 0.899 [0.53, 1.32] | 1.055 / 0.655 | 0.0 [0.0, 4.0] | no points |
| N2 weekend signature | 0% (7/721, 139 buyers) | 1% (2460/409522, 133 buyers) | 0.205 [0.07, 0.59] | 0.116 / 0.369 | 0.0 [0.0, 0.0] | no points |
| N4 supplier dependence >= 25 % | 35% (85/721, 139 buyers) | 22% (4873/409522, 133 buyers) | 1.563 [1.34, 1.87] | 1.642 / 1.356 | 6.4 [4.2, 9.0] | 5.6 points |
| N5 first-time supplier | 48% (141/550, 101 buyers) | 49% (82443/296398, 97 buyers) | 0.965 [0.84, 1.09] | 1.024 / 0.881 | 0.0 [0.0, 1.3] | no points |
| U2 repeated private contract | 15% (60/721, 139 buyers) | 29% (96289/409522, 133 buyers) | 0.558 [0.40, 0.70] | 0.544 / 0.633 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/721, 139 buyers) | 0% (2167/409522, 133 buyers) | 0.067 [0.07, 0.07] | 0.116 / 0.137 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (7/721, 139 buyers) | 2% (18626/409522, 133 buyers) | 0.286 [0.07, 0.71] | 0.415 / 0.143 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/721, 139 buyers) | 0% (348/409522, 133 buyers) | 0.067 [0.07, 0.07] | 0.116 / 0.137 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 1% (1/721, 139 buyers) | 1% (2242/409522, 133 buyers) | 0.485 [0.07, 1.50] | 0.116 / 0.894 | 0.0 [0.0, 5.8] | no points |
| K5 restricted competition | 37% (279/721, 139 buyers) | 26% (137859/409522, 133 buyers) | 1.391 [1.14, 1.70] | 1.394 / 1.32 | 4.8 [1.8, 7.6] | 3.7 points |
| K6 award >= 95 % of reserve | 67% (391/641, 119 buyers) | 26% (175613/309409, 129 buyers) | 2.389 [1.98, 2.90] | 2.195 / 2.371 | 12.6 [9.9, 15.3] | 11.6 points |
| B1 single bid | 1% (11/612, 122 buyers) | 5% (39761/125417, 119 buyers) | 0.333 [0.09, 0.73] | 0.427 / 0.264 | 0.0 [0.0, 0.0] | no points |
| B2 two or three bids | 59% (270/612, 122 buyers) | 22% (34159/125417, 119 buyers) | 2.476 [2.03, 3.07] | 2.197 / 2.565 | 13.1 [10.2, 16.2] | 12.1 points |
| B3 just above the lower limit | 7% (50/607, 122 buyers) | 42% (30668/125027, 119 buyers) | 0.236 [0.15, 0.34] | 0.31 / 0.271 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 14% (37/242, 55 buyers) | 10% (5337/50613, 112 buyers) | 1.32 [0.67, 2.16] | 1.764 / 0.816 | 4.0 [0.0, 11.1] | 1 points |
| B5 large first gap | 28% (55/242, 55 buyers) | 10% (6151/50613, 112 buyers) | 2.467 [1.48, 3.64] | 1.795 / 2.634 | 13.0 [5.7, 18.6] | 11 points |
| B6 better bids disqualified | 0% (1/607, 122 buyers) | 2% (2216/124868, 119 buyers) | 0.113 [0.07, 0.16] | 0.13 / 0.21 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 6% (52/612, 122 buyers) | 4% (6135/125417, 119 buyers) | 1.454 [0.74, 2.43] | 1.302 / 1.342 | 5.4 [0.0, 12.8] | 2.2 points |
| B8 exact floor hit | 7% (44/607, 122 buyers) | 19% (23131/125027, 119 buyers) | 0.4 [0.23, 0.61] | 0.498 / 0.387 | 0.0 [0.0, 0.0] | no points |
| B9 shared CEO | 0% (6/604, 122 buyers) | 6% (2942/68379, 118 buyers) | 0.105 [0.07, 0.17] | 0.185 / 0.157 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 15% (128/380, 86 buyers) | 55% (12645/63441, 99 buyers) | 0.342 [0.23, 0.47] | 0.377 / 0.43 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 6% (7/158, 28 buyers) | 12% (2463/49810, 97 buyers) | 0.635 [0.31, 1.14] | 0.598 / 0.816 | 0.0 [0.0, 1.9] | no points |
| N6 short notice period | 44% (121/613, 123 buyers) | 52% (73229/281552, 127 buyers) | 0.85 [0.71, 0.99] | 0.723 / 1.012 | 0.0 [0.0, 0.0] | no points |
| N7 just below a threshold | 1% (13/624, 125 buyers) | 2% (6669/283202, 127 buyers) | 0.631 [0.12, 1.62] | 0.128 / 1.009 | 0.0 [0.0, 7.0] | no points |

### weighted, one per case, competitive tenders with a notice: 79 labelled (39 buyers), 175433 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 26% (12/79, 39 buyers) | 17% (307/175433, 116 buyers) | 1.4 [0.76, 2.23] | 1.236 / 1.443 | 4.9 [0.0, 11.6] | 2 points |
| G4 concentration | 16% (7/72, 33 buyers) | 16% (4049/175297, 102 buyers) | 0.981 [0.46, 1.58] | 1.103 / 0.769 | 0.0 [0.0, 6.6] | no points |
| G5 3+ changes | 6% (3/68, 35 buyers) | 8% (11679/160898, 116 buyers) | 0.816 [0.24, 1.66] | 0.909 / 0.777 | 0.0 [0.0, 7.3] | no points |
| G6 amount increase > 20 % | 5% (3/68, 35 buyers) | 6% (17005/160893, 116 buyers) | 0.835 [0.24, 1.82] | 0.475 / 1.181 | 0.0 [0.0, 8.7] | no points |
| N1 December signature | 14% (14/79, 39 buyers) | 11% (20551/175433, 116 buyers) | 1.171 [0.54, 1.90] | 1.265 / 0.944 | 2.3 [0.0, 9.3] | no points |
| N2 weekend signature | 1% (2/79, 39 buyers) | 0% (1242/175433, 116 buyers) | 1.836 [0.20, 5.50] | 0.312 / 2.112 | 8.8 [0.0, 24.6] | no points |
| N4 supplier dependence >= 25 % | 17% (8/79, 39 buyers) | 18% (1603/175433, 116 buyers) | 0.913 [0.48, 1.49] | 0.967 / 0.833 | 0.0 [0.0, 5.7] | no points |
| N5 first-time supplier | 28% (12/58, 27 buyers) | 50% (51986/168881, 80 buyers) | 0.686 [0.47, 0.92] | 0.82 / 0.648 | 0.0 [0.0, 0.0] | no points |
| U2 repeated private contract | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 0% (0/79, 39 buyers) | 0% (0/175433, 116 buyers) | 0.204 [0.17, 0.26] | 0.312 / 0.37 | 0.0 [0.0, 0.0] | no points |
| K5 restricted competition | 54% (37/79, 39 buyers) | 82% (111778/175433, 116 buyers) | 0.723 [0.58, 0.85] | 0.731 / 0.821 | 0.0 [0.0, 0.0] | no points |
| K6 award >= 95 % of reserve | 65% (41/60, 30 buyers) | 19% (30996/105033, 116 buyers) | 2.755 [2.01, 3.67] | 2.313 / 2.455 | 14.6 [10.1, 18.8] | 13.1 points |
| B1 single bid | 5% (2/77, 38 buyers) | 1% (2545/70392, 110 buyers) | 3.584 [0.20, 6.87] | 2.194 / 2.65 | 18.4 [0.0, 27.8] | 10.9 points |
| B2 two or three bids | 62% (54/77, 38 buyers) | 22% (28737/70392, 110 buyers) | 2.353 [1.80, 3.00] | 2.221 / 1.922 | 12.3 [8.5, 15.8] | 11 points |
| B3 just above the lower limit | 20% (16/75, 37 buyers) | 46% (23894/70075, 110 buyers) | 0.556 [0.37, 0.79] | 0.58 / 0.696 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 10% (3/23, 17 buyers) | 8% (4053/38901, 105 buyers) | 1.155 [0.40, 2.26] | 1.515 / 0.679 | 2.1 [0.0, 11.8] | no points |
| B5 large first gap | 37% (7/23, 17 buyers) | 9% (4928/38901, 105 buyers) | 2.959 [1.27, 5.01] | 2.543 / 2.171 | 15.6 [3.5, 23.3] | 12 points |
| B6 better bids disqualified | 0% (0/75, 37 buyers) | 2% (2209/69982, 110 buyers) | 0.213 [0.17, 0.27] | 0.323 / 0.385 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 10% (11/77, 38 buyers) | 4% (5093/70392, 110 buyers) | 1.923 [0.68, 3.67] | 0.892 / 2.662 | 9.4 [0.0, 18.7] | 4.7 points |
| B8 exact floor hit | 20% (16/75, 37 buyers) | 26% (20173/70075, 110 buyers) | 0.827 [0.48, 1.25] | 0.808 / 0.908 | 0.0 [0.0, 3.2] | no points |
| B9 shared CEO | 0% (1/76, 38 buyers) | 11% (2467/38627, 107 buyers) | 0.215 [0.18, 0.27] | 0.312 / 0.395 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 16% (6/46, 27 buyers) | 53% (8711/36565, 96 buyers) | 0.491 [0.32, 0.70] | 0.574 / 0.625 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 7% (1/25, 14 buyers) | 11% (1804/25451, 93 buyers) | 0.787 [0.36, 1.73] | 0.957 / 0.625 | 0.0 [0.0, 7.9] | no points |
| N6 short notice period | 38% (16/72, 35 buyers) | 35% (7860/173929, 116 buyers) | 1.071 [0.75, 1.41] | 1.111 / 1.008 | 1.0 [0.0, 5.0] | no points |
| N7 just below a threshold | 3% (2/79, 39 buyers) | 2% (4412/175036, 116 buyers) | 0.926 [0.19, 2.59] | 0.312 / 1.338 | 0.0 [0.0, 13.7] | no points |

### unweighted (court outcome ignored), one per case, all contracts: 102 labelled (50 buyers), 409522 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 14% (8/102, 50 buyers) | 65% (180399/409522, 133 buyers) | 0.35 [0.23, 0.48] | 0.395 / 0.497 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 32% (18/102, 50 buyers) | 19% (514/409522, 133 buyers) | 1.551 [1.00, 2.37] | 1.43 / 1.488 | 6.3 [0.0, 12.4] | 4.2 points |
| G4 concentration | 15% (8/92, 41 buyers) | 16% (12570/409134, 105 buyers) | 0.949 [0.51, 1.47] | 0.966 / 0.909 | 0.0 [0.0, 5.5] | no points |
| G5 3+ changes | 7% (4/84, 41 buyers) | 3% (16401/385595, 133 buyers) | 1.861 [0.35, 3.91] | 1.589 / 1.598 | 9.0 [0.0, 19.7] | 2.6 points |
| G6 amount increase > 20 % | 7% (4/84, 41 buyers) | 3% (26557/385587, 133 buyers) | 1.621 [0.33, 3.28] | 0.507 / 2.304 | 7.0 [0.0, 17.2] | 0.6 points |
| N1 December signature | 12% (17/102, 50 buyers) | 10% (48275/409522, 133 buyers) | 1.204 [0.52, 1.97] | 1.402 / 0.836 | 2.7 [0.0, 9.7] | no points |
| N2 weekend signature | 1% (1/102, 50 buyers) | 1% (2460/409522, 133 buyers) | 0.948 [0.15, 3.22] | 0.27 / 1.467 | 0.0 [0.0, 16.9] | no points |
| N4 supplier dependence >= 25 % | 21% (12/102, 50 buyers) | 22% (4873/409522, 133 buyers) | 0.969 [0.59, 1.47] | 1.052 / 0.867 | 0.0 [0.0, 5.5] | no points |
| N5 first-time supplier | 38% (16/58, 31 buyers) | 49% (82443/296398, 97 buyers) | 0.818 [0.58, 1.08] | 0.927 / 0.752 | 0.0 [0.0, 1.2] | no points |
| U2 repeated private contract | 6% (3/102, 50 buyers) | 29% (96289/409522, 133 buyers) | 0.339 [0.17, 0.55] | 0.359 / 0.522 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/102, 50 buyers) | 0% (2167/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/102, 50 buyers) | 2% (18626/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/102, 50 buyers) | 0% (348/409522, 133 buyers) | 0.167 [0.14, 0.20] | 0.27 / 0.303 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 2% (1/102, 50 buyers) | 1% (2242/409522, 133 buyers) | 1.205 [0.15, 3.60] | 0.27 / 1.978 | 2.7 [0.0, 18.5] | no points |
| K5 restricted competition | 45% (45/102, 50 buyers) | 26% (137859/409522, 133 buyers) | 1.615 [1.17, 2.10] | 1.411 / 1.633 | 6.9 [2.3, 10.7] | 5.5 points |
| K6 award >= 95 % of reserve | 64% (49/73, 33 buyers) | 26% (175613/309409, 129 buyers) | 2.072 [1.57, 2.62] | 1.867 / 1.85 | 10.5 [6.5, 13.9] | 9.2 points |
| B1 single bid | 5% (2/73, 38 buyers) | 5% (39761/125417, 119 buyers) | 1.012 [0.19, 2.35] | 0.849 / 1.127 | 0.2 [0.0, 12.3] | no points |
| B2 two or three bids | 60% (52/73, 38 buyers) | 22% (34159/125417, 119 buyers) | 2.326 [1.76, 3.00] | 2.032 / 2.146 | 12.2 [8.1, 15.9] | 10.9 points |
| B3 just above the lower limit | 17% (15/71, 37 buyers) | 42% (30668/125027, 119 buyers) | 0.54 [0.33, 0.77] | 0.629 / 0.613 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 12% (3/20, 16 buyers) | 10% (5337/50613, 112 buyers) | 1.067 [0.43, 2.01] | 1.47 / 0.704 | 0.9 [0.0, 10.1] | no points |
| B5 large first gap | 38% (6/20, 16 buyers) | 10% (6151/50613, 112 buyers) | 2.654 [1.17, 4.50] | 2.219 / 2.061 | 14.1 [2.3, 21.7] | 10.7 points |
| B6 better bids disqualified | 0% (0/71, 37 buyers) | 2% (2216/124868, 119 buyers) | 0.213 [0.17, 0.27] | 0.333 / 0.37 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 9% (10/73, 38 buyers) | 4% (6135/125417, 119 buyers) | 1.861 [0.46, 3.75] | 1.019 / 2.24 | 9.0 [0.0, 19.1] | 3.5 points |
| B8 exact floor hit | 17% (15/71, 37 buyers) | 19% (23131/125027, 119 buyers) | 0.912 [0.47, 1.40] | 0.999 / 0.854 | 0.0 [0.0, 4.8] | no points |
| B9 shared CEO | 0% (1/72, 38 buyers) | 6% (2942/68379, 118 buyers) | 0.223 [0.18, 0.28] | 0.323 / 0.391 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 17% (6/43, 26 buyers) | 55% (12645/63441, 99 buyers) | 0.495 [0.33, 0.71] | 0.594 / 0.616 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 8% (1/24, 13 buyers) | 12% (2463/49810, 97 buyers) | 0.792 [0.37, 1.67] | 0.972 / 0.667 | 0.0 [0.0, 7.4] | no points |
| N6 short notice period | 40% (16/68, 34 buyers) | 52% (73229/281552, 127 buyers) | 0.811 [0.58, 1.04] | 0.794 / 0.912 | 0.0 [0.0, 0.5] | no points |
| N7 just below a threshold | 3% (2/75, 39 buyers) | 2% (6669/283202, 127 buyers) | 1.313 [0.19, 3.89] | 0.323 / 1.843 | 3.9 [0.0, 19.6] | no points |

## Buyer = demanding body (sensitivity)

    740 linked notices in 106 cases; 738 with a contract in the data; 416 buyer-years (demand_code); 207486 contracts
    finality: {'none': 716, 'upheld': 22} 

### weighted, one per case, all contracts (decision basis until 2026-10-20): 104 labelled (76 buyers), 204999 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 9% (8/104, 76 buyers) | 63% (113995/204999, 269 buyers) | 0.248 [0.16, 0.34] | 0.268 / 0.406 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 32% (28/104, 76 buyers) | 15% (1122/204999, 269 buyers) | 1.921 [1.32, 2.61] | 2.152 / 1.369 | 9.4 [4.0, 13.9] | 7.5 points |
| G4 concentration | 10% (8/90, 63 buyers) | 14% (21456/204161, 230 buyers) | 0.763 [0.35, 1.21] | 0.831 / 0.734 | 0.0 [0.0, 2.8] | no points |
| G5 3+ changes | 4% (4/85, 68 buyers) | 3% (15527/196856, 269 buyers) | 1.302 [0.22, 2.81] | 0.976 / 1.46 | 3.8 [0.0, 14.9] | no points |
| G6 amount increase > 20 % | 2% (4/85, 68 buyers) | 3% (22183/196848, 269 buyers) | 0.812 [0.13, 1.87] | 0.2 / 1.39 | 0.0 [0.0, 9.0] | no points |
| N1 December signature | 18% (18/104, 76 buyers) | 12% (23703/204999, 269 buyers) | 1.469 [0.88, 2.13] | 1.941 / 0.72 | 5.6 [0.0, 10.9] | 3.2 points |
| N2 weekend signature | 1% (1/104, 76 buyers) | 1% (1467/204999, 269 buyers) | 1.671 [0.10, 5.29] | 2.025 / 0.244 | 7.4 [0.0, 24.0] | no points |
| N4 supplier dependence >= 25 % | 16% (14/104, 76 buyers) | 15% (5596/204999, 269 buyers) | 0.996 [0.57, 1.53] | 1.237 / 0.714 | 0.0 [0.0, 6.1] | no points |
| N5 first-time supplier | 47% (25/54, 45 buyers) | 49% (46580/151144, 189 buyers) | 0.97 [0.74, 1.21] | 0.992 / 0.943 | 0.0 [0.0, 2.8] | no points |
| U2 repeated private contract | 4% (3/104, 76 buyers) | 26% (57451/204999, 269 buyers) | 0.252 [0.12, 0.42] | 0.251 / 0.436 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/104, 76 buyers) | 0% (36/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/104, 76 buyers) | 2% (3024/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/104, 76 buyers) | 0% (477/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 1% (1/104, 76 buyers) | 1% (3638/204999, 269 buyers) | 0.981 [0.10, 3.02] | 0.182 / 2.066 | 0.0 [0.0, 15.9] | no points |
| K5 restricted competition | 46% (45/104, 76 buyers) | 26% (54321/204999, 269 buyers) | 1.654 [1.27, 2.06] | 1.777 / 1.346 | 7.3 [3.4, 10.4] | 6.1 points |
| K6 award >= 95 % of reserve | 67% (48/72, 57 buyers) | 30% (35356/107181, 264 buyers) | 2.046 [1.69, 2.45] | 2.147 / 1.641 | 10.3 [7.6, 12.9] | 9.4 points |
| B1 single bid | 4% (2/75, 56 buyers) | 8% (5400/41291, 249 buyers) | 0.528 [0.14, 1.11] | 0.507 / 0.686 | 0.0 [0.0, 1.5] | no points |
| B2 two or three bids | 70% (53/75, 56 buyers) | 24% (7070/41291, 249 buyers) | 2.596 [2.15, 3.05] | 2.33 / 2.443 | 13.8 [11.0, 16.1] | 12.8 points |
| B3 just above the lower limit | 21% (18/73, 54 buyers) | 42% (16562/40719, 248 buyers) | 0.575 [0.38, 0.79] | 0.566 / 0.72 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 15% (3/19, 16 buyers) | 10% (2645/27398, 233 buyers) | 1.261 [0.43, 2.40] | 1.472 / 0.86 | 3.3 [0.0, 12.7] | no points |
| B5 large first gap | 38% (6/19, 16 buyers) | 10% (2554/27398, 233 buyers) | 2.634 [1.19, 4.16] | 2.021 / 2.362 | 14.0 [2.5, 20.6] | 10.5 points |
| B6 better bids disqualified | 0% (0/73, 54 buyers) | 2% (939/40708, 248 buyers) | 0.156 [0.13, 0.20] | 0.238 / 0.312 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 15% (13/75, 56 buyers) | 6% (1703/41291, 249 buyers) | 2.325 [1.20, 3.69] | 1.81 / 2.45 | 12.2 [2.6, 18.8] | 9.1 points |
| B8 exact floor hit | 21% (18/73, 54 buyers) | 23% (7984/40719, 248 buyers) | 0.937 [0.56, 1.35] | 0.863 / 1.046 | 0.0 [0.0, 4.3] | no points |
| B9 shared CEO | 2% (1/74, 55 buyers) | 7% (2219/25327, 245 buyers) | 0.357 [0.14, 0.86] | 0.538 / 0.303 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 12% (6/47, 35 buyers) | 50% (14804/25003, 211 buyers) | 0.415 [0.26, 0.60] | 0.518 / 0.525 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 5% (1/28, 19 buyers) | 10% (1798/19488, 205 buyers) | 0.672 [0.29, 1.43] | 0.959 / 0.556 | 0.0 [0.0, 5.2] | no points |
| N6 short notice period | 25% (16/70, 54 buyers) | 46% (46298/125722, 259 buyers) | 0.607 [0.41, 0.80] | 0.6 / 0.738 | 0.0 [0.0, 0.0] | no points |
| N7 just below a threshold | 4% (2/77, 56 buyers) | 2% (2728/128099, 259 buyers) | 1.667 [0.14, 3.99] | 0.233 / 2.945 | 7.4 [0.0, 20.0] | no points |

### weighted, all linked tenders, all contracts (decision rule, amendment 2026-10-20): 738 labelled (275 buyers), 204999 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 26% (105/738, 275 buyers) | 63% (113995/204999, 269 buyers) | 0.431 [0.35, 0.51] | 0.436 / 0.469 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 27% (146/738, 275 buyers) | 15% (1122/204999, 269 buyers) | 1.722 [1.42, 2.08] | 1.956 / 1.37 | 7.8 [5.0, 10.6] | 6.9 points |
| G4 concentration | 12% (63/645, 214 buyers) | 14% (21456/204161, 230 buyers) | 0.904 [0.65, 1.16] | 1.0 / 0.789 | 0.0 [0.0, 2.1] | no points |
| G5 3+ changes | 2% (21/695, 267 buyers) | 3% (15527/196856, 269 buyers) | 0.623 [0.20, 1.18] | 0.585 / 0.619 | 0.0 [0.0, 2.3] | no points |
| G6 amount increase > 20 % | 2% (21/695, 267 buyers) | 3% (22183/196848, 269 buyers) | 0.513 [0.20, 0.96] | 0.292 / 0.689 | 0.0 [0.0, 0.0] | no points |
| N1 December signature | 10% (81/738, 275 buyers) | 12% (23703/204999, 269 buyers) | 0.883 [0.63, 1.14] | 1.108 / 0.613 | 0.0 [0.0, 1.8] | no points |
| N2 weekend signature | 1% (7/738, 275 buyers) | 1% (1467/204999, 269 buyers) | 1.254 [0.20, 2.85] | 1.273 / 0.672 | 3.3 [0.0, 15.1] | no points |
| N4 supplier dependence >= 25 % | 19% (90/738, 275 buyers) | 15% (5596/204999, 269 buyers) | 1.201 [0.98, 1.48] | 1.404 / 0.961 | 2.6 [0.0, 5.6] | 1.6 points |
| N5 first-time supplier | 55% (219/551, 194 buyers) | 49% (46580/151144, 189 buyers) | 1.109 [1.00, 1.22] | 1.092 / 1.118 | 1.5 [0.0, 2.8] | 0.9 points |
| U2 repeated private contract | 7% (36/738, 275 buyers) | 26% (57451/204999, 269 buyers) | 0.308 [0.21, 0.41] | 0.312 / 0.353 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/738, 275 buyers) | 0% (36/204999, 269 buyers) | 0.035 [0.04, 0.04] | 0.062 / 0.074 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 2% (7/738, 275 buyers) | 2% (3024/204999, 269 buyers) | 0.911 [0.28, 1.72] | 0.921 / 0.754 | 0.0 [0.0, 7.8] | no points |
| K3 just under small-value limit | 0% (0/738, 275 buyers) | 0% (477/204999, 269 buyers) | 0.035 [0.04, 0.04] | 0.062 / 0.074 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 0% (1/738, 275 buyers) | 1% (3638/204999, 269 buyers) | 0.296 [0.04, 0.92] | 0.062 / 0.627 | 0.0 [0.0, 0.0] | no points |
| K5 restricted competition | 38% (280/738, 275 buyers) | 26% (54321/204999, 269 buyers) | 1.413 [1.20, 1.64] | 1.569 / 1.205 | 5.0 [2.6, 7.1] | 4.3 points |
| K6 award >= 95 % of reserve | 66% (392/643, 233 buyers) | 30% (35356/107181, 264 buyers) | 2.14 [1.89, 2.42] | 2.166 / 2.009 | 11.0 [9.2, 12.7] | 10.3 points |
| B1 single bid | 4% (11/627, 223 buyers) | 8% (5400/41291, 249 buyers) | 0.505 [0.23, 0.85] | 0.501 / 0.536 | 0.0 [0.0, 0.0] | no points |
| B2 two or three bids | 58% (283/627, 223 buyers) | 24% (7070/41291, 249 buyers) | 2.336 [2.03, 2.67] | 2.123 / 2.433 | 12.2 [10.2, 14.2] | 11.4 points |
| B3 just above the lower limit | 16% (65/622, 223 buyers) | 42% (16562/40719, 248 buyers) | 0.405 [0.31, 0.52] | 0.37 / 0.5 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 11% (37/246, 99 buyers) | 10% (2645/27398, 233 buyers) | 1.082 [0.64, 1.65] | 1.189 / 0.926 | 1.1 [0.0, 7.2] | no points |
| B5 large first gap | 23% (55/246, 99 buyers) | 10% (2554/27398, 233 buyers) | 2.157 [1.44, 3.05] | 1.649 / 2.539 | 11.1 [5.3, 16.1] | 9.3 points |
| B6 better bids disqualified | 0% (1/622, 223 buyers) | 2% (939/40708, 248 buyers) | 0.067 [0.04, 0.11] | 0.077 / 0.135 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 14% (67/627, 223 buyers) | 6% (1703/41291, 249 buyers) | 2.36 [1.72, 3.23] | 2.133 / 2.351 | 12.4 [7.8, 16.9] | 10.9 points |
| B8 exact floor hit | 16% (59/622, 223 buyers) | 23% (7984/40719, 248 buyers) | 0.708 [0.52, 0.90] | 0.618 / 0.83 | 0.0 [0.0, 0.0] | no points |
| B9 shared CEO | 1% (6/619, 222 buyers) | 7% (2219/25327, 245 buyers) | 0.171 [0.04, 0.36] | 0.2 / 0.206 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 11% (128/395, 150 buyers) | 50% (14804/25003, 211 buyers) | 0.269 [0.19, 0.36] | 0.309 / 0.315 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 7% (7/173, 62 buyers) | 10% (1798/19488, 205 buyers) | 0.703 [0.28, 1.23] | 0.919 / 0.549 | 0.0 [0.0, 3.0] | no points |
| N6 short notice period | 27% (121/628, 223 buyers) | 46% (46298/125722, 259 buyers) | 0.599 [0.49, 0.70] | 0.53 / 0.712 | 0.0 [0.0, 0.0] | no points |
| N7 just below a threshold | 1% (13/639, 225 buyers) | 2% (2728/128099, 259 buyers) | 0.553 [0.16, 1.10] | 0.175 / 0.902 | 0.0 [0.0, 1.4] | no points |

### weighted, one per case, competitive tenders with a notice: 80 labelled (59 buyers), 82313 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.17] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 23% (17/80, 59 buyers) | 14% (621/82313, 248 buyers) | 1.581 [0.94, 2.37] | 1.891 / 0.643 | 6.6 [0.0, 12.4] | 4.3 points |
| G4 concentration | 11% (7/69, 49 buyers) | 11% (5828/81887, 224 buyers) | 0.942 [0.40, 1.58] | 1.094 / 0.732 | 0.0 [0.0, 6.6] | no points |
| G5 3+ changes | 4% (3/69, 55 buyers) | 8% (12179/77902, 248 buyers) | 0.587 [0.16, 1.16] | 0.538 / 0.762 | 0.0 [0.0, 2.2] | no points |
| G6 amount increase > 20 % | 2% (3/69, 55 buyers) | 5% (16544/77900, 248 buyers) | 0.58 [0.14, 1.37] | 0.227 / 1.09 | 0.0 [0.0, 4.6] | no points |
| N1 December signature | 18% (15/80, 59 buyers) | 12% (8619/82313, 248 buyers) | 1.421 [0.78, 2.11] | 1.738 / 0.878 | 5.1 [0.0, 10.8] | 2.5 points |
| N2 weekend signature | 3% (2/80, 59 buyers) | 0% (820/82313, 248 buyers) | 5.491 [0.14, 14.91] | 5.661 / 0.312 | 24.6 [0.0, 39.0] | 14.9 points |
| N4 supplier dependence >= 25 % | 15% (11/80, 59 buyers) | 12% (1842/82313, 248 buyers) | 1.206 [0.62, 1.87] | 1.534 / 0.634 | 2.7 [0.0, 9.0] | no points |
| N5 first-time supplier | 41% (22/53, 44 buyers) | 55% (23429/70738, 171 buyers) | 0.795 [0.60, 1.00] | 0.824 / 0.828 | 0.0 [0.0, 0.0] | no points |
| U2 repeated private contract | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.18] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.18] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.18] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.18] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 0% (0/80, 59 buyers) | 0% (0/82313, 248 buyers) | 0.145 [0.12, 0.18] | 0.213 / 0.312 | 0.0 [0.0, 0.0] | no points |
| K5 restricted competition | 48% (37/80, 59 buyers) | 78% (51276/82313, 248 buyers) | 0.675 [0.54, 0.80] | 0.763 / 0.652 | 0.0 [0.0, 0.0] | no points |
| K6 award >= 95 % of reserve | 72% (41/58, 46 buyers) | 20% (12080/43552, 240 buyers) | 3.067 [2.46, 3.74] | 3.298 / 1.997 | 16.2 [13.0, 19.0] | 15.1 points |
| B1 single bid | 3% (2/78, 59 buyers) | 2% (241/20206, 238 buyers) | 1.606 [0.14, 4.20] | 1.059 / 2.045 | 6.8 [0.0, 20.7] | no points |
| B2 two or three bids | 70% (55/78, 59 buyers) | 27% (4641/20206, 238 buyers) | 2.328 [1.92, 2.79] | 2.161 / 2.162 | 12.2 [9.4, 14.8] | 11.3 points |
| B3 just above the lower limit | 22% (19/76, 57 buyers) | 45% (8243/19852, 238 buyers) | 0.561 [0.38, 0.78] | 0.496 / 0.803 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 13% (3/21, 18 buyers) | 8% (1249/14947, 222 buyers) | 1.362 [0.40, 2.71] | 1.509 / 0.874 | 4.5 [0.0, 14.4] | no points |
| B5 large first gap | 33% (6/21, 18 buyers) | 8% (1150/14947, 222 buyers) | 2.883 [1.20, 4.80] | 2.173 / 2.595 | 15.3 [2.6, 22.6] | 11.6 points |
| B6 better bids disqualified | 0% (0/76, 57 buyers) | 3% (934/19849, 238 buyers) | 0.149 [0.12, 0.18] | 0.217 / 0.323 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 16% (14/78, 59 buyers) | 7% (1147/20206, 238 buyers) | 2.203 [1.14, 3.44] | 1.44 / 2.831 | 11.4 [1.9, 17.8] | 8.5 points |
| B8 exact floor hit | 22% (19/76, 57 buyers) | 29% (5089/19852, 238 buyers) | 0.787 [0.49, 1.10] | 0.653 / 1.056 | 0.0 [0.0, 1.3] | no points |
| B9 shared CEO | 2% (1/77, 58 buyers) | 13% (1662/12780, 233 buyers) | 0.262 [0.13, 0.56] | 0.383 / 0.312 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 12% (6/49, 37 buyers) | 49% (6968/12009, 204 buyers) | 0.401 [0.26, 0.57] | 0.472 / 0.543 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 5% (1/29, 20 buyers) | 9% (700/9405, 197 buyers) | 0.706 [0.28, 1.56] | 1.061 / 0.526 | 0.0 [0.0, 6.4] | no points |
| N6 short notice period | 24% (16/73, 57 buyers) | 28% (11223/80101, 248 buyers) | 0.856 [0.56, 1.18] | 0.858 / 0.905 | 0.0 [0.0, 2.3] | no points |
| N7 just below a threshold | 3% (2/80, 59 buyers) | 3% (2184/81980, 248 buyers) | 1.186 [0.14, 2.73] | 0.213 / 2.296 | 2.5 [0.0, 14.5] | no points |

### unweighted (court outcome ignored), one per case, all contracts: 104 labelled (76 buyers), 204999 comparisons

| Check | Hit rate, rigged | Comparisons | LR+ [95 %] | Learn / check | Points [95 %] | Decision |
|---|---|---|---|---|---|---|
| G2 private contract | 9% (8/104, 76 buyers) | 63% (113995/204999, 269 buyers) | 0.248 [0.16, 0.34] | 0.268 / 0.406 | 0.0 [0.0, 0.0] | no points |
| G3 buyer share >= 5 % | 32% (28/104, 76 buyers) | 15% (1122/204999, 269 buyers) | 1.921 [1.32, 2.61] | 2.152 / 1.369 | 9.4 [4.0, 13.9] | 7.5 points |
| G4 concentration | 10% (8/90, 63 buyers) | 14% (21456/204161, 230 buyers) | 0.763 [0.35, 1.21] | 0.831 / 0.734 | 0.0 [0.0, 2.8] | no points |
| G5 3+ changes | 4% (4/85, 68 buyers) | 3% (15527/196856, 269 buyers) | 1.302 [0.22, 2.81] | 0.976 / 1.46 | 3.8 [0.0, 14.9] | no points |
| G6 amount increase > 20 % | 2% (4/85, 68 buyers) | 3% (22183/196848, 269 buyers) | 0.812 [0.13, 1.87] | 0.2 / 1.39 | 0.0 [0.0, 9.0] | no points |
| N1 December signature | 18% (18/104, 76 buyers) | 12% (23703/204999, 269 buyers) | 1.469 [0.88, 2.13] | 1.941 / 0.72 | 5.6 [0.0, 10.9] | 3.2 points |
| N2 weekend signature | 1% (1/104, 76 buyers) | 1% (1467/204999, 269 buyers) | 1.671 [0.10, 5.29] | 2.025 / 0.244 | 7.4 [0.0, 24.0] | no points |
| N4 supplier dependence >= 25 % | 16% (14/104, 76 buyers) | 15% (5596/204999, 269 buyers) | 0.996 [0.57, 1.53] | 1.237 / 0.714 | 0.0 [0.0, 6.1] | no points |
| N5 first-time supplier | 47% (25/54, 45 buyers) | 49% (46580/151144, 189 buyers) | 0.97 [0.74, 1.21] | 0.992 / 0.943 | 0.0 [0.0, 2.8] | no points |
| U2 repeated private contract | 4% (3/104, 76 buyers) | 26% (57451/204999, 269 buyers) | 0.252 [0.12, 0.42] | 0.251 / 0.436 | 0.0 [0.0, 0.0] | no points |
| K1 single-bidder private contract | 0% (0/104, 76 buyers) | 0% (36/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K2 re-tender private contract | 0% (0/104, 76 buyers) | 2% (3024/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K3 just under small-value limit | 0% (0/104, 76 buyers) | 0% (477/204999, 269 buyers) | 0.116 [0.10, 0.14] | 0.182 / 0.244 | 0.0 [0.0, 0.0] | no points |
| K4 split contracts | 1% (1/104, 76 buyers) | 1% (3638/204999, 269 buyers) | 0.981 [0.10, 3.02] | 0.182 / 2.066 | 0.0 [0.0, 15.9] | no points |
| K5 restricted competition | 46% (45/104, 76 buyers) | 26% (54321/204999, 269 buyers) | 1.654 [1.27, 2.06] | 1.777 / 1.346 | 7.3 [3.4, 10.4] | 6.1 points |
| K6 award >= 95 % of reserve | 67% (48/72, 57 buyers) | 30% (35356/107181, 264 buyers) | 2.046 [1.69, 2.45] | 2.147 / 1.641 | 10.3 [7.6, 12.9] | 9.4 points |
| B1 single bid | 4% (2/75, 56 buyers) | 8% (5400/41291, 249 buyers) | 0.528 [0.14, 1.11] | 0.507 / 0.686 | 0.0 [0.0, 1.5] | no points |
| B2 two or three bids | 70% (53/75, 56 buyers) | 24% (7070/41291, 249 buyers) | 2.596 [2.15, 3.05] | 2.33 / 2.443 | 13.8 [11.0, 16.1] | 12.8 points |
| B3 just above the lower limit | 21% (18/73, 54 buyers) | 42% (16562/40719, 248 buyers) | 0.575 [0.38, 0.79] | 0.566 / 0.72 | 0.0 [0.0, 0.0] | no points |
| B4 low bid dispersion | 15% (3/19, 16 buyers) | 10% (2645/27398, 233 buyers) | 1.261 [0.43, 2.40] | 1.472 / 0.86 | 3.3 [0.0, 12.7] | no points |
| B5 large first gap | 38% (6/19, 16 buyers) | 10% (2554/27398, 233 buyers) | 2.634 [1.19, 4.16] | 2.021 / 2.362 | 14.0 [2.5, 20.6] | 10.5 points |
| B6 better bids disqualified | 0% (0/73, 54 buyers) | 2% (939/40708, 248 buyers) | 0.156 [0.13, 0.20] | 0.238 / 0.312 | 0.0 [0.0, 0.0] | no points |
| B7 same-minute bids | 15% (13/75, 56 buyers) | 6% (1703/41291, 249 buyers) | 2.325 [1.20, 3.69] | 1.81 / 2.45 | 12.2 [2.6, 18.8] | 9.1 points |
| B8 exact floor hit | 21% (18/73, 54 buyers) | 23% (7984/40719, 248 buyers) | 0.937 [0.56, 1.35] | 0.863 / 1.046 | 0.0 [0.0, 4.3] | no points |
| B9 shared CEO | 2% (1/74, 55 buyers) | 7% (2219/25327, 245 buyers) | 0.357 [0.14, 0.86] | 0.538 / 0.303 | 0.0 [0.0, 0.0] | no points |
| B10 rotation | 12% (6/47, 35 buyers) | 50% (14804/25003, 211 buyers) | 0.415 [0.26, 0.60] | 0.518 / 0.525 | 0.0 [0.0, 0.0] | no points |
| B11 repeated quote pair | 5% (1/28, 19 buyers) | 10% (1798/19488, 205 buyers) | 0.672 [0.29, 1.43] | 0.959 / 0.556 | 0.0 [0.0, 5.2] | no points |
| N6 short notice period | 25% (16/70, 54 buyers) | 46% (46298/125722, 259 buyers) | 0.607 [0.41, 0.80] | 0.6 / 0.738 | 0.0 [0.0, 0.0] | no points |
| N7 just below a threshold | 4% (2/77, 56 buyers) | 2% (2728/128099, 259 buyers) | 1.667 [0.14, 3.99] | 0.233 / 2.945 | 7.4 [0.0, 20.0] | no points |

## Round-number checks A1–A6 (2026-10-24, plan "Round-number checks"; research, no points adopted)

`korea-label-checks.py` (letters appended after N7; budgets from `tools/korea-notice-budgets.py`, 3.53 M notices).
Collusion family, contracting office:

| Check | One per case | All linked tenders |
|---|---|---|
| A1 round-percentage increase | 2 % (1/84) vs 0.1 %, no points | 1 % (6/679) vs 0.1 %, no points |
| A2 same step repeated | 2/84 vs 0.04 %, 7.8 points (learn 1.5 / check 6.9) | 3/679, no points |
| A3 round amount, 1 digit | 0 % vs 2 % | 1 % vs 2 % |
| A4 round amount, 2 digits | 7 % vs 6 % | 5 % vs 6 % |
| A5 round budget, 1 digit | 7 % (3/56) vs 6 % | 29 % (50/569) vs 6 %, 18.6 points |
| A6 round budget, 2 digits | 0 % vs 9 % | 4 % vs 9 % |

Reading: rigged tenders do not have round amounts (A3/A4: competitive bids rarely land on round numbers). A5's
all-linked result is two cases: 28 of its 50 hits are 2017카총1272 (28 schools, school-helper robots, budget exactly
40,000,000 each) and 14 are 2022입담1177 (hospital drug tenders with a placeholder budget of 10 KRW). One per case shows
nothing, so A5 is not a signal on these labels; budgets below 1M KRW should be unknown (placeholder). A2 rests on 2
tenders. Court labels: no hits on any A check (≤ 13 cases). Round price increases (A1/A2) are too rare among KONEPS
labels to rate; the audit family (inflated changes are a common audit finding) is where they can be tested.

## Ukraine's checks on Korean labels (2026-10-24, owner: every check in every country; research, no points adopted)

Same rules as `ukraine-candidate-indicators-plan.md` where Korean data allow (`UA-` letters in
`korea-label-checks.py`). Already covered by Korean letters: C3 = B6, C7 = N1, C10 ≈ N7, C4 ≈ N6, R1 = G3, R3 = K3,
K4 ≈ B7. No data: C5, C6, C8, C14, K1–K3, K7, K8, young winner; C12 term extension (the `period` field is empty in about
97 % of contract versions). Collusion family, contracting office (one per case / all linked tenders):

| Check | Rigged | Comparisons | Points |
|---|---|---|---|
| UA-C1 exactly two bids | 51 % (42/73) / 48 % (212/612) | 13 % | **14.9 / 16.0** [11.4–21.3] |
| UA-C2 only one valid bid (2+ bids) | 20 % / 22 % | 7 % | **9.6 / 13.2** |
| UA-C9 award ≥ 98 % of reserve | 35 % / 35 % | 18 % | **5.6 / 7.3** |
| UA-C11 price increase | 12 % / 6 % | 11 % | 0 |
| UA-C13 amount cut | 14 % / 8 % | 10 % | 0 |
| UA-C15 individual supplier | 5 % / 3 % | 13 % | 0 |
| UA-D2 private contract above the small-value limit | 12 % / 26 % | 23 % | 0 / 0.6 |
| UA-K5 tight bids (CV < 3 %) | 42 % / 84 % | 82 % | 0 (Korean floor-price auctions make most bids tight) |

C1 failed on Ukrainian convictions but is the strongest single check on Korean cartel labels; C2 matches cover bids
made invalid on purpose. Both overlap B2 (two or three bids) and each other, and bidder count is partly a result of
rigging: they need the bidder-count controls of `korea-bid-controls.py` before any adoption. Court labels (10–15 cases
with bids): no UA check earns points (C11 1.4, K5 0.3).

## PRICE-RATIO curves and 0.1 % scan, 2026-10-25 (research; nothing adopted)

Plan: `korea-labels-plan.md` "PRICE-RATIO curve" and "Fine scan" amendments. Tools `tools/korea-curves.py`,
`tools/korea-price-ratio-fine.py`; outputs `~/.cache/contract-signals/korea/curve-price-ratio-*.txt` and `plots/`.

- **Binned curve (decision rule):** collusion K = 3: < 89.2 % counter-signal (LR 0.29), **89.2–99.5 % LR 2.33 → 11.5
  points**, ≥ 99.5 % none (0.89); best single cut ≥ 92.2 % (12.4 points; former 95 % 11.7, 98 % 7.3). One per case:
  K = 8, peak 99.3–99.8 % (LR 4.7, 13 cases). Court (11 cases): signal below 87.75 % (5.4 points), none ≥ 99 %.
  Audit (130 cases) K = 8, two-ended: < 87.7 % 7.6 points, 98.7–99.8 % 4.9, 99.8–99.99 % 11.1.
- **0.1 % scan, 70–100 %:** no single bin survives Benjamini–Hochberg 10 % in any family (collusion 3/300 bands above
  1, ~8 by chance). Replication between case halves (label counts against the smooth label curve × the comparisons'
  own heaping): collusion 0.13 (noise 95th 0.14, p 0.06; without sparse bins 0.16, p 0.15; random case halves mean
  0.22), court 0.003, audit 0.035. What repeats in collusion: deficits where comparisons heap (87.7 % floor: 1 rigged
  vs 27 expected; 87.8, 90.0, 98.0, 98.8 %) and a peak at 99.3 % (14 tenders, 7 cases, both halves). Audit: the rise
  at 99.7–99.9 % is in both halves (14 and 21 cases); its < 87.7 % signal scatters over sparse bins.
- The replication test was corrected twice after the first graphs (shared comparison term; floor heaping), see plan.
- **Replication after Sol's review (cases once per bin, calibrated null, 2026-10-25):** collusion 0.115 (null 95th
  0.126, p 0.058; random case halves mean 0.24, i.e. most other splits would clear the null), court −0.007 (p 0.43),
  audit 0.041 (p 0.30). Conclusion unchanged: collusion's fine structure is borderline-replicable, the others' is not.

## One range per indicator, counter-ranges and two ranges, 2026-10-25 (research; nothing adopted)

Plan: `korea-labels-plan.md` sections "One range per continuous indicator", "Two ranges for audit PRICE-RATIO" and
"Counter-ranges and negative points" (with the nested gate and FLOOR-GAP amendments). Outputs
`~/.cache/contract-signals/korea/{ranges,floorgap,two-ranges,counter}-*.txt`. Decision basis: all linked tenders.

| Measure | Collusion | Court | Audit |
|---|---|---|---|
| PRICE-RATIO (award ÷ reserve) | [92.2 %, 100 %): 77.5 % vs 23.4 %, LR 3.11 → **15.5** (value-controlled LR 3.58); counter [86.7 %, 90.4 %): LR 0.22 → **−20.2** | none; counter [87.8 %, 92.5 %) → −12.2 (11 cases) | two ranges, < 87.3 % or [98.2 %, 100 %): 32.6 % vs 15.9 %, LR 1.97 → **8.6** |
| FLOOR-GAP (win − stated floor, points) | ≥ 0.97: 96.5 % vs 24.4 %, LR 3.66 → **17.8**; counter < 0.97 → **−27.7** (217 labels, 31 cases) | none (at-floor LR 3.9, 7 cases, gate failed) | none |
| BUYER-SHARE (size-controlled) | none (G3 5 % raw 8.3 → controlled LR 0.61) | none | none |
| SUPPLIER-DEPENDENCE (size-controlled) | none | none | none |
| AMEND-PRICE | none | none | none |

- Gate: nested held-out gain over no split > 1 SE over case folds. Accepted gains: FLOOR-GAP 0.25, PRICE-RATIO 0.08
  (collusion); audit two ranges 0.014 and +0.012 over one range. One per case agrees for FLOOR-GAP (≥ 1.10, 14
  points; counter −10.9) and PRICE-RATIO collusion (≥ 92.2 %, 9.2); the audit two-range and the collusion PRICE-RATIO
  counter do not pass there.
- FLOOR-GAP and PRICE-RATIO overlap (both measure a high price); the FLOOR-GAP counter-range is the other side of its
  own cut. How negative points combine within a family is open (owner).
- **Owner's decision 2026-10-25 (option 1, adopted for the site):** one price check per tender. Where the bid opening
  states a lower award limit, FLOOR-GAP scores the price (≥ 0.97: +17.8; below: **−10.9**, the one-per-case counter
  value rather than −27.7, which leans on a few large cases; negatives shrink towards 0 until the joint model);
  otherwise PRICE-RATIO [92.2 %, 100 %) +15.5 replaces K6 (≥ 95 %, 12.7). PRICE-RATIO's −20.2 counter is not used (it
  failed the one-per-case check). The negative offsets the other site families (the index sums family maxima); the
  index is floored at 0. Site letters K7 and B12 (`korea-label-checks.PRICE_CHECKS`); audit's two ranges stay off the
  site, which scores collusion labels only. The joint model replaces this.

## Index check: does the site's Korean index rank rigged tenders higher? 2026-10-25 (research; nothing adopted)

`tools/korea-index-check.py` scores the decision set (contracting office, collusion) with the site's rules
(checks-national.js KR_CHECKS, family maxima summed, floored at 0) and compares buyer-weighted shares per index band;
95 % intervals from 500 buyer bootstraps. "Old" is the index before the price slot (`92d9595`: K6 12.7, no negative
points). In-sample: the points were chosen on these labels. Output
`~/.cache/contract-signals/korea/index-check-2026-10-25.{txt,json}`.

| Set | AUC new / old | Index ≥ 20: rigged vs comparisons, ratio | Index ≥ 30 | Index ≥ 40 |
|---|---|---|---|---|
| All linked tenders: 721 rigged (139 offices), 409,522 comparisons | 0.773 / 0.738 | 71.8 % vs 9.9 %, 7.2 [5.4, 10.5] | 42.7 % vs 3.3 %, 13.2 [8.9, 20.9] | 24.5 % vs 1.8 %, 13.7 [7.7, 32.0] |
| One per case: 102 rigged (50 offices) | 0.776 / 0.777 | 42.7 % vs 9.9 %, 4.3 [2.7, 6.5] | 28.2 % vs 3.3 %, 8.7 [4.9, 15.0] | 11.0 % vs 1.8 %, 6.1 [1.6, 16.5] |
| Bid opening found: 612 rigged (122 offices), 76,201 comparisons | 0.696 / 0.658 | 80.9 % vs 22.5 %, 3.6 [2.9, 4.5] | 49.9 % vs 16.4 %, 3.0 [2.3, 4.1] | 28.3 % vs 7.4 %, 3.8 [2.3, 7.2] |

- Index 0: 3.3 % of rigged tenders vs 47.9 % of comparisons (all linked tenders).
- A bid opening is on file for 85.2 % of rigged tenders but 16.0 % of comparisons (buyer-weighted). Not a download
  gap: rigged tenders were signed 2010-2019 (about 90 %), where day files are complete. Most comparisons have no
  opening at all (only 175,433 of 409,522 are competitive tenders with a notice). Comparisons without an opening
  cannot get the B points, so part of the overall separation is the contract type. Within rows with an opening the
  index separates much less (AUC 0.696), and band 20–29.9 (ratio 5.2) beats 30–39.9 (2.4): families may overlap once
  bid data is present. The "bid opening found" row is the fairer measure for competitive tenders.
- Separately, for the site: bid openings 2021-01..2024-08 were mostly missing, so those contracts could not get B
  points. Backfill `bids/backfill2021.sh` started 2026-10-25; it barely changes this check (few labels after 2019).

### Rerun 2026-10-26: measured points, B7, backfilled bid openings

Same check after `7c4fcc5`: points measured on the backfilled bid openings (B12 floor gap ≥ 1.01: +18, closer: −11;
B2 12.1, B5 11.4, B4 0.9, B7 2.5) and the backfill, which raised the comparisons' opening share from 16.0 % to 28.5 %
(rigged 85.2 %, unchanged). "Old" is still `92d9595`, now scored on the same backfilled openings. Output
`~/.cache/contract-signals/korea/rerun-1026/index-check-final.{txt,json}`.

| Set | AUC new / old | Index ≥ 20: rigged vs comparisons, ratio | Index ≥ 30 | Index ≥ 40 |
|---|---|---|---|---|
| All linked tenders: 721 rigged (139 offices), 409,522 comparisons | 0.761 / 0.691 | 70.7 % vs 11.3 %, 6.3 [4.8, 8.7] | 38.4 % vs 4.9 %, 7.8 [5.0, 13.0] | none |
| One per case: 102 rigged (50 offices) | 0.763 / 0.700 | 42.2 % vs 11.3 %, 3.7 [2.3, 5.5] | 22.3 % vs 4.9 %, 4.5 [2.2, 8.4] | none |
| Bid opening found: 612 rigged (122 offices), 143,875 comparisons | 0.712 / 0.644 | 79.7 % vs 21.9 %, 3.6 [2.9, 4.6] | 44.2 % vs 13.8 %, 3.2 [2.3, 4.6] | none |

- The maximum is now 39.3, so no contract reaches 40. Index 0: 3.3 % of rigged tenders vs 49.5 % of comparisons.
- Against the 2026-10-25 run the overall AUC falls (0.773 → 0.761) and the top band weakens (≥ 30: 13.2 → 7.8),
  but that run had far fewer comparison openings; on the same data the new points beat the old ones in every set
  (AUC +0.06 to +0.07). Within rows with an opening, AUC rises from 0.696 to 0.712.
- Still not monotone where bids are on file: band 20–29.9 (ratio 4.4) beats 30–39.9 (3.2). The family maxima still
  appear to overlap once bid data is present; the joint model is the fix.

## Group indicators G1–G7, 2026-10-26 (plan "Group and placement indicators"; research, nothing adopted)

Rated with `tools/korea-curves.py --group group/measures.tsv` (one cross-validated range, gated against no split;
bidder-count-controlled points decide for G1–G3 and G5–G7, value-band for G4). Output
`~/.cache/contract-signals/korea/group/rate17-{collusion,court,audit}.{txt,json}`. G9 and G10 wait for their downloads.
G1–G5 are known only where the 731-day bid history is complete (84,870 of 262,935 target openings); G7's comparisons
are the fixed 5 % sample.

Collusion (decision basis), all linked tenders:

| Check | Labelled (cases) | Range | Accepted | Value-band | Bidder-count (decision) |
|---|---|---|---|---|---|
| G1 CO-BID | 380 (62) | < 6.23 | no | 0 | 0 |
| G2 ROTATION | 380 (62) | < 0.80 | no | 0 | 0 |
| G3 COVER | 380 (62) | < 0.017 | no | 0 | 0 |
| G4 TURF | 380 (62) | −0.001 to 0.199 | no | 0 (decision) | 0 |
| G5 STABLE-GAP | 380 (62) | ≥ 0.84 pp | yes | 7.8 | 1.5 |
| G6 FUTILE | 586 (78) | < 3 % | yes | 8.8 | 0.1 |
| G7 PICK-MATCH | 532 (62) | < 0.4 % | yes | 4.1 | 0.1 |

- Every accepted range is at the "nothing suspicious" end (wide gap, no futile bids, no matching picks), against the
  stated direction: the signature of few bidders. Controlling for the number of bidders leaves almost nothing; G5's
  1.5 points point the wrong way. One per case agrees (accepted ranges the same, controlled points 0–0.6).
- Court (49 tenders, 14 cases; 34–37 with a value) and audit (761 tenders, 182 cases; 94–167 with a value): no range
  accepted for any of G1–G7; 0 points throughout. The chosen ranges are narrow and move between folds.
- Conclusion: none of G1–G7 adds anything beyond the bidder count on these labels.

### Rerun under the bidder-count amendment, 2026-10-26 23:20

Plan amendment 2026-10-26 22:50: for the bidder-like checks the range, gate and bootstrap are chosen against
comparisons reweighted to the labels' bidder-count mix. Output `group/rate17b-{collusion,court,audit}.{txt,json}`.

| Collusion | Range chosen | Nested gain (SE) | Bidder-count control, LR [95 %] | Points |
|---|---|---|---|---|
| G1 CO-BID | < 6.23 | −0.018 (0.032) | 1.16 [1.10, 1.21] | 0 |
| G2 ROTATION | < 0.91 | −0.050 (0.067) | 1.01 [1.01, 1.01] | 0 |
| G3 COVER | < 0.017 | −0.003 (0.002) | 1.03 [0.97, 1.09] | 0 |
| G5 STABLE-GAP | ≥ 0.84 pp | −0.007 (0.019) | 1.13 [1.05, 1.22] | 0 |
| G6 FUTILE | ≥ 0.9 | −0.003 (0.009) | 1.39 [0.94, 1.94] | 0 |
| G7 PICK-MATCH | ≥ 0.145 | −0.008 (0.011) | 0.48 [0.15, 0.99] | 0 |

- No range passes the gate in any family; G4 unchanged (0). G6 now picks the expected end (nearly all rivals futile,
  as the diagnostic scan suggested), with LR 1.39 under the control, but its held-out gain is not above zero.
- G5–G7 passed the gate before only on their "few bidders" ends; with that removed, nothing is left.
- Conclusion unchanged: G1–G7 earn 0 points on Korean labels.

## Group indicators G9 and G10, 2026-10-27 01:45 (same plan and amendment; research, nothing adopted)

Rated after the firm-contact (G9) and consortium (G10, 계약정보서비스 `corpList`, 14,584 items) downloads finished;
`korea-group-measures.py assemble` rebuilt `group/measures.tsv` (G1–G7 counts unchanged; old table kept as
`measures-g1g7.tsv`). Output `group/rate18-{collusion,court,audit}.{txt,json}`. G9 is bidder-like (bidder-count
control decides); G10 is not (value-band decides).

| Family, decision basis | Check | Labelled (cases) | Range | Hit rate labelled / comparisons | Nested gain (SE) | Controlled LR [95 %] | Points |
|---|---|---|---|---|---|---|---|
| Collusion | G9 SHARED-CONTACT | 541 (79) | no shared contact | 99.3 % / 97.1 % | −0.004 (0.005) | 1.01 [1.00, 1.02] | 0 |
| Collusion | G10 CONSORTIUM | 552 (76) | no consortium | 95.9 % / 91.6 % | −0.010 (0.007) | 1.05 [1.02, 1.08] | 0 |
| Court | G9 SHARED-CONTACT | 27 (6) | no shared contact | 100 % / 96.9 % | −0.004 (0.003) | 1.02 [1.01, 1.04] | 0 |
| Court | G10 CONSORTIUM | 37 (11) | consortium | 40.4 % / 14.2 % | 0.016 (0.066) | 1.34 [0.82, 2.05] | 0 |
| Audit | G9 SHARED-CONTACT | 98 (54) | no shared contact | 94.1 % / 93.8 % | −0.005 (0.003) | 1.00 [0.95, 1.04] | 0 |
| Audit | G10 CONSORTIUM | 105 (51) | consortium | 15.7 % / 12.7 % | −0.002 (0.004) | 1.04 [0.56, 1.58] | 0 |

- Collusion: both checks point the wrong way. Rigged openings have fewer shared contacts (0.7 % against 2.9 %) and
  fewer winner–rival consortia (4.1 % against 8.4 %) than comparisons; neither range beats no split.
- Court: consortium ties are three times as common in convicted tenders (40 % against 14 %; bidder-count LR 2.56
  [1.39, 4.19], reported), but on 11 cases from 18 buyers the held-out gain is 0.016 ± 0.066, so not accepted.
- Audit: decision basis not accepted. One per case (robustness, 36 cases) accepts G10's consortium end at 5.8 points
  (value-band; bidder-count 12.5) and G9's "no shared contact" end at 0.3; the decision basis does not, so 0.
- Conclusion: G9 and G10 earn 0 points in all three families, like G1–G7. G10's corruption-side lead (court, audit
  one per case) is worth retesting if more court cases are labelled.

## Pairs P1–P6, 2026-10-27 (plan "Pairs, fixed 2026-10-27"; research, nothing adopted)

Six logically motivated pairs, score = smaller of the two oriented percentile ranks (`tools/korea-group-pairs.py` →
`group/measures-pairs.tsv`), rated like the single G checks after the bidder-count amendment. Output
`group/rate19-{collusion,court,audit}.{txt,json}`.

| Collusion, decision basis | Labelled (cases) | Range chosen | Hit rate labelled / comparisons | Nested gain (SE) | Bidder-count LR | Points |
|---|---|---|---|---|---|---|
| P1 COVER (G1 × G3) | 380 | < 0.69 | 98.2 % / 87.9 % | −0.010 (0.020) | 1.06 | 0 |
| P2 COMPLEMENT (G1 × G5) | 380 | < 0.66 | 97.7 % / 56.1 % | 0.026 (0.030) | 1.17 | 0 |
| P3 PLANNED-LOSERS (G1 × G6) | 374 | < 0.82 | 99.8 % / 93.7 % | −0.027 (0.034) | 1.03 | 0 |
| P4 ONE-HAND (G5 × G7) | 342 | < 0.87 | 99.7 % / 93.6 % | 0.002 (0.037) | 1.02 | 0 |
| P5 ONE-OFFICE (G7 × G9) | 478 | < 0.36 | 99.2 % / 97.1 % | −0.010 (0.010) | 1.02 | 0 |
| P6 PARTNERS (G1 × G10) | 374 | < 0.68 | 99.9 % / 95.5 % | −0.016 (0.016) | 1.04 | 0 |

- Collusion: no pair passes the gate, and every chosen range is the "not both unusual" end, against the stated
  direction (the few-bidders signature again). One per case accepts P1 and P2 at that same end (0.8 and 1.9
  bidder-controlled points): not a sign of collusion.
- Court (13–17 buyers): only P1 passes, on a middle range [0.43, 0.85) rather than the "both unusual" top, with gain
  0.036 ± 0.034 (just over the gate) and 1.7 points; one per case does not confirm. One pass in 18 decision tests near
  the gate: probably chance. Reported only.
- Audit: none passes on the decision basis. One per case accepts P6 [0.24, max) (consortium partners; 13.4
  bidder-controlled, 6.8 value-band) — the same G10 consortium lead as alone — and P5 at 0.5.
- Conclusion: the pairs add nothing for collusion. The consortium tie (G10, P6) keeps showing on the corruption side
  (court and audit, one per case) but never on the decision basis; worth retesting with more court cases.

## Court and audit rerun with the court-linked bid days, 2026-10-28 (research; nothing adopted)

`tools/runs/korea-court-days-rerun.sh`: bids and CEO hashes downloaded for every opening day the
court rulings name (wider search, Terra settling the disputed rulings), bid features rebuilt
(`bid-features-2026-10-28.sqlite`), then the court and audit ratings rerun into `korea/rerun-1028/` (the 2026-10-26 run
kept in `rerun-1026/` for comparison).

- **Court:** 51 linked notices in 16 cases (was 49 in 14), 25 buyer-years. Every decision is unchanged; points move by
  0.3 or less (decision basis: N4 supplier dependence 13.7 → 13.5, G3 buyer share 7.4 → 7.2, K5 restricted
  competition 5.3 → 5.1, B8 exact floor hit 1.2 → 1.3, B3 0.2 → 0.3). The bid-level checks still rest on 7–11
  labelled buyers, so the new opening days added bids but no new labelled buyers.
- **Audit:** same 763 notices in 182 cases; B1 single bid 7.7 → 7.9, B12 (now cut at 1.01 points above the floor,
  was 0.97) 6.9 → 7.1, B5 2.6 → 2.7, bid count 1 7.6 → 7.8. No decision changes.
- **Why the court family stays small:** of 833 contracts named in 317 relevant rulings, 92 link and 719 do not.
  The unmatched ones are mostly from before KONEPS's bid openings (2000–2009: 452) and at buyers that procure outside
  KONEPS: Korea Gas (61), military units and the defence ministry (≈ 80, D2B), KEPCO (24), rail (24), housing and
  road corporations (26); 57 have no buyer in the ruling. Relinking against the 1995–2009 contracts added about 20
  links. More court labels need those buyers' own bidding systems (KEPCO, KOGAS, KORAIL, D2B; ALIO lists public
  institutions' contracts), not more KONEPS downloads.

## Controlled points and two indices, 2026-11-02 (owner: "fix" items 1-8; adopted for the site)

Bid features with a notice's lots split by reserve price (`bid-features-2026-11-02.sqlite`). Runs:
`tools/runs/korea-prep-1102.sh`, outputs `~/.cache/contract-signals/korea/prep-1102/`
(`checks-*`, `controls-*` from `tools/korea-bid-controls.py`, now on `korea-label-checks.prepare()` so `--family
corruption` works; `size-*` from `tools/korea-buyer-share-size.py`, same; `ranges-*` from `tools/korea-curves.py`).
Change checks (G5, G6, UA-C11) now signal as soon as the change is in the data and are unknown only while the
two-year window is open without one; before, every contract on the site (signed from 2024-09) was unknown.

**Rule.** Each check takes its points controlled for everything but itself: the bid count (BC2, exactly two bids)
at equal value band (labels / 1.3), business type, period and winner size; every other bid and price check also at
equal bid count (`bidders x value x type x period`), so it adds only what the bid count does not already say (chain
rule: the bid count is scored once); concentration at equal contract value (size-standardised, labels / 1.3, as
2026-10-20). Points: 10 x log2 of the LR at the 25th percentile, as before.

| Check | Bid rigging, raw | Bid rigging, controlled (site) | Corruption, raw | Corruption, controlled (site) |
|---|---|---|---|---|
| BC2 exactly two bids (replaces B2 two or three) | 15.6 | **11.6** (LR 2.42) | 0 | 0 |
| BV1 only one valid bid of 2+ | 13.5 | 0 (LR 1.08 at equal bid count) | 0 | 0 |
| B5 large first gap | 11.9 | **2.7** | 0 | 0 |
| B4 dispersion / B7 same minute / K5 restricted | 1.1 / 2.8 / 3.7 | 0 / 0 / 0 | 0 / 0 / 7.1 | 0 / 0 / 0 |
| B12 floor gap ≥ 1.01 | 18.3 | **5.4** (LR 1.50) | 0 | 0 |
| K7 award [92.2 %, 100 %) of reserve, no floor | 11.5 | **3.4** (LR 1.37) | 0 | 0 |
| G3 buyer share ≥ 5 % | 8.2 | **8.4** | 6 | 0 (size LR 1.09) |
| G4 concentration | 7.7 | **11.2** | 0 | 0 |
| N4 supplier dependence ≥ 25 % | 5.6 | **9.2** | 11.6 | **10.1** (19 offices) |
| B8 exact floor hit / UA-C11 price increase / G5 3+ changes | 0 | 0 | 5.1 / 3.2 / 1 | 0 (bid count or size) |

- B12 clear (win within 1.01 points of the floor, `--clear B12`): raw LR 0.141 (−26.9 at the 75th percentile),
  controlled 0.189 (−22.1). Controls barely move it, so the site keeps −11, the one-per-case value (owner 2026-10-25;
  one per case on these bids: −11.1 at its own cut 1.116).
- Cuts unchanged: FLOOR-GAP's cross-validated cut is 0.977 (decision set) and 1.116 (one per case), folds 0.871-1.116;
  1.01 stays. PRICE-RATIO's range stays [0.9221, 1).
- **UA-C9 (award ≥ 98 % of reserve) against K7:** not wholly redundant. Within the price slot (strata = K7 and B12
  results) its LR is 1.62 (5.7 points); adding value and type 1.28 (2.3); with every control 1.21 (1.6). It is a
  second range of the same award ratio, which the one-range rule admits only where it clearly helps: left out.
- **A5 round budget (21.3 points raw):** 27 of its 36 labelled hits are one case (결정 2018-060, 27 schools, each budget
  exactly 40,000,000 KRW); without it 9/526 = 1.7 % against 5 % of comparisons. Not a signal; stays out.
- Corruption labels (51 tenders, 16 cases, 19 offices) keep only N4 once controlled. B9 shared CEO (8.8 raw) and B10
  rotation (1.8 raw) are not on the site: CEO names stop in 2018 and the bid history in 2019, before the site's period.
- Two indices on the site (owner: corruption pays more, so show it apart): each check carries points per index,
  each index sums its family maxima, the record's index is the higher one. Bid rigging now tops out near 28 points
  (×7) instead of about 45 (×22): the difference was the few-bidders effect counted in three families.

### Matched controls and size fixes, 2026-11-02 late (owner: "u sure u didnt over correct?"; adopted for the site)

The first controlled points (above) stratified every bid and price check on the full bid count (15 bins). The site
scores only one bid-count fact, exactly two bids (BC2), so the 15 bins also took away evidence no check scores
(4-5 bids are 1.7 times as frequent among rigged tenders, 11+ bids 8 times rarer). Sol's review (GPT, read-only,
same day) agreed and set the rule now used: each check is controlled for the baseline (contract value, business type,
period) and for what the site has already scored before it, and no more.

- Competition checks (BC2, BV1, B5, B4, B7, K5): baseline only. They share a family (only the heaviest counts), so
  none is controlled for another. B5 needs three valid bids and never fires with BC2.
- Price checks (B12, K7): baseline plus the competition family's realised state (BC2 and B5, signal/clear/unknown).
- Concentration (G3, N4, G4): size standardisation, rigged contracts deflated x1.3. Two fixes from the same review:
  the deflated amount now also recomputes the G3 and N4 shares (before, only the value band moved), and the
  standardisation applies the label weights as pp.weighted does (they were ignored; every collusion weight is 1, so
  only the court labels change).

`tools/korea-bid-controls.py` (models "value x type x period", "competition state (BC2 x B5) x value x type x
period", "two bids x value x type x period"), `tools/korea-buyer-share-size.py`; outputs in
`~/.cache/contract-signals/korea/prep-1102/controls2-*`, `size2-*`.

Bid rigging, LR shrunk / points (25th percentile of buyer resamples):

| Check | Raw | 15 bid-count bins x baseline (was on site) | Exactly two bids x baseline | Baseline | Competition state x baseline | Site now |
|---|---|---|---|---|---|---|
| BC2 exactly two bids | 3.22 / 15.6 | — | — | 2.44 / 11.8 | — | **11.8** |
| BV1 one valid bid of 2+ | 2.87 / 13.4 | 1.08 / 0 | 1.16 / 0.5 | 2.02 / 8.4 | 1.16 / 0.5 | **8.4** |
| B5 large first gap | 2.63 / 11.7 | 1.41 / 2.7 | 1.92 / 7.3 | 1.92 / 7.3 | — | **7.3** |
| B7, B4, K5 | 2.7, 1.1, 3.7 | 0 | 0 | 0, 0, 0.1 | 0 | 0 |
| B12 above floor | 3.82 / 18.3 | 1.50 / 5.4 | 1.70 / 7.2 | 2.31 / 11.4 | 1.64 / 6.7 | **6.7** |
| K7 near reserve | 2.40 / 11.4 | 1.37 / 3.4 | 1.33 / 3.0 | 1.67 / 6.5 | 1.32 / 3.0 | **3.0** |
| UA-C9 >= 98 % of reserve | 1.81 / 7.2 | 1.21 / 1.6 | 1.16 / 1.1 | 1.38 / 3.4 | 1.16 / 1.0 | out (one range per indicator) |

Concentration, size-standardised with rigged values / 1.3 (banded; smooth kernel in brackets): G3 1.70 / 6.8 (8.4),
N4 2.02 / 9.1 (9.5), G4 2.37 / 11.2 (12.2). G3 fell from 8.4 because recomputing the share at the deflated amount
moves 12 of 84 rigged hits below 5 %.

Corruption (court labels, 51 tenders in 16 cases): N4 size-standardised 2.60 / 10.1 (unchanged with the weights);
B8 exact floor hit, baseline 1.19 / 1.3 (raw 1.67 / 5.2), now on the site; K5, G3, UA-C11, G5 and the price checks
stay at 0 under the baseline.

B12 clear stays at -11 (one-per-case value). The controlled clear-side ratio is lower still (0.18, 75th percentile
0.20, about -23 points); -11 is kept as the cautious choice until a joint model.

Bid-rigging maximum: 11.8 + 6.7 + 11.2 = 29.7 (×8.1).

Known limits from the review, not changed: concentration uses the signing year's totals including later contracts
(prospective use needs lagged totals); the points resampling does not repeat the cut and range selection (FLOOR-GAP
folds 0.87-1.12); buyer resampling ignores cartels spanning offices; sparse cells fall back to coarser strata (the
"coarser" counts in the tool output); the -11 comes from a different weighting than the positive points. Literature
screens not yet tried here: skewness and kurtosis of bids, coalition-subset screens (Huber and Imhof), conditional
entry and bidding tests (Conley and Decarolis), outsider-entry price breaks (OECD 2025).

Index check with these points (`tools/korea-index-check.py`, now reading the live points from checks-national.js;
in-sample; "old" = the raw points of 2026-10-26, B12 18 / K7 15.5):

| Set | AUC site | AUC old | Index >= 20, rigged vs comparisons (ratio), site | same, old |
|---|---|---|---|---|
| All 721 linked tenders | 0.795 | 0.785 | 30.2 % vs 3.30 % (9.1 [5.3, 19.0]) | 71.1 % vs 11.42 % (6.2) |
| One per case (102) | 0.810 | 0.767 | 20.0 % vs 3.30 % (6.1 [2.6, 13.5]) | 44.0 % vs 11.42 % (3.9) |
| Bid opening found (612) | 0.750 | 0.740 | 34.8 % vs 8.23 % (4.2) | 80.2 % vs 21.78 % (3.7) |

Controlled points rank rigged tenders slightly better than the raw ones and concentrate them more at the top; index 0
holds 6.4 % of rigged tenders and 61 % of comparisons.

## New indicators Y1–Y4, 2026-11-03

Research only; nothing adopted. Fixed definitions: the last section of
[korea-labels-plan.md](korea-labels-plan.md). `tools/korea-new-measures.py build` writes one row per existing
`group/targets.tsv` key (263,681 openings), without rebuilding or expanding the target set. `rate` registers the
measures in `tools/korea-curves.py` in memory and calls its existing rating machinery: the same contracting-office
buyers, label families, original contracts, finality/court weights, comparisons, five case folds, comparison
percentile edges, nested one-SE range gate, 200 case/buyer range resamples, and 2,000 buyer resamples for the points
rule as rate18. Both all linked tenders and the existing one-per-case selection are run. The latter selects a case's
representative before dropping unknown measures, as before; its coverage can therefore be smaller.

To stay under the 3 GiB cap, the adapter streams the same label-derived buyers/date window but retains only
original versions, all linked label contracts (including unknown measures, so representative and one-per-case
selection are unchanged), and target-notice comparisons. It also retains one otherwise-unknown comparison per
buyer/year to preserve the exact buyer universe used by the raw bootstrap, which includes unknown checks. No Y
measure or the aligned K6 reference uses amendment-derived fields. The unmodified preparation initially hit the
cap while retaining amendments; the reduced representation preserves every evaluable record, weight and buyer.

Y2 and continuous Y3 choose ranges against bidder-bin-reweighted comparisons and use bidder-controlled points.
Y1 and Y4 follow G10's raw range choice and value-band deciding control (they do not contain the contract amount).
Y4 additionally conditions that deciding control on business type (`value`, then `type`; sparse cells fall back to
value, then no control using the existing 30-comparison / five-buyer rule). Pure value-band and bidder-count
results are reported for every measure. Y3 latest-minute is a **fixed yes/no** check: yes means the winner shares
the latest submission minute, including ties; it does not search for a favourable yes/no orientation or fit a range.
Its points use the ordinary decision rule without the continuous-range gate.

Source verification and implementation details:

- The registry is actually `group/firms/firms.jsonl`, not `group/firms.jsonl`. Its `opened` field is the business
  opening date (`opbizDt`), distinct from registry registration or update dates. Missing dates, missing firms,
  non-single winners and business openings after the tender remain unknown.
- `bid-history.sqlite.bids.rate` stores **thousandths of a percentage point**; `rate_tail` is a 1-prefixed string
  of fractional digits of that thousandth. For example, `(87123, 145)` decodes to 87.12345 %, not 0.87123 %.
  The history is pruned rolling scratch (`korea-bid-history.py prune`), not an archive of all target bids; its
  retained loads start in 2025. The builder decodes it losslessly as a cross-check and restores historical Y2
  medians from the raw API bid rows, including rejected bids. All targets have API rows in `group/openings.jsonl.gz`;
  no Data Hub substitution is needed.
- The raw bid date is `bidprcDate`, not `bidprcDt`; the time is `bidprcTm`, at minute resolution, as B7 uses.
  `bid-features-2026-11-02.sqlite.notices.close_date` retains only `bidClseDate`, so **that SQLite field alone cannot
  compute minutes**. The source `bids/opnstd-notices/*.jsonl.gz` retains `bidClseDate` **and** `bidClseTm`; their
  combination restores the full deadline without assuming midnight. Exact notice orders are used and checked
  against the feature database. Y3 is unknown without a winner timestamp and a deadline; latest-minute also
  requires every bidder's timestamp. Negative submission lags remain measurable; only Y4 negatives are excluded.
- `opnstd.sqlite.versions.signed` is the normalized `cntrctCnclsDate`. Only order-0 contracts count. Links use
  `korea-label-checks.Bids.opening`, including exact order, supplier-aware lot selection and its documented fallback.
  More than one contract can map to an opening: the TSV stores the largest original contract by amount, then
  contract number, while ratings calculate Y4 from **each rated contract's own original date**. This avoids assigning
  a later, unrelated contract's signing date to a labelled contract merely because they share a target key.
  Negative Y4 values are retained in `Y4_NEGATIVE` and counted separately, never rated.

The source cache is mounted read-only in this execution sandbox: opening the requested
`~/.cache/contract-signals/korea/group/measures-y.tsv` for writing returned `OSError: [Errno 30] Read-only file system`.
Consequently the actual artifacts are under `/tmp/contract-signals-rate22/group/`: `measures-y.tsv` and
`rate22-{collusion,court,audit}.{txt,json}`. This is an output-location limitation, not a change to an indicator.
Successful build/rating commands (from the repository root, heavy jobs sequentially):

```sh
mkdir -p /tmp/contract-signals-rate22/group
python3 -I tools/korea-new-measures.py build --out /tmp/contract-signals-rate22/group/measures-y.tsv > /tmp/contract-signals-rate22/build.log 2>&1
ulimit -v 3145728
OPENBLAS_NUM_THREADS=1 python3 -I tools/korea-new-measures.py rate --group /tmp/contract-signals-rate22/group/measures-y.tsv --family collusion --json /tmp/contract-signals-rate22/group/rate22-collusion.json > /tmp/contract-signals-rate22/group/rate22-collusion.txt 2>&1
OPENBLAS_NUM_THREADS=1 python3 -I tools/korea-new-measures.py rate --group /tmp/contract-signals-rate22/group/measures-y.tsv --family corruption --court-links ~/.cache/contract-signals/korea/prec/extract/links.jsonl --json /tmp/contract-signals-rate22/group/rate22-court.json > /tmp/contract-signals-rate22/group/rate22-court.txt 2>&1
OPENBLAS_NUM_THREADS=1 python3 -I tools/korea-new-measures.py rate --group /tmp/contract-signals-rate22/group/measures-y.tsv --family corruption --court-links ~/.cache/contract-signals/korea/bai/links.jsonl --json /tmp/contract-signals-rate22/group/rate22-audit.json > /tmp/contract-signals-rate22/group/rate22-audit.txt 2>&1
```

Build checks: the TSV has **263,681 unique keys, exactly equal to `targets.tsv`**. Known values, labelled-target /
comparison-target counts (these are the union of the three families, not a family's rated contract counts):

| Measure | Labelled targets | Comparison targets |
|---|---:|---:|
| Y1 business age | 772 | 133,011 |
| Y2 median rate | 818 | 177,720 |
| Y3 minutes to deadline | 856 | 245,970 |
| Y3 latest minute | 717 | 226,567 |
| Y4 nonnegative signature lag | 894 | 262,780 |
| Y4 negative, excluded | 0 | 7 |

All 17,637 downloaded registry rows have `found=true` and `opened`; Y1's missing winners are not necessarily closed
firms, since the download covers the earlier G9 selection (all labelled openings, sampled comparisons, 2–20 bids).
The retained history loads span 2025-07-01–2026-08-31. Raw rows restore 177,459 Y2 values absent from the retained
history; 1,035 retained medians agree, and 44 differ. The raw-row median is used, because the rule includes every
known-rate bid, whereas the history has one row per business number and can mix/prune source records. Raw numeric
rates are preserved: target medians range from 0 to 999.999 %, so the measure also contains published zero/extreme
rates; no outcome-dependent cleaning or clipping was added.

**Y3 timestamp quality is a substantial limitation.** All 17,934,592 target bid rows with a submission date/time
use `bidprcDate`/`bidprcTm`; none has `bidprcDt`. There are 248,470 recovered full deadlines, all matching the
feature database's notice order and date. Nevertheless **83,323 of 246,826 known target lags (33.8 %) are negative**.
For example, labelled target `20100714653-000` opened on 2010-08-03 at 11:00 but its winner's recorded bid time is
15:09 that day (Y3 = −309 minutes). Target `20180224281-000` opened on 2018-03-06 but its winning row's
`bidprcDate` is 2018-12-19, equal to `fnlSucsfDate`, with bid rate 0 (Y3 = −414,908 minutes). A trustworthy original
submission minute is not separately available in those rows. These are the closest faithful **published-field**
lags, not verified original electronic submission times. The fixed rule does not exclude negative Y3, so they
remain in its rating; treating a selected negative range as evidence of last-moment submission would be wrong.
Y4's target lags range from 0 to 5,570 days; seven negative representative lags range from −1,820 to −1 days.
The builder peaked at 716.4 MiB RSS; outputs occupy about 9 MB before rating logs/JSON.

Hit rates are buyer-weighted; n is the number of labelled records with a known measure, before fractional label
weights. Ranges are half-open [a, b). Each control cell gives **LR [95 %]; points after the range gate**. The final
column uses bidder count for Y2/Y3, value band for Y1, and value × business type for Y4. Yes/no Y3 has no fitted
range or nested gate. A continuous range shown with 0 points is descriptive if its gate fails.

**All linked tenders (decision basis)**

| Family | Check | Labelled (cases) | Range | Hit rate labelled / comparisons | Nested gain (SE) | Value-band LR [95 %]; pts | Bidder-count LR [95 %]; pts | Deciding points |
|---|---|---|---|---|---|---|---|---|
| Collusion | Y1 YOUNG-WINNER | 581 (80) | [4070, 21214.88) d | 78.8 % / 59.0 % | -0.017 (0.018) | 1.289 [1.179, 1.395]; 0 | 1.305 [1.186, 1.433]; 0 | 0 |
| Collusion | Y2 BID-LEVEL | 583 (77) | ≥ 93.1693 % | 74.6 % / 19.2 % | 0.034 (0.040) | 3.898 [3.092, 4.987]; 0 | 2.049 [1.746, 2.431]; 0 | 0 |
| Collusion | Y3 minutes | 586 (73) | [1196, 1414) min | 12.7 % / 7.0 % | -0.012 (0.008) | 1.488 [0.921, 2.158]; 0 | 1.418 [0.855, 2.130]; 0 | 0 |
| Collusion | Y3 latest (yes/no) | 464 (68) | latest minute, ties yes | 34.4 % / 20.2 % | fixed yes/no | 1.683 [1.237, 2.220]; 6 | 0.942 [0.743, 1.145]; 0 | 0 |
| Collusion | Y4 FAST-SIGNATURE | 612 (81) | [31, 268) d | 6.1 % / 2.0 % | 0.001 (0.003) | 1.768 [0.978, 2.674]; 0 | 1.520 [0.787, 2.557]; 0 | 0 |
| Court | Y1 YOUNG-WINNER | 24 (7) | [3497.3, 15601.16) d | 96.7 % / 55.1 % | 0.086 (0.034) | 1.253 [1.098, 1.466]; 0 | 1.379 [1.166, 1.596]; 0 | 0 |
| Court | Y2 BID-LEVEL | 41 (11) | < 92.94802 % | 100.0 % / 90.0 % | -0.046 (0.042) | 1.106 [1.049, 1.177]; 0 | 1.072 [1.031, 1.141]; 0 | 0 |
| Court | Y3 minutes | 38 (12) | [96, 976) min | 72.3 % / 31.7 % | -0.019 (0.081) | 1.896 [1.374, 2.529]; 0 | 2.074 [1.609, 2.787]; 0 | 0 |
| Court | Y3 latest (yes/no) | 37 (11) | latest minute, ties yes | 11.0 % / 16.6 % | fixed yes/no | 0.708 [0.417, 1.047]; 0 | 0.780 [0.417, 1.016]; 0 | 0 |
| Court | Y4 FAST-SIGNATURE | 42 (12) | [3, 367) d | 99.3 % / 70.8 % | -0.023 (0.073) | 1.124 [1.077, 1.167]; 0 | 1.162 [1.101, 1.219]; 0 | 0 |
| Audit | Y1 YOUNG-WINNER | 185 (77) | [8882, 9399) d | 7.9 % / 2.0 % | -0.004 (0.008) | 2.140 [0.866, 3.519]; 0 | 2.582 [1.019, 4.309]; 0 | 0 |
| Audit | Y2 BID-LEVEL | 216 (87) | < 86.3595 % | 31.5 % / 16.0 % | 0.011 (0.012) | 1.363 [1.044, 1.728]; 0 | 1.896 [1.416, 2.431]; 0 | 0 |
| Audit | Y3 minutes | 250 (102) | [-192, 1721) min | 84.3 % / 67.2 % | 0.018 (0.006) | 1.162 [1.083, 1.239]; 1.8 | 1.245 [1.155, 1.331]; 2.8 | 2.8 |
| Audit | Y3 latest (yes/no) | 234 (98) | latest minute, ties yes | 23.0 % / 16.6 % | fixed yes/no | 1.342 [0.987, 1.755]; 2.7 | 1.034 [0.822, 1.284]; 0 | 0 |
| Audit | Y4 FAST-SIGNATURE | 262 (109) | [18, 51) d | 20.9 % / 12.2 % | -0.003 (0.006) | 1.380 [0.990, 1.845]; 0 | 1.467 [1.018, 2.003]; 0 | 0 |

**One per case (robustness; ranges reselected as in rate18)**

| Family | Check | Labelled (cases) | Range | Hit rate labelled / comparisons | Nested gain (SE) | Value-band LR [95 %]; pts | Bidder-count LR [95 %]; pts | Deciding points |
|---|---|---|---|---|---|---|---|---|
| Collusion | Y1 YOUNG-WINNER | 71 (71) | ≥ 4070 d | 74.6 % / 59.6 % | -0.008 (0.008) | 1.076 [0.901, 1.239]; 0 | 1.184 [1.001, 1.368]; 0 | 0 |
| Collusion | Y2 BID-LEVEL | 69 (69) | ≥ 99.18 % | 31.2 % / 3.7 % | 0.040 (0.013) | 2.637 [1.497, 4.846]; 11.2 | 3.345 [1.959, 5.255]; 15.1 | 15.1 |
| Collusion | Y3 minutes | 64 (64) | [-385, 205) min | 51.7 % / 32.6 % | -0.014 (0.009) | 1.280 [0.958, 1.621]; 0 | 1.404 [1.021, 1.811]; 0 | 0 |
| Collusion | Y3 latest (yes/no) | 59 (59) | latest minute, ties yes | 59.1 % / 20.2 % | fixed yes/no | 2.573 [1.812, 3.406]; 12 | 1.384 [1.064, 1.680]; 3.6 | 3.6 |
| Collusion | Y4 FAST-SIGNATURE | 73 (73) | [21, 268) d | 29.5 % / 5.3 % | 0.003 (0.026) | 2.232 [1.424, 3.155]; 0 | 2.666 [1.639, 3.950]; 0 | 0 |
| Court | Y1 YOUNG-WINNER | 4 (4) | [5567.6, 15601.16) d | 100.0 % / 30.5 % | 0.013 (0.257) | 1.359 [1.063, 1.848]; 0 | 1.806 [1.228, 2.307]; 0 | 0 |
| Court | Y2 BID-LEVEL | 10 (10) | < 83.34611 % | 40.0 % / 11.4 % | -0.100 (0.177) | 1.453 [0.869, 2.139]; 0 | 2.558 [1.094, 4.481]; 0 | 0 |
| Court | Y3 minutes | 10 (10) | [125, 255) min | 40.0 % / 12.3 % | -0.134 (0.209) | 1.648 [0.799, 2.689]; 0 | 1.934 [0.926, 3.083]; 0 | 0 |
| Court | Y3 latest (yes/no) | 9 (9) | latest minute, ties yes | 11.1 % / 16.6 % | fixed yes/no | 0.734 [0.476, 1.268]; 0 | 0.781 [0.476, 0.989]; 0 | 0 |
| Court | Y4 FAST-SIGNATURE | 11 (11) | [5, 367) d | 90.9 % / 48.7 % | -0.162 (0.131) | 1.168 [0.997, 1.313]; 0 | 1.244 [1.053, 1.425]; 0 | 0 |
| Audit | Y1 YOUNG-WINNER | 59 (59) | ≥ 17798 d | 15.7 % / 3.1 % | 0.001 (0.010) | 1.696 [0.691, 2.980]; 0 | 2.622 [0.961, 4.619]; 0 | 0 |
| Audit | Y2 BID-LEVEL | 66 (66) | < 86.3595 % | 38.9 % / 16.0 % | 0.018 (0.016) | 1.339 [0.975, 1.718]; 2.8 | 2.105 [1.470, 2.854]; 9 | 9 |
| Audit | Y3 minutes | 76 (76) | < 1554 min | 92.6 % / 68.3 % | 0.018 (0.012) | 1.177 [1.090, 1.251]; 2 | 1.250 [1.146, 1.331]; 2.9 | 2.9 |
| Audit | Y3 latest (yes/no) | 70 (70) | latest minute, ties yes | 25.2 % / 16.6 % | fixed yes/no | 1.479 [0.963, 2.097]; 3.7 | 0.912 [0.681, 1.171]; 0 | 0 |
| Audit | Y4 FAST-SIGNATURE | 83 (83) | [16, 90) d | 36.6 % / 15.6 % | -0.002 (0.016) | 1.561 [1.113, 2.072]; 0 | 1.849 [1.261, 2.549]; 0 | 0 |

Y4 within-business-type deciding control (same selected ranges; sparse-cell fallbacks included):

| Family | Basis | Value × type LR [95 %]; gated points | Labels falling back to a coarser control | Negative lags excluded (label / comparison) |
|---|---|---|---|---|
| Collusion | All | 1.579 [0.781, 2.569]; 0 | 0 / 612 | 0 / 2 |
| Collusion | One/case | 1.801 [1.169, 2.504]; 0 | 0 / 73 | 0 / 2 |
| Court | All | 1.149 [1.084, 1.207]; 0 | 3 / 42 | 0 / 0 |
| Court | One/case | 1.202 [0.998, 1.381]; 0 | 2 / 11 | 0 / 0 |
| Audit | All | 1.294 [0.931, 1.717]; 0 | 0 / 262 | 0 / 7 |
| Audit | One/case | 1.394 [0.993, 1.876]; 0 | 0 / 83 | 0 / 7 |

Y2 alongside the former K6 **award ≥ 95 % of reserve** check, evaluated within the Y2-known cohort. K6 still
requires a known positive reserve/amount, so its evaluable n can be smaller; this is shown, not silently treated
as identical coverage. K6 is a fixed yes/no reference, without a fitted-range gate. This comparison does not test
whether Y2 adds independent information after K6.

| Family | Basis | Y2 n; range | Y2 bidder LR [95 %]; gated pts | K6 n | K6 bidder LR [95 %]; pts | K6 value LR [95 %]; pts |
|---|---|---|---|---|---|---|
| Collusion | All | 583; ≥ 93.1693 % | 2.049 [1.746, 2.431]; 0 | 526 | 1.989 [1.678, 2.354]; 9.1 | 3.622 [2.852, 4.644]; 17.4 |
| Collusion | One/case | 69; ≥ 99.18 % | 3.345 [1.959, 5.255]; 15.1 | 53 | 1.679 [1.303, 2.101]; 6.3 | 2.659 [1.868, 3.853]; 12.2 |
| Court | All | 41; < 92.94802 % | 1.072 [1.031, 1.141]; 0 | 40 | 0.417 [0.370, 0.500]; 0 | 0.417 [0.370, 0.500]; 0 |
| Court | One/case | 10; < 83.34611 % | 2.558 [1.094, 4.481]; 0 | 9 | 0.526 [0.435, 0.667]; 0 | 0.526 [0.435, 0.667]; 0 |
| Audit | All | 216; < 86.3595 % | 1.896 [1.416, 2.431]; 0 | 178 | 0.896 [0.464, 1.350]; 0 | 0.890 [0.443, 1.419]; 0 |
| Audit | One/case | 66; < 86.3595 % | 2.105 [1.470, 2.854]; 9 | 46 | 0.641 [0.227, 1.231]; 0 | 0.646 [0.227, 1.267]; 0 |

The Y2 history/raw disagreement spot checks confirm the distinction between **every bid row** and one row per
firm: `R25BK00910881-000` has 300 raw known-rate rows from 236 firms (median 83.8135 %), versus 236 history rows
(83.6035 %). Two further spot checks likewise have 1,086 / 1,052 and 386 / 288 raw rows / firms. The lossless
decoder is not the cause of these differences. Also, 74,966 of the 83,323 negative Y3 lags have fewer than two
known rates (Y2 unknown), compared with only 3,534 of the 163,503 nonnegative lags. Published timing therefore
also tracks sparse-price/procedure records; bidder control is essential but cannot restore a missing original
submission timestamp. Peak rating RSS: collusion 749.0 MiB, court 457.6 MiB, audit 950.8 MiB, all under the cap.

- Only audit Y3 minutes earns points on the all-tenders deciding basis: **2.8**, LR 1.245 [1.155, 1.331], with 2.9 one per case. Its all-tenders range includes three hours after the deadline; the robustness range includes all earlier negative values. Given the observed award-date timestamps, this is a published-field timing association, not established last-moment bidding or leaked prices.
- Y1 earns 0 everywhere. Its selected ranges describe older firms, not young winners; court passes the range gate but has only seven labelled buyers. The G9-derived registry sample also makes coverage depend on labels and bidder count, beyond the specified value control.
- Y2 earns 0 on every all-tenders basis. Collusion has bidder LR 2.049 [1.746, 2.431] above 93.1693 %, but the nested gain 0.034 is below its 0.040 SE. One per case earns 15.1 in collusion (≥ 99.18 %) and 9.0 in audit (< 86.3595 %, the opposite end). These are unstable across the prespecified bases, not evidence to add an all-bids price score alongside K6.
- The latest-minute yes/no variant earns 0 on all-tenders bases: collusion's raw 5.6 points / value-controlled 6.0 become bidder-controlled LR 0.942 and 0 points. Its one-per-case collusion result is 3.6; court and audit stay 0. Ties and small bidder pools make an uncontrolled latest-winner rate misleading.
- Y4 earns 0 under value × business type in all three families and both bases. Its selected intervals vary from days to months, and none beats no split; procedure differences remain a plausible explanation. This work changes no site files, scoring code or adopted points.

## One index or two? 2026-11-03 (owner: "should rigging and corruption really be separate", "test it"; nothing changed)

`tools/korea-index-compare.py` scores both label families together (`prepare()`, `--family both`, contracting office:
721 KFTC-rigged tenders + 30 court-convicted ones; 21 of the 51 court tenders are also KFTC-rigged and stay in the
collusion family) under five rules: **max** (site: each index alone, the higher one), **rigging** alone, **sum** of the
two, **dedup** (one index, each check's larger points) and **pooled** (one index refitted on both families with the
site's rules: `korea-bid-controls.py` and `korea-buyer-share-size.py --family both`, outputs in
`~/.cache/contract-signals/korea/pooled-1103/`). AUC with 1,000 paired case/office bootstraps; in-sample.

Pooled points equal the bid-rigging points within 0.7 except N4 (9.1 → 10.3): 721 of 751 labels are rigging, so a
pooled fit is the rigging index. B8 (corruption 1.3) drops to 0.

| Labels | max | rigging | sum | dedup | pooled |
|---|---|---|---|---|---|
| All 751 (118 cases) | 0.796 | 0.784 (−0.011 [−0.025, 0.000]) | 0.794 | 0.785 | 0.785 |
| Rigging 721 (102 cases) | 0.803 | 0.795 | 0.800 | 0.796 | 0.795 |
| Court 30 (16 cases) | 0.602 [0.49, 0.75] | 0.504 (−0.097 [−0.192, +0.005]) | 0.613 | 0.496 | 0.505 |
| One per case, all 118 | 0.783 | 0.773 | 0.785 | 0.778 | 0.774 |
| One per case, court 16 | 0.564 | 0.523 | 0.575 | 0.515 | 0.523 |

- Rigging labels: every rule ranks them the same (differences ≤ 0.008, intervals include 0).
- Court labels: any single index (rigging, dedup, pooled) ranks them at chance; the separate corruption index (in
  effect N4 alone) lifts them to about 0.60, an interval just touching no gain with 16 cases.
- Sum ≈ max (+0.01 on court labels, not significant); max kept (no double count, simpler scale).
- First reading was "keep two indices"; owner pushed back (16 cases make corruption points hit or miss), so two
  more rules were tested (`compare2.txt`): **merged** (pooled points without B8; B12's −11 cancels only bid and price
  points) and **pooled, no clear side** (no negative points).

| Labels | max | merged | pooled, no clear side |
|---|---|---|---|
| All 751 | 0.796 | 0.794 | 0.796 |
| Rigging 721 | 0.803 | 0.805 | 0.806 |
| Court 30 | 0.602 | 0.505 (−0.097 [−0.194, +0.005]) | 0.525 |
| One per case, all 118 | 0.783 | 0.773 | 0.779 |
| One per case, court 16 | 0.564 | 0.523 | 0.562 |

- Of the 30 court labels, 16 score higher on the corruption index than on rigging; 12 of those have B12 clear (the
  win sits at the floor). The limited clear side does not recover them, so their lead comes from B8 exact floor hit
  (1.3 corruption points, chosen on these 16 cases; a win exactly at the floor is by definition B12 clear): 1.3
  points lifts them above the many comparisons at 0. The rest is N4's 10.1 against 9.1.
- So the separate corruption index's gain on court labels is a 1.3-point check fitted in-sample on 16 cases, not
  evidence for two indices. **Reading: one index** (pooled points, B8 out) loses nothing on rigging labels and only
  that in-sample gain on court ones. Whether the −11 earns its place is a separate question: dropping it costs no
  AUC anywhere here, but AUC ignores the top of the ranking the −11 was meant to clean.

## Cover-bid digits Z1, Z2 and out-of-region winner Z3, 2026-11-03 (plan section fixed 16:00; research, nothing adopted)

`tools/korea-cover-measures.py` (Sol; build streams all 18,312 bid day files twice, peak 714 MiB; outputs
`/mnt/data/contract-signals/korea-z/`, the tool refuses to write under the Korea cache). 263,681 target keys =
targets.tsv. Firms with ≥ 50 losing bids: about 222,700 (Z1) and 220,200 (Z2). Known values, labelled / comparison
targets: Z1 576 / 110,982, Z2 574 / 110,883, Z3 56 / 26,461.

| Family | Check | Labelled | Best raw interval: labelled vs comparisons, LR | CV range, nested gain (SE) | Bidder-count LR (deciding) | Points |
|---|---|---|---|---|---|---|
| Collusion | Z1 Benford | 435 (80 offices) | **low** percentile < 0.69: 59 % vs 33 %, 1.71 | < 0.83, −0.007 (0.015): not accepted | 1.16 | 0 |
| Collusion | Z2 last digits | 433 | **low** < 0.69: 47 % vs 13 %, 3.26 | < 0.98, −0.005 (0.025): not accepted | 1.12 | 0 |
| Court | Z1 / Z2 | 40 (14 offices) | none above 1.5 | not accepted | 1.16 / — | 0 |
| Audit | Z1 / Z2 | 122 (67 offices) | low Z1 1.33; Z2 [0.33, 0.66) 1.82 | not accepted | 1.25 / 1.39 | 0 |
| Collusion | Z3 outside region | 12 (6 offices) | 0 % vs 9.7 % | fixed category | — | 0 (too few) |
| Court | Z3 | 12 (8 offices) | 40 % (5) vs 11.6 %, 1.83 [0.85, 2.92] | fixed category | — | 0 (too few offices) |
| Audit | Z3 | 32 (25 offices) | 4 % (1) vs 9.9 %, 0.57 | fixed category | — | 0 |

- Z1 and Z2 point the **opposite** way to the plan (high deviation = suspicious): rigged tenders' losing bidders
  deviate *less* than others. The tender value is the highest percentile among its losing bidders, which rises
  with the number of bidders; rigged tenders have few (BC2), so the raw contrast is mostly bidder count, and under
  the bidder-count control the LR falls to 1.1–1.2 with no accepted range. Cover bids in Korea are not hand-made
  numbers in a way digits can see: bids are a rate times the base amount, and firms use bidding software.
- Z3: the court lead (5 of 12 convicted tenders won by a firm outside the eligible provinces) rests on 8 offices,
  below the 10-office minimum. The moved-firm check found 0 moves in every family, which says only that the supplier
  region is one current value per firm in the data (every contract carries the same region), so it cannot detect a
  move; about 10 % of restricted comparisons read as outside, more than lawful restrictions allow, so part of Z3 is
  firms that moved or registered branches, as the plan warned.
- Conclusion: no points for Z1–Z3. Z3 on court cases is worth retesting if more court links arrive.

### Z on the pooled labels (rigging + court), 2026-11-04 (research, nothing adopted)

Since the site runs one index fitted on both families (2026-11-03), the Z checks were rerated with `--family both`
(`tools/korea-cover-measures.py` now accepts it; output `/mnt/data/contract-signals/korea-z/both.txt`). Z1, Z2: 0
points (no accepted range). Z3 passes the 10-office minimum on the pooled set: 5 / 24 labelled (14 offices) vs 10.1 %
(930 / 12,953, 103 offices), LR 1.68 [0.65, 2.93], value-controlled 2.9 points (bidder-controlled 6.2). Not adopted:
all 5 hits are court tenders from 2 cases (one per case: 2 / 6, too few), rigging labels are 0 / 12 and audit labels
1 / 32 (LR 0.57, the opposite way), and the supplier region is the firm's current one.

## Old labels (1995–2009 contracts) and the most natural cover bidder, 2026-11-04 (research, nothing adopted)

Owner 2026-11-04: "its fine if theyre old. more data is always good". The calibration (`korea-label-checks.py`
prepare/scan, `korea-new-measures.py` original_scan, `korea-cover-measures.py` Z3 representatives) now reads
`opnstd-pre2010.sqlite` next to `opnstd.sqlite` (versions in both, 1,704, kept once); both matchers read both.
KFTC matcher fix found on the way: KEPCO's own notice numbers collide with old KONEPS ones, so a pre-2010
notice-number link whose named buyer agrees with none of the rows needs a name overlap ≥ 0.8 (removed 3 false links;
2010+ links unchanged). Bids exist from 2008-07, so older labels have unknown bid checks.

- KFTC: 1,087 → 1,220 linked tenders (+133, all 2008–09; 740 → ~830 notices). Still unmatched: undated tenders
  and buyers outside KONEPS. Court: 70 → 102 linked contracts (30 new, all checked by eye: the 2007–09 KONEPS
  bid-manipulation fraud cases in 봉화군/상주시/안동시/성북구, NGII map-survey rigging, an education-office bribe).
- Decision set: 848 labelled (807 rigging, 41 court) in 128 cases, was 751 (721, 30) in 118.
- Pooled refit (`~/.cache/contract-signals/korea/pooled-1104/`), site rule columns, site points in brackets:
  BC2 10.2 (11.7), BV1 8.5 (8.6), B12 6.2 (6.6), K7 3.3 (3.0), B5 4.0 (6.6), B8 0.4 (0), N4 10.7 (10.3),
  G3 6.8 (7.0), G4 11.8 (11.4). Site index on the 807 rigging labels: AUC 0.785 (0.795 on the old set), one per
  case 0.804.
- Z rebuild (`/mnt/data/contract-signals/korea-z-1104/`, 266,395 targets; Z1/Z2 known for 629 labels, Z3 for 89).
  New Z1-MOST-NATURAL / Z2-MOST-NATURAL = the minimum firm percentile among T's losing bidders ("too natural",
  owner). Rigged tenders sit in the HIGH ranges of the minimum (their most natural bidder is less natural), the
  mirror of the maximum's low ranges: few bidders raise a minimum and lower a maximum. Under the bidder-count control
  every Z1/Z2 version (max and min) is 1.03–1.15 on the decision basis, no range accepted: 0 points. No sign of
  cover bids made "too natural"; digits follow bidder count only.
- Z3 out-of-region: court 6 / 17 (12 offices) vs 10.5 %, value-controlled 6.1 points, but one per case 1 / 3 (the
  hits are a few cases' tenders); rigging 0 / 40 (LR 0.46); audit 1 / 32; pooled (the site's basis) 6 / 57, 1.4
  points. Not adopted: rests on two or three court cases, contradicted by rigging and audit, and the supplier region
  is the firm's current one.

## Term extension, notice changes, advance specs: E1, H1, H2, S1–S4, 2026-11-07 (plan section fixed 2026-11-04 15:30; research, nothing adopted)

Measures from `tools/korea-e-measures.py build` (`group/measures-e.tsv`), rated with `tools/korea-e-measures.py rate`
(the Y1–Y4 machinery: one CV-chosen range, value-band control deciding; S1 within business type; S1, S4 fixed yes/no).
Full output: [korea-e-measures-results.json](korea-e-measures-results.json). V1, V2 are rated in the next
section; L1–L4 further below.

Implementation notes, decided without seeing any rate: E1 reads the contract-info day files directly (a full contracts
table needs more than 16 GB to build); the winner's contract for T's notice, largest if several. A spec belongs to T
through the announcement's `bfSpecRgstNo` or the spec's notice list; the open-standard notices carry no spec number.
S2 is unknown when the comment deadline is the placeholder 1900-01-01. H2 changes made after the deadline are kept
apart and not rated (as Y4's negative lags). S4's winner name comes from the bid result rows of the opening day.

Labelled tenders with a value (decision basis, all linked tenders; one-per-case in brackets where it differs):

| Check | Rigging | Court | Audit | Points |
| --- | --- | --- | --- | --- |
| E1 term extended | 100 | 20 | 158 | none: no range passes the nested gate in any family |
| H1 notice changes | 656 | 61 | 262 | none: 99.7 % of comparisons have 0–1 changes, labels the same |
| H2 late change | 6 | 0 | 11 | not rated (fewer than 10 labelled buyers) |
| S1 no advance spec | 277 | 1 | 225 | none: labels have a spec *more* often (rigging 20 % vs 55 %, audit 52 % vs 65 %) |
| S2 comment window | 244 | 1 | 115 | none: narrow ranges around 5–7 days, not accepted |
| S3 objections ≥ 1 | 244 | 1 | 115 | **audit 6.8** (33 % vs 12 %, LR 2.4 [1.6, 3.3]; one per case 4.6); rigging none |
| S4 objector won | 27 | 1 | 46 | **rigging 4.1** (6/27 vs 8.4 %, 14 buyers; one per case 0/4); audit none |

Reading: the court family has almost no coverage (its cases are mostly before 2016, when the spec links start, and
outside the change sample). S3 is the one solid result: specs that drew an objection are about 2.4 times as common
among audited contracts, and it holds one per case. S4's rigging points rest on 6 tenders and are 0 one per case.
S1 runs the other way (labelled tenders are more often preceded by a spec), so a missing spec is not a
warning sign here. Nothing goes on the site without the owner.

## Firm size against the contract: V1, V2, 2026-11-08 (plan section fixed 2026-11-04 15:30; research, nothing adopted)

Measures from `tools/korea-e-measures.py build-v` (`group/measures-v.tsv`), rated with `rate --only V1,V2` (same
machinery). Employees come from the full supplier registry (`group/registry/registry.jsonl`, 912,221 firms, all 563
registration months, fetched 2026-11-04; 793,741 with an employee count above 0). Full output:
[korea-v-measures-results.json](korea-v-measures-results.json).

Implementation notes, decided without seeing any rate: the amount is `totCntrctAmt`, else `thtmCntrctAmt` (multi-year
contracts often give only this year's amount). An employee count of 0 is treated as unknown (the registry uses 0 for
"not entered", e.g. public bodies). V1 is a percentile among all contract-info contracts (latest change of each) of the same kind and
signing year, each taken with its lead firm. V2 counts the winner's other works and services contracts running on T's
signing date (goods contracts carry no completion date) and is a percentile among the targets of the same kind and
year, not among all contracts as the plan says (the 265k comparisons are the market sample). Employees are today's
registry value, so firms that grew read as larger then.

Labelled tenders with a value: V1 rigging 615, court 43, audit 254; V2 rigging 371, court 43, audit 241.

| Check | Rigging | Court | Audit |
| --- | --- | --- | --- |
| V1 contract per employee | none: CV range [9, 26) not accepted (one per case none) | **3.7** in [81, 99), 13 cases, 20 buyers (one per case 0) | **1.8** in [95, max): 25 % vs 9 %, raw LR 2.6, value-controlled LR 1.23 (one per case 0.7) |
| V2 other work per employee | none | none | none: [85, max) 38 % vs 19 %, not accepted by the nested gate |

Reading: a large contract for a small firm is more common among audited contracts (raw LR 2.6), but most of that is
the contract amount itself: within value bands the ratio falls to 1.23, so it keeps 1.8 points. The court result rests
on 13 cases and is 0 one per case. V2 points the expected way in the audit family but does not pass
the gate. Nothing goes on the site without the owner.

## Spec document properties: SPEC-AUTHOR, SPEC-TEMPLATE, 2026-11-08 (ideas of 2026-11-06, definitions fixed before rating; research, nothing adopted)

Document properties of the 2.28M advance-spec files (author, last saved by, company, title, creation time; archive
members separately) were taken from the spec-text records by `tools/korea-spec-meta.py` (2,258,877 documents with
properties). Measures from `tools/korea-e-measures.py build-spec` (`group/measures-spec.tsv`), rated as yes/no checks
with the same machinery. T's specs as for S1–S4 (notices from 2016). Full output:
[korea-spec-meta-results.json](korea-spec-meta-results.json).

- SPEC-AUTHOR: a name property equals the registry name of a bidder of T (firm-name normalisation of the KFTC
  matcher), or holds a bidder's business number. A first build matched empty business numbers; fixed before rating.
- SPEC-TEMPLATE: a document's creation second is shared by documents of 2–5 distinct buyers (6 or more = a stock
  template).

| Check | Rigging | Court | Audit |
| --- | --- | --- | --- |
| SPEC-AUTHOR | 0/236 labelled vs 0.4 % of comparisons: none | 1 labelled: not rated | 0/111 vs 0.3 %: none |
| SPEC-TEMPLATE | 25 % vs 38 %, reversed: none | 1 labelled: not rated | 28 % vs 32 %: none |

Reading: a bidder's name sits in the properties of 338 of 109,901 comparison tenders' specs (e.g. `(주)링네트`,
`한국산전(주)`: the document passed through a firm), but in none of the 348 labelled ones, so the check finds nothing
the labels confirm. Shared creation times are common (a third of tenders) and no more common among labels. Neither
earns points. Nothing goes on the site without the owner.

## Procurement plans: L1–L4, 2026-11-08, rerun 2026-11-11 with works plans (plan section fixed 2026-11-04 15:30; research, nothing adopted)

Measures from `tools/korea-e-measures.py build-l` (`group/measures-l.tsv`), rated with `rate --only L1,L2,L3,L4`
(`tools/runs/korea-l-rerun-1111.sh`; the 2026-11-08 outputs are kept as `/mnt/data/contract-signals/korea/l-*-1108.*`).
Plans: goods, services, works and foreign plans for every month 2002-01 to 2026-11 (1.72M plan lines naming a notice,
the lists start in 2016). The first run (2026-11-08) had no works plans after 2005-03, because the plans service
answered 504; they arrived on 2026-11-10, so works tenders are now in L1–L4. Full output:
[korea-l-measures-results.json](korea-l-measures-results.json).

Implementation notes, decided without seeing any rate: L1 counts a buyer-year only when the same buyer has a
plan-linked notice of the same kind that year; L2 uses the notice's `presmptPrce` over the summed `sumOrderAmt` of T's
plan lines (the award-amount fallback is left out); L4 counts distinct notice numbers on T's plan lines.

Labelled tenders with a value (rigging / audit): L1 272 / 225, L2 64 / 142, L3 57 / 30, L4 74 / 142. Court: 1 each, not rated.

| Check | Rigging | Audit |
| --- | --- | --- |
| L1 no plan | none: reversed, LR 0.81 [0.66, 0.95] within business type (11-08: also reversed) | none: 0.90 [0.59, 1.20] |
| L2 price ÷ plan | none: range not accepted | **6.4**: the point 0.9091 (price = plan net of VAT), gate accepted (gain 0.0105, SE 0.0053), LR 1.85 [1.12, 2.70] within value bands, 76 buyers; one per case not accepted (11-08: not accepted) |
| L3 open plan, closed tender | none: reversed, 0.63 [0.42, 0.93] | none: reversed, 0.77 |
| L4 plan line with several notices | **6.8**: 8.8 / 3.9 expected, LR 1.84 [1.25, 2.65], 21 buyers (11-08: 3.1); one per case 2/9, too few | 0 (LR 1.13 [0.65, 1.68]); one per case 1.6 |

Reading: with works tenders in, L4 (a plan line that lists several notices, a possible split) doubles to 6.8 in rigging,
but still rests on 21 buyers and cannot be checked one per case. L2's single point 0.9091 (the estimated price is the
planned amount net of 10 % VAT, so the price did not move after planning) now passes the nested gate in the audit
family at 6.4. That point is the draft L5 of 2026-11-09, found on these same audit labels, so this pass is not
independent evidence: the rigging family (LR 1.59, not accepted) and the draft's own test remain the real check. L1 and
L3 still run the other way. Nothing goes on the site without the owner.

## Resampling by case, 2026-11-09 (owner asked for a before/after; trial, nothing adopted)

The uncertainty step behind every Korean point (10 x log2 of the LR at the 25th percentile) resamples buyers. A cartel
case often spans many buyers, so that step treats one case as many independent units. The trial redraws labelled rows
by case and comparisons by buyer (`CASE_RESAMPLE=1`, off by default; `tools/runs/korea-case-resample-1108.sh` and
`-pooled-1109.sh`, table `tools/korea-case-trial-table.py`, outputs `/mnt/data/contract-signals/korea/case-trial/`).
The likelihood ratios themselves are unchanged (every point estimate is identical in the two runs); only the width of
the interval, and so the 25th percentile, moves. "Rerun, by buyer" is today's code and data with the old resampling.

### Site checks: rigging and court labels pooled (the points on the site)

| Check | On the site | Rerun, by buyer | By case | Change |
|---|---|---|---|---|
| BC2 exactly two bids | 11.7 | 10.2 | 8.3 | -1.9 |
| BV1 one valid bid of several | 8.6 | 8.5 | 5.5 | -3.0 |
| B5 large first gap | 6.6 | 4.0 | 4.3 | 0.3 |
| B12 win above the floor | 6.6 | 6.2 | 5.0 | -1.2 |
| K7 award near reserve | 3.0 | 3.3 | 2.7 | -0.6 |
| B8 exact floor hit | 0.0 | 0.7 | 0.0 | -0.7 |
| G3 buyer share | 7.0 | 6.8 | 0.9 | -5.9 |
| G4 concentration | 11.4 | 11.8 | 10.0 | -1.8 |
| N4 supplier dependence | 10.3 | 10.7 | 6.2 | -4.5 |
| K5 restricted competition | 0.0 | 0.0 | 0.0 | 0.0 |
| B4 low bid dispersion | 0.0 | 0.0 | 0.0 | 0.0 |
| B7 same-minute bids | 0.0 | 0.0 | 0.0 | 0.0 |

### The same site checks, each label family alone (controls only; G3, G4, N4 were run pooled)

| Check | Rigging, by buyer | by case | Corruption, by buyer | by case |
|---|---|---|---|---|
| BC2 exactly two bids | 10.1 | 8.3 | 0.0 | 0.0 |
| BV1 one valid bid of several | 8.3 | 5.1 | 0.0 | 0.0 |
| B5 large first gap | 5.4 | 5.7 | 0.0 | 0.0 |
| B12 win above the floor | 6.3 | 5.0 | 0.0 | 0.0 |
| K7 award near reserve | 3.4 | 3.0 | 0.0 | 0.0 |
| B8 exact floor hit | 0.0 | 0.0 | 2.0 | 1.6 |
| K5 restricted competition | 0.0 | 0.0 | 0.0 | 0.0 |
| B4 low bid dispersion | 0.0 | 0.0 | 0.0 | 0.0 |
| B7 same-minute bids | 0.0 | 0.0 | 0.0 | 0.0 |

### Range checks, value-controlled (research)

| Measure | Family | By buyer | By case |
|---|---|---|---|
| FLOOR-GAP | collusion | 17.9 | 17.9 |
| PRICE-RATIO | collusion | 16.8 | 16.4 |
| BUYER-SHARE | collusion | 0.6 | 0.0 |
| SUPPLIER-DEPENDENCE | collusion | 2.3 | 1.7 |
| FLOOR-GAP | corruption | 14.8 | 13.3 |
| PRICE-RATIO | corruption | 2.1 | 1.4 |
| BUYER-SHARE | corruption | 0.9 | 0.8 |
| SUPPLIER-DEPENDENCE | corruption | 1.2 | 1.1 |

### New measures, not on the site (only those with points either way)

| Measure | Labels | By buyer | By case |
|---|---|---|---|
| S4-OBJECTOR-WON | rigging | 4.1 | 2.2 |
| S3-OBJECTIONS | audit | 6.8 | 6.6 |
| V1-CAPACITY | court | 3.7 | 3.7 |
| V1-CAPACITY | audit | 1.8 | 1.9 |
| L4-PLAN-SPLIT | rigging | 3.1 | 2.7 |

40 of 45 measure-label pairs have no points either way.

Reading: resampling by case widens the intervals, and G3 and N4 lose most (G3 LR 1.69, interval [1.44, 1.96] by buyer
and [0.74, 3.08] by case). Their result depends more on which cases are drawn. B5 hardly moves. "On the site" is the
fit of 2026-11-03; the rerun by buyer also includes the labels added 2026-11-04, as in that day's pooled refit. Nothing on the site changes without the owner.

### Placebo test of the resampling methods, 2026-11-09 (owner: more testing; trial, nothing adopted)

`tools/korea-case-placebo.py`, 500 repeats per setting, raw rates without value or type controls, output
`/mnt/data/contract-signals/korea/case-trial/placebo.json`. Fake cases copy the real cases' sizes and office spread and
are built from comparisons: one firm's tenders, or runs of neighbouring tenders per office. Known effects are added
per fake case. Method "together" draws cases and offices jointly, keeping the labelled-comparison pairing.

Average over the five checks where the fake cases are truly neutral (mean LR 0.89–1.12 in both kinds: BC2, BV1, B5, B8, K7)
and both kinds of fake case:

| | By buyer (today) | By case (trial) | Together |
|---|---|---|---|
| No true effect: gets points (a 25th percentile aims at 25 %) | 23 % | 19 % | 9 % |
| True 2 points: gets points | 45 % | 40 % | 25 % |
| True 5 points: gets points | 74 % | 71 % | 57 % |
| True 5 points: mean points given | 2.4 | 2.1 | 1.4 |

Reading: "together" rejects most noise but loses too many real small effects. By buyer is close to its 25 % target.
Not settled: G3, G4, N4 and B12 cannot be judged, because their fake cases are not neutral (mean LR 0.21–0.53 or
1.27–1.37 for G3 and N4). And on the real labels by case cut far more than on these fakes (BV1 by 3.0 points), so real cases
differ more from one another than the fake ones do; the test may understate how much by-buyer resampling overstates.

### Matched placebo, 2026-11-09 (same day; supersedes the first placebo for choosing a method; nothing adopted)

`tools/korea-case-placebo.py test2`, 500 repeats per setting, output `case-trial/placebo2.json`. Each real label keeps its
real office and case; its hit is simulated from that office's own comparison rate × effect × a case factor whose spread is
the check's real between-case spread (0.08–1.49). Neutral for all nine checks (mean LR 0.91–0.97 with no effect). Raw rates,
no value or type control. Added effects land below their nominal size (nominal 5 points: mean LR 1.19, about 2.5 points,
because of shrinkage and rates near 1), so read them as "small" and "smaller". The first placebo's labels are affected too.

All nine checks, real spread (share given points / mean points):

| Effect | By buyer, 25th pct (today) | By buyer, 35th | By buyer, median | By case (trial), 25th |
|---|---|---|---|---|
| None | 21 % / 0.35 | 27 % / 0.48 | 35 % / 0.70 | 8 % / 0.14 |
| Nominal 2 | 38 % / 0.72 | 45 % / 0.94 | 55 % / 1.26 | 18 % / 0.31 |
| Nominal 5 | 67 % / 1.72 | 73 % / 2.06 | 80 % / 2.54 | 40 % / 0.90 |

Reading: by buyer stays near its target even at twice the real spread (18 %). The trial's by-case resampling is far too harsh for
G3 and N4: with an added effect they earn points 0 % of the time against 65 % and 81 % by buyer, so their collapse on
the real labels is mostly the broken pairing of labels and comparisons. Loosening the percentile adds false points and kept points in about
equal measure. Limits: simulated hits, raw rates, and nothing here tests whether detected cases resemble undetected rigging.

## BV1: 0 valid bids treated as unknown (2026-11-09)

A count of 0 valid bids is a gap in the opening data, so those tenders are no longer read as clear (`tools/korea-label-checks.py`; comparisons 145,086 → 142,655, labelled 672 → 657 for collusion). No material change: collusion points 10.4 → 10.3 and 11.2 → 11.2 by case, 10.4 → 10.6 and 14.2 → 14.1 by buyer; corruption stays at no points. Points in the refresh patch stand. Logs: `/mnt/data/contract-signals/korea/bv1-fix/`.

## Floor bands, bid-count bands and two merges, 2026-11-09 run, written up 2026-11-10 (plan section fixed 2026-11-09; research, nothing adopted)

Run `tools/runs/korea-bands-1109.sh`: `tools/korea-bid-controls.py --family both` (pooled rigging + court labels, 848
labelled rows, 481,031 comparisons, buyer resampling, 25th percentile, MIN_BUYERS 10), then the matched placebo
(`tools/korea-case-placebo.py test2`, 500 repeats, raw rates). Outputs `/mnt/data/contract-signals/korea/case-trial/`
(`bands-both.{txt,json}`, `placebo-bands.json`, `bands-placebo.txt`). Points on each band's deciding basis from the plan;
an LR below 1 is read at the 75th percentile (`lr_q75`) for negative points.

| Check | Basis | Labelled / expected | LR [95 %] | Points |
| --- | --- | --- | --- | --- |
| F1 exact at the floor | competition state × value × type × period | 11.0 / 11.7 | 0.95 [0.61, 1.23] | 0 |
| F2 close to the floor | same | 8.1 / 47.5 | 0.24 [0.15, 0.33] | **−19.2** |
| BID-COUNT 1 | value × type × period | 1.8 / 12.5 | 0.20 [0.09, 0.41] | **−19.5** |
| BID-COUNT 2 (BC2 today) | same | 64.9 / 28.6 | 2.18 [1.72, 2.74] | 10.2 |
| BID-COUNT 3 | same | 16.1 / 16.9 | 0.96 [0.60, 1.34] | 0 |
| BID-COUNT 4–5 | same | 25.9 / 24.2 | 1.06 [0.73, 1.46] | 0 |
| BID-COUNT 6–10 | same | 18.7 / 19.6 | 0.96 [0.63, 1.35] | 0 |
| BID-COUNT 11+ | same | 14.6 / 49.1 | 0.34 [0.23, 0.45] | **−14.0** |
| M1 contract changed (G5 or UA-C11) | value × type × period | 19.3 / 22.1 | 0.88 [0.62, 1.17] | −0.4 |
| M2 coordinated bids (B4 or B7) | two bids × value × type × period | 20.2 / 13.9 | 1.40 [1.01, 1.92] | **3.4** (75 buyers) |

Placebo (real between-case spread, no true effect; by buyer, the site's method; target 25 % for a 25th percentile):

| Check | Mean LR, no effect | Positive points: share / mean | Negative points: share / mean |
| --- | --- | --- | --- |
| F1 | 0.79 | 21 % / 0.7 | 70 % / −4.5 |
| F2 | 0.71 | 4 % / 0.0 | 86 % / −4.6 |
| M1 | 0.95 | 26 % / 0.6 | 48 % / −1.5 |
| M2 | 0.98 | 21 % / 0.4 | 36 % / −0.9 |
| BID-COUNT 1, 3, 4–5, 6–10 | 0.85–0.95 | 10–20 % / 0.2–0.5 | 41–58 % / −1.2 to −2.4 |
| BID-COUNT 11+ | 0.43 (fakes not neutral) | 0 % | 100 % / −12.1 |

Reading:

- **Positive side passes.** M2 earns 3.4 points, and its placebo false-point rate (21 %, mean 0.4) is on target. The
  merge beats either part alone (B4 and B7 earn 0 under controls, 1.1 and 2.7 raw). BC2 keeps its 10.2. F1 (exact floor) earns 0, so B8's
  0.7 goes, as the plan says. M1 earns nothing, as G5 and UA-C11 did not.
- **Negative side does not pass the placebo as specified.** With no true effect, the 75th-percentile rule gives negative
  points to 36–86 % of fake label sets (target 25 %), because the shrunk LR of a check with a high comparison rate
  sits below 1 by construction (no-effect mean LR 0.71–0.95). The real F2, BID-COUNT 1 and 11+ LRs (0.20–0.34) are
  far beyond that noise (placebo mean −4.6 against −14 to −19.5), so the direction is real, but the size is not
  calibrated. BID-COUNT 11+'s fakes are not neutral (mean LR 0.43), so its placebo says nothing.
- **F2 overlaps B12.** F2 (0.01–1.01 points above the floor) and B12 (≥ 1.01, +6.6 on the site) are two sides of the
  same gap. Giving F2 −19 while B12 keeps +6.6 counts one fact twice. Use one or the other.
- **Single bids.** BID-COUNT 1 at −19.5 says single-bid tenders are rarely rigged (a cartel needs cover bids), which
  fits B1's 0. As a negative it would push every single-bid tender down in the rigging index. Its value in the
  corruption index is a separate question, outside this family.

Proposal for the owner (nothing changed on the site): adopt M2 at 3.4 in place of B4 and B7, drop B8. Keep negative
points off until the counter-range rule is recalibrated against the placebo (for example the 90th percentile, or
subtracting the placebo's no-effect mean), and then choose between F2 and B12's clear side rather than scoring both.

## Early termination UA-C14, 2026-11-10 (plan section fixed the same day; research, nothing adopted)

`tools/runs/korea-c14-1110.sh`: `tools/korea-bid-controls.py --family both --checks UA-C14,UA-C13` (pooled rigging +
court, 794 labelled contracts at 152 buyers, buyer resampling). Output `/mnt/data/contract-signals/korea/c14/`.
UA-C14 is a cut of the total amount below 90 % of the original within two years (Korea has no termination field).

| Check | Value × type × period | LR [95 %] | Points |
| --- | --- | --- | --- |
| UA-C14 early termination | 1.7 labelled hits / 5.2 expected (buyer-weighted) | 0.37 [0.08, 0.83] | 0 |
| UA-C13 any amount cut (for reference) | 13.4 / 17.4 | 0.79 [0.48, 1.14] | 0 |

Reading: deep cuts are rarer among rigged and convicted contracts than expected, not more common; a cartel's or a
bribed winner's contract is delivered in full. No points, and no negative points (the plan rules them out for this
check). Audit family (Board of Audit findings, `tools/korea-label-checks.py --family corruption --court-links
bai/links.jsonl`, `c14-audit.txt`, raw rates): decision rule (all linked tenders) 2 % (16/691, 214 buyers) vs 2 % of
comparisons, LR 0.74 [0.34, 1.20], no points; one per case 3 % (4/151) vs 2 %, LR 1.11 [0.25, 2.27], no points.

## Shopping-mall second-stage call-offs: MAS-PRICE, MAS-STEER, 2026-11-10 (plan section fixed the same day; research, nothing adopted)

`tools/korea-mas-measures.py`, output [korea-mas-measures-results.json](korea-mas-measures-results.json). Universe:
1,557 second-stage MAS delivery requests in the five pipe and manhole classes, 2010–2016; **572 of them (37 %) are
KFTC-labelled rigging** from 3 cases, so the comparison pool is itself partly rigged, as the plan feared.

| Measure | Known (labelled / comparisons) | Medians | CV range | Gate | Points |
| --- | --- | --- | --- | --- | --- |
| MAS-PRICE (unit price ÷ product-year median) | 224 / 385 | 1.002 / 1.000 | [0.952, max): 99.9 % vs 82.5 % | not accepted (gain 0.019, SE 0.038) | 0 |
| MAS-STEER (supplier's share of the buyer's class-year) | 363 / 598 | 0.19 / 0.38 | [0.30, 0.48): 6.3 % vs 2.4 % | not accepted (gain −0.029) | 0 |

Reading: rigged call-offs sit at the product's going price, and the going price is largely the cartel's own, so a
price comparison within these classes cannot see them. Rigged winners hold a *smaller* share of a buyer's purchases
(rotation), the opposite of steering. One per case has 0–2 labels with a value, too few to rate. MAS-SPLIT and
MAS-BUNCH stay untested: no labels below the second-stage threshold exist.

### Out-of-country check on Ukraine, 2026-11-10 (plan: untested-checks-plan.md, same day; research)

`tools/ukraine-band-checks.py`, full tables in [ukraine-band-checks.md](ukraine-band-checks.md). Ukrainian AMCU bid
rigging (2,716 tenders, 1,145 buyers) and court convictions (249 tenders, 142 buyers), raw buyer-weighted rates (Ukraine's
method, no value or type control). M2 = K4 (two bids < 10 minutes apart) or K5 (3+ bids, CV < 3 %): Ukraine's versions of B7 and B4, not identical.

| Korean result | Ukraine, AMCU rigging | Ukraine, convictions | Replicates? |
| --- | --- | --- | --- |
| M2 coordinated bids +3.4 | 2+ offers: LR 1.08 [1.02, 1.15], 0.9 points; one per case 1.00, 0 | 0.94, 0 | **weakly at best.** Only with single-bid tenders left in (4.6) does it look strong, and that is the bid count, not the bids |
| BID-COUNT 1 −19.5 | LR 0.06 [0.03, 0.09]: 1 % of rigged tenders vs 24 % | 1.23 [0.99, 1.50]: *more* single bids among convictions | **yes for rigging, opposite for corruption** |
| BID-COUNT 11+ −14.0 | 11 tenders on each side: no information | 3 and 2 tenders: no information | untestable (Ukraine has almost no 11+ tenders) |
| BID-COUNT 3 to 10: about 0 under controls | 1.2–2.1, 2–10 points raw | about 1 | not comparable: Korea's raw rates also showed 1.4–1.7; the controls took them away |

Reading: the single-bid negative is real and general for **rigging** (two countries, both huge effects) and must not
touch the corruption index, where single bids point the other way. M2's +3.4 does not clearly carry over, so treat it
as possibly Korea-specific (or tuned to Korea's definitions) and keep it small or wait.

## M2 on the frozen 20 % case holdout, 2026-11-11 (plan section fixed the same day; research, nothing adopted)

`tools/runs/korea-holdout-m2-1111.sh`: `tools/korea-bid-controls.py --case-folds 5` (case id sha256 mod 5, fold 0 =
frozen holdout; comparisons whole). Deciding basis two bids × value × type × period, pooled rigging + court. Outputs
`/mnt/data/contract-signals/korea/holdout/`.

| Labelled set | M2 LR [95 %] | Points | Buyers / cases |
| --- | --- | --- | --- |
| All (Nov 9) | 1.40 [1.01, 1.92] | 3.4 | 75 / 128 |
| Folds 1–4 (working set) | 1.35 [0.95, 1.84] | 2.7 | 69 / 99 |
| **Fold 0 (holdout)** | **1.34 [0.81, 2.01]** | 0 (8 buyers, under MIN_BUYERS) | 8 / 24 |
| Folds 1, 2, 3, 4 | 1.48, 0.85, 1.36, 1.17 | 3.5, 0, 2.1, 0 | |
| Board of Audit labels (never seen), all / fold 0 | 0.71 [0.38, 1.11] / 0.86 | 0 | 70 / 155 |

B4 and B7 alone stay near 1 in every fold (B4 0.66–1.25, B7 0.57–1.44).

Reading: **passes the fixed rule.** Fold 0's LR (1.34) matches the working set's (1.35), and 4 of 5 folds are above 1, so
the effect is not carried by a few cases. It is small and the holdout is thin (8 buyers): the holdout confirms the
direction, not the size. Audit findings show no M2 effect, as expected for non-rigging labels. Ukraine (above): weak
(1.08 on AMCU labels). Taken together: a small, consistent rigging signal in Korea; the cautious size is the working
set's 2.7 rather than 3.4.

## The 10-buyer minimum and the 10-buyer prior, measured, 2026-11-11 (plan section fixed the same day)

`tools/runs/korea-small-placebo-1111.sh` → `tools/korea-case-placebo.py small` (18 checks, 500 draws of G real labelled
offices, simulated hits at the real between-case spread, buyer resampling, 25th percentile, no minimum). Outputs
`/mnt/data/contract-signals/korea/case-trial/placebo-small-{main,bands}.{json,txt}`. Median over checks, prior 10:

| Labelled buyers | 3 | 5 | 8 | 10 | 15 | 25 | 50 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| No effect: share given points (mean) | 5 % (0.1) | 7 % (0.1) | 8 % (0.1) | 9 % (0.2) | 12 % (0.2) | 14 % (0.2) | 16 % (0.2) |
| True +3: share kept (mean) | 6 % (0.1) | 9 % (0.2) | 13 % (0.2) | 16 % (0.3) | 19 % (0.4) | 26 % (0.5) | 33 % (0.8) |
| True +6: share kept (mean) | 9 % (0.2) | 14 % (0.3) | 20 % (0.4) | 22 % (0.6) | 29 % (0.8) | 39 % (1.1) | 48 % (1.5) |

Reading:

- **The minimum did nothing useful.** False points get rarer as the buyer count falls (5 % at 3 buyers against 16 %
  at 50), all under the 25 % target; no check exceeds 25 % at any size (worst: K7 and F2 at 16–18 %). Buyer
  resampling is cautious at small samples, not reckless. `MIN_BUYERS` is now 2 in `tools/propose-indicator-points.py`
  (one buyer cannot be resampled); the tools that read it follow. A scan of the saved results finds no deciding-basis
  points it was blocking (the gated entries are halves, sub-bands or one-per-case robustness rows); M2 on the
  holdout fold goes from 0 to 2.2.
- **The prior only shrinks sizes.** It never changes whether a check gets points, only how many: prior 0 against 10
  adds about 0.1 mean false points and 0.2–0.4 kept points (true +6 at 50 buyers: 1.8 against 1.5).
- **The method misses most real effects.** A true +6 check gets points less than half the time even at 50 buyers,
  and then about a quarter of its size; false points stay at 5–16 %, below the 25 % the 25th percentile is meant to
  give. The 25th percentile plus the prior is stricter than intended.

## Empirical-Bayes rating against today's rule, 2026-11-11 (plan section fixed the same day; research, nothing adopted)

`tools/korea-eb-rating.py` on all 61 Korean checks (`tools/runs/korea-eb-export-1111.sh`, pooled rigging + court
decision set, 848 labelled rows in 123 cases, raw rates without value or type controls). Leave one case out; score =
held-out log-likelihood of the case's check outcomes, gain over LR 1. Output `/mnt/data/contract-signals/korea/eb/`.

| Method | Held-out gain (SE) | Minus today |
| --- | --- | --- |
| Today's rule (prior 10 buyers, 25th percentile, no negatives) | 266.9 (54.0) | |
| Empirical Bayes, no negatives (eb+) | 289.7 (58.8) | **+22.8 (5.8)** |
| Empirical Bayes, normal prior, no negatives | 295.8 (60.9) | +28.9 |
| Empirical Bayes with negatives | 551.0 (142.3) | **+284.1 (95.3)** |
| Raw estimate, no shrinkage | 555.0 (149.9) | |

Reading:

- **Today's rule loses.** Without negatives, empirical Bayes predicts held-out cases better by 22.8 (3.9 SE). The gain
  is the end of the double caution: today's rule shrinks and then takes the 25th percentile, so solid checks lose
  1.5–3.5 points each (M2 6.5 → 8.6, G3 8.9 → 10.8, B12 17.0 → 18.8, B4 0.3 → 3.9, K6 11.0 → 11.7).
- **Shrinkage hardly matters here.** Raw, empirical Bayes and the normal prior tie (within 1 SE): with 848 labels the
  checks' errors (1–4 points) are small against the spread of true effects (normal sd 1.8 in ln LR, about 26 points).
  Empirical Bayes still guards the small samples (raw has no protection), and the data set its strength.
- **Negatives carry most of the information.** Allowing them doubles the held-out gain (+284, 3 SE), mostly from G2
  private contract (49), BID-COUNT 11+ (68), F2 (59), U2 (18), B3 (17), B1 (16), UA-C15 (11), B10 (10). Several
  are structural: rigging needs a tender, so private-contract checks are near zero among rigging labels (K1, K3, B6
  at about −80 points). These raw negatives are not controlled for value or type, and on the site they would push
  every private contract down in the rigging index; they belong in that index only, never in the corruption index.
- Checks never evaluated on a labelled tender (A5, A6, UA-C12) now get 0, not the prior mean.

Next step if adopted: empirical Bayes needs only each check's estimate and standard error, so it replaces the
percentile and prior on the site's own controlled bases (`korea-bid-controls.py`, `korea-curves.py`,
`propose-indicator-points.py`) without changing them otherwise.

## Empirical Bayes on the site's controlled bases, with and without Board of Audit labels, 2026-11-11

`tools/runs/korea-eb-controls-1111.sh` (+ `-audit-1111.sh`, 9 GB): `tools/korea-bid-controls.py` on all 61 checks under
value × type × period and competition state × value × type × period, now also giving each check's unshrunk ln LR and
buyer-resampled SE; then `tools/korea-eb-rating.py --controls`. The SE is at least the counting error of the
labelled hits (1/√(hits + ½)): with no labelled hit, every resample is alike and the resampled SE was 0. Labels:
today's index (rigging + court, 848 rows, 142–165 buyers) and the same plus Board of Audit findings (1,605 rows,
310 cases, 224–361 buyers). Outputs `/mnt/data/contract-signals/korea/eb/`.

Site checks (today = 25th-percentile rule on this run; empirical Bayes with the nonparametric / normal prior):

| Check (basis) | Today | EB, index labels | EB, + audit labels |
| --- | --- | --- | --- |
| BC2 exactly two bids (v×t×p) | 10.2 | 9.9 / 11.3 | 9.5 / 9.4 |
| BV1 one valid of several (v×t×p) | 8.5 | 9.9 / 9.6 | 7.7 / 6.7 |
| B5 large first gap (v×t×p) | 4.0 | 6.0 / 5.5 | 6.2 / 5.2 |
| K5, B4, B7 (v×t×p) | 0–0.4 | −0.7 to 1.3 | −2.4 to 0.3 |
| M2 coordinated bids (v×t×p) | 3.1 | 3.6 / 4.3 | −0.5 / 0.7 |
| C11 price increase, G5 3+ changes (v×t×p) | 0 | −2.8 to −5.1 | −3.8 to −4.4 |
| B12 well above floor (competition state) | 6.2 | 5.9 / 6.8 | 5.9 / 6.4 |
| K7 award near reserve (competition state) | 3.3 | 2.7 / 4.1 | 3.6 / 4.1 |
| B8 exact floor hit (competition state) | 0.7 | 1.0 / 1.5 | −1.2 / −1.4 |
| F2 close to the floor (competition state) | 0 | −26.2 / −19.1 | −4.7 / −6.7 |
| BID-COUNT 1 single bid (competition state) | 0 | −17.6 / −11.2 | −2.6 / −4.6 |
| BID-COUNT 11+ (competition state) | 0 | −4.6 / −9.6 | −3.8 / −3.8 |

G3, G4 and N4 are scored on the site from the deflated-share tool (`tools/korea-buyer-share-size.py`), not this run;
here (undeflated) G3 and N4 rise from about 10 to 12.7 with audit labels and G4 falls to 0.

Reading:

- **Most big negatives are label coverage, not evidence.** On the index labels, private-contract and rejection
  checks sit at −76 to −79 (K1, K3, B6, A1c, BID-VALID 2+ rejected), F2 at −26 and single bids at −18: KFTC cases are
  bid tenders by definition. With audit findings, which cover private contracts and every procedure, they shrink to
  −1 to −8. Only the round-percentage increases (A1, A1c, A2) and weekend signature stay strongly negative, and they
  differ between the two control models (−3 against −26 for A1), so none is firm.
- **Positives move by 0–2 points**, mostly up (B5 4.0 → 6.0, BV1 8.5 → 9.9, K7 3.3 → 4.1 with the normal prior). The
  rule change itself matters little on these bases; the label set matters more (M2 3.6 → about 0, BV1 9.9 → 7.7,
  G3 / N4 up, with audit labels).
- **The nonparametric prior lumps checks together.** It put BC2, BV1, B2, K6, G3 and N4 all at exactly 9.9 on the index
  labels: with 54 checks its estimated distribution is a few spikes, and posterior means snap to them. The normal
  prior tied with it on held-out prediction (above) and gives smooth, distinct values; use the normal prior.

## Site switch to empirical Bayes on pooled labels, 2026-11-11 (owner: yes; local test before commit)

Owner decisions the same day: rate with empirical Bayes (normal prior) instead of the shrink-and-25th-percentile rule;
measure the one index on rigging + court + Board of Audit labels pooled (practical use: the audit findings cover private
contracts and every procedure, so negatives stop being label-coverage artefacts). Concentration was rerun with the
audit labels on the deflated-share tool (`tools/runs/korea-eb-site-1111.sh`: `korea-buyer-share-size.py --family both`
with the merged court + audit links; B12 clear on the competition-state model), then shrunk with the v×t×p prior.

| Check | Old site | EB (pooled labels) | Ratio quoted |
| --- | --- | --- | --- |
| BC2 exactly two bids | 11.7 | 9.4 | 1.9 |
| BV1 one valid of several | 8.6 | 6.7 | 1.6 |
| B5 large first gap | 6.6 | 5.2 | 1.4 |
| B4 bids close together | 0 (hidden) | 0.3 | 1.02 |
| K5 restricted / nominated | 0 (hidden) | −0.8 | 0.95 |
| B7 same minute | 0 (hidden) | −2.4 | 0.85 |
| B1 single bid (new on the site) | — | −5.9 | 0.66 |
| B12 well above floor / clear | 6.6 / −11 | 6.4 / −5.8 (raw −6.4, SE 1.7) | 1.6 |
| K7 award near reserve | 3 | 4.1 | 1.3 |
| B8 exact floor hit | 0 (hidden) | −1.4 | 0.91 |
| N4 supplier ≥ 25 % of buyer | 10.3 | 9.0 (raw 9.8, SE 1.7) | 1.9 |
| G3 contract ≥ 5 % of buyer | 7 | 6.1 (raw 6.6, SE 1.6) | 1.5 |
| G4 concentrated awards | 11.4 | 4.1 (raw 4.7, SE 2.2) | 1.3 |
| C11 price increase, G5 3+ changes | 0 (hidden) | −4.4 each | 0.74 |

Site rule: per family the heaviest positive signal plus the heaviest negative points (a negative signal or a clear
check); the index is floored at 0. Negative signals are shown as evidence against, not as indicators (not counted as
flagged). The ratio quoted is now exactly 2^(points / 10). Borrowed kind points for other countries never go below 0.

## Do two signals add up? Pair test, 2026-11-12 (owner: "test whether both indicators perform better than just one")

`tools/korea-combo-check.py` on the EB export rows (rigging + court labels, no audit labels; raw buyer-weighted ratios
without value/type/period controls or shrinkage, so single checks read larger than on the site). Per pair, rows where
both checks are known. The site scores a contract with both signals as the heavier one within a family and as the sum
across families; "Both" is what the labels show. Points = 10 x log2 LR; 90 % intervals from 1,000 office resamples.

| Pair | Same family | Offices | Labelled with both | A | B | Both | Both − heavier (90 % CI) | Both − sum (90 % CI) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BC2+BV1 | yes | 127 | 139.0 | 13.1 | 8.4 | 10.5 | -2.7 (-8.6 to 1.5) | -11.1 (-14.7 to -7.9) |
| BC2+B5 | yes | 71 | never together in the data | | | | | |
| BV1+B5 | yes | 71 | never together in the data | | | | | |
| BC2+B4 | yes | 71 | never together in the data | | | | | |
| B5+B4 | yes | 71 | 9.0 | 9.2 | 3.5 | -20.3 | -29.4 (-50.2 to -18.3) | -32.9 (-52.6 to -21.6) |
| B12+K7 | yes | 0 | never together in the data | | | | | |
| N4+G3 | yes | 159 | 59.9 | 7.5 | 10.4 | 10.7 | 0.3 (-1.6 to 2.2) | -7.2 (-9.4 to -5.3) |
| N4+G4 | yes | 121 | 38.0 | 10.6 | 8.8 | 4.3 | -6.3 (-10.7 to -3.8) | -15.1 (-21.0 to -10.4) |
| G3+G4 | yes | 121 | 15.0 | 22.3 | 8.8 | 16.4 | -5.9 (-11.8 to 0.9) | -14.7 (-20.9 to -7.9) |
| C11+G5 | yes | 147 | 11.0 | -6.1 | -3.2 | -20.2 | -17.1 (-38.8 to -9.2) | -11.0 (-30.8 to 0.4) |
| BC2+N4 | no | 127 | 34.0 | 13.2 | 5.1 | 12.9 | -0.4 (-3.8 to 2.8) | -5.5 (-8.7 to -2.3) |
| BC2+B12 | no | 103 | 73.0 | 15.1 | 18.8 | 17.3 | -1.5 (-5.1 to 1.7) | -16.6 (-18.6 to -14.7) |
| N4+B12 | no | 103 | 35.0 | 4.8 | 18.8 | 10.2 | -8.7 (-11.7 to -5.3) | -13.4 (-16.3 to -10.8) |
| B5+N4 | no | 71 | 4.0 | 9.2 | 4.6 | 0.9 | -8.3 (-50.1 to 6.0) | -12.9 (-50.9 to 0.4) |
| G3+B12 | no | 103 | 31.0 | 7.8 | 18.8 | 15.3 | -3.5 (-7.2 to 0.6) | -11.3 (-14.4 to -8.3) |
| BV1+N4 | no | 127 | 16.0 | 8.4 | 5.1 | 9.2 | 0.8 (-5.6 to 4.6) | -4.3 (-10.0 to -0.4) |
| BC2+G3 | no | 127 | 27.0 | 13.2 | 8.2 | 16.5 | 3.2 (-0.4 to 6.8) | -5.0 (-8.7 to -1.3) |

Reading: within a family a second signal adds nothing (BC2+BV1, N4+G3, G3+G4 at or below the heavier one; BC2/B5/B4 and
B12/K7 cannot occur together by definition). Across families the sum overstates: a contract with both signals is about
as frequent among labelled contracts as with the heavier one alone (BC2+B12 17.3 vs 18.8 alone, sum 33.9; N4+B12 below
B12 alone). The signals cluster in the same contracts in the comparison group too, so they are not independent evidence.
Only BC2+G3 (+3.2, 90 % CI −0.2 to 6.7) hints at an extra. Not adopted; owner to decide.

## Every check with its sign, 2026-11-13 (owner: report negatives as negatives; nothing on the site changes)

`tools/korea-signed-table.py` on the 2026-11-11 controlled run with the site's labels (rigging + court + Board of
Audit pooled, value × type × period; `/mnt/data/contract-signals/korea/eb/{controls,eb-controls}-audit.json`).
EB = empirical Bayes, normal prior, no floor (the site's method); raw = unshrunk, 90 % interval raw ± 1.645 SE; old
rule = shrink and 25th percentile, floored at 0. Reason: positive / negative when EB is at least 1 point from 0 and
the interval excludes 0; "too little data" when the interval is wider than 10 points; otherwise "nothing". "Few
expected": fewer than 5 labelled contracts expected to carry the signal, so the labels hardly reach the check (a
negative there says the labels do not cover it, not that it is harmless). These lines sort the table; they set no
points.

| Check | Reason | EB points (no floor) | Raw points (90 % interval) | Old rule | Labelled hits obs. / exp. | Buyers |
| --- | --- | --- | --- | --- | --- | --- |
| N4 supplier dependence >= 25 % | positive | +13.6 | +14.8 (+12.0 to +17.6) | 13.5 | 72.4 / 26.0 | 361 |
| G3 buyer share >= 5 % | positive | +12.6 | +13.5 (+11.0 to +16.0) | 12.5 | 88.3 / 34.7 | 361 |
| B12 win >= 1.01 points above floor | positive | +11.0 | +11.6 (+9.3 to +13.9) | 10.6 | 107.8 / 48.2 | 182 |
| UA-C1 exactly two bids | positive | +9.4 | +10.2 (+7.4 to +13.0) | 8.9 | 73.5 / 36.2 | 224 |
| BID-COUNT 2 | positive | +9.4 | +10.2 (+7.4 to +13.0) | 8.9 | 73.5 / 36.2 | 224 |
| B2 two or three bids | positive | +8.0 | +8.5 (+6.2 to +10.8) | 7.6 | 101.7 / 56.2 | 224 |
| K6 award >= 95 % of reserve | positive | +7.0 | +7.4 (+5.1 to +9.7) | 6.5 | 104.0 / 62.3 | 260 |
| UA-C2 only one valid bid | positive | +6.7 | +8.0 (+3.9 to +12.1) | 6.4 | 32.9 / 18.9 | 223 |
| BID-VALID only one valid of 2+ | positive | +6.7 | +8.0 (+3.9 to +12.1) | 6.3 | 32.9 / 18.9 | 223 |
| K7 award 92.2-100 % of reserve, no floor | positive | +5.9 | +6.6 (+3.3 to +9.9) | 5.4 | 50.1 / 31.6 | 133 |
| B5 large first gap | positive | +5.2 | +6.4 (+1.8 to +11.0) | 4.5 | 25.9 / 16.6 | 142 |
| UA-C9 award >= 98 % of reserve | positive | +4.7 | +5.2 (+2.2 to +8.2) | 4.0 | 63.0 / 44.0 | 260 |
| N5 first-time supplier | positive | +2.0 | +2.1 (+0.5 to +3.7) | 1.6 | 193.1 / 167.1 | 361 |
| F2 close to the floor | negative | -8.4 | -9.3 (-12.4 to -6.2) | 0.0 | 55.5 / 105.8 | 182 |
| BID-COUNT 11+ | negative | -7.5 | -8.1 (-11.2 to -5.0) | 0.0 | 60.1 / 105.8 | 224 |
| B6 better bids disqualified | negative | -6.8 | -16.5 (-28.5 to -4.5) | 0.0 | 3.9 / 12.3 | 222 |
| BID-VALID 2+ better rejected | negative | -6.5 | -16.5 (-29.0 to -4.0) | 0.0 | 3.9 / 12.3 | 222 |
| B1 single bid | negative | -5.9 | -11.1 (-20.6 to -1.6) | 0.0 | 5.7 / 12.4 | 224 |
| BID-COUNT 1 | negative | -5.9 | -11.1 (-20.6 to -1.6) | 0.0 | 5.7 / 12.4 | 224 |
| UA-C15 individual supplier | negative | -5.2 | -6.5 (-11.6 to -1.4) | 0.0 | 20.7 / 32.4 | 291 |
| F1 exact at the floor | negative | -5.2 | -6.6 (-12.0 to -1.2) | 0.0 | 18.7 / 29.7 | 182 |
| N2 weekend signature | negative (few expected) | -4.8 | -37.8 (-64.6 to -11.0) | 0.0 | 0.3 / 4.1 | 361 |
| A1 round-percentage increase | negative (few expected) | -4.5 | -41.5 (-71.1 to -11.9) | 0.0 | 0.1 / 2.5 | 333 |
| UA-C11 price increase | negative | -4.4 | -5.0 (-8.8 to -1.2) | 0.0 | 37.7 / 53.3 | 333 |
| A1c round-percentage increase, not +10 % | negative (few expected) | -4.1 | -53.8 (-89.7 to -17.9) | 0.0 | 0.1 / 2.3 | 333 |
| M1 contract changed | negative | -3.4 | -3.8 (-7.4 to -0.2) | 0.0 | 44.4 / 57.9 | 333 |
| U2 repeated private contract | negative | -3.2 | -3.4 (-6.4 to -0.4) | 0.0 | 66.2 / 84.1 | 361 |
| B3 just above the lower limit | negative | -3.2 | -3.5 (-6.6 to -0.4) | 0.0 | 59.9 / 76.5 | 222 |
| B10 rotation | negative | -3.0 | -3.3 (-6.6 to -0.0) | 0.0 | 50.7 / 63.7 | 138 |
| A2 same step repeated | negative (few expected) | -3.0 | -35.6 (-70.5 to -0.7) | 0.0 | 0.2 / 2.2 | 333 |
| UA-C14 early termination (cut below 90 %) | too little data | -4.9 | -9.1 (-18.6 to +0.4) | 0.0 | 5.7 / 10.8 | 333 |
| B11 repeated quote pair | too little data | -4.7 | -8.4 (-17.4 to +0.6) | 0.0 | 6.4 / 11.5 | 82 |
| G5 3+ changes | too little data | -4.4 | -6.1 (-12.4 to +0.2) | 0.0 | 13.9 / 21.2 | 333 |
| A3 round amount (1 digit) | too little data | +3.3 | +5.2 (-1.9 to +12.3) | 2.1 | 10.7 / 7.4 | 361 |
| G6 amount increase > 20 % | too little data | -3.2 | -4.4 (-11.0 to +2.2) | 0.0 | 12.8 / 17.4 | 333 |
| K2 re-tender private contract | too little data | -3.2 | -5.2 (-13.4 to +3.0) | 0.0 | 7.8 / 11.2 | 361 |
| B7 same-minute bids | too little data | -2.4 | -3.6 (-11.3 to +4.1) | 0.0 | 8.7 / 11.2 | 224 |
| K3 just under small-value limit | too little data (few expected) | -1.9 | -7.1 (-25.9 to +11.7) | 0.0 | 2.7 / 4.5 | 361 |
| K4 split contracts | too little data | -1.9 | -5.2 (-20.2 to +9.8) | 0.0 | 4.2 / 6.1 | 361 |
| K1 single-bidder private contract | too little data (few expected) | -1.8 | -34.0 (-82.0 to +14.0) | 0.0 | 0.3 / 3.6 | 361 |
| B9 shared CEO | too little data | -1.7 | -2.5 (-10.2 to +5.2) | 0.0 | 8.9 / 10.6 | 165 |
| A1b any whole-percent increase | too little data (few expected) | -1.4 | -13.8 (-48.2 to +20.6) | 0.0 | 1.1 / 3.0 | 333 |
| N7 just below a threshold | too little data | -0.4 | -0.4 (-9.6 to +8.8) | 0.0 | 6.2 / 6.4 | 257 |
| B4 low bid dispersion | too little data | +0.3 | +0.5 (-5.4 to +6.4) | 0.0 | 15.2 / 14.7 | 142 |
| UA-C13 amount cut | nothing | -2.8 | -3.2 (-7.0 to +0.6) | 0.0 | 38.0 / 47.4 | 333 |
| BID-COUNT 3 | nothing | +2.8 | +3.5 (-0.9 to +7.9) | 1.7 | 28.1 / 22.0 | 224 |
| N1 December signature | nothing | -2.4 | -2.7 (-6.5 to +1.1) | 0.0 | 40.5 / 48.7 | 361 |
| BID-COUNT 4-5 | nothing | +1.7 | +2.1 (-2.0 to +6.2) | 0.4 | 32.6 / 28.3 | 224 |
| BID-COUNT 6-10 | nothing | -1.6 | -1.9 (-6.7 to +2.9) | 0.0 | 23.9 / 27.3 | 224 |
| G2 private contract | nothing | -0.9 | -0.9 (-2.7 to +0.9) | 0.0 | 175.5 / 186.8 | 361 |
| K5 restricted competition | nothing | -0.8 | -0.8 (-2.9 to +1.3) | 0.0 | 118.6 / 125.2 | 361 |
| B8 exact floor hit | nothing | -0.8 | -0.9 (-4.8 to +3.0) | 0.0 | 34.5 / 36.7 | 222 |
| UA-K5 tight bids (CV < 3 %) | nothing | +0.8 | +0.9 (-1.2 to +3.0) | 0.5 | 119.2 / 112.2 | 142 |
| M2 coordinated bids | nothing | +0.7 | +0.9 (-3.7 to +5.5) | 0.0 | 25.4 / 23.8 | 143 |
| A4 round amount (2 digits) | nothing | +0.6 | +0.9 (-4.0 to +5.8) | 0.0 | 22.6 / 21.2 | 361 |
| UA-D2 private contract above the small-value limit | nothing | +0.6 | +0.7 (-1.4 to +2.8) | 0.1 | 116.5 / 111.3 | 361 |
| G4 concentration | nothing | -0.3 | -0.2 (-3.8 to +3.4) | 0.0 | 43.7 / 44.4 | 294 |
| N6 short notice period | nothing | -0.1 | -0.1 (-2.4 to +2.2) | 0.0 | 113.2 / 114.0 | 252 |

Reading: of 58 checks, 13 are positive, 17 negative, 14 too thin to tell and 14 nothing. Under the old rule 40 of the
45 others showed 0 points, whatever their sign. The negatives that are firm and not a coverage effect: closeness to the
award floor (F2 −8.4, F1 −5.2), many bidders (BID-COUNT 11+ −7.5), a single bid (−5.9), better bids disqualified
(−6.8), individual suppliers (−5.2), price increases and changes (C11 −4.4, M1 −3.4), repeated private contracts
(U2 −3.2), rotation (B10 −3.0). The weekend and round-percentage checks (N2, A1, A1c, A2) are coverage effects (under
5 expected labelled hits). On the site (since the 2026-11-11 switch, uncommitted) every site check already carries
its signed EB points; none of the site checks is a coverage case.

## Investigator-pattern checks, signed, 2026-11-13 (plan sections "Investigator patterns" fixed the same day; research, nothing adopted)

The contract-level batch (R6a–R22, `tools/korea-pattern-checks.py`) and the bid-level batch (R2, R3, R5b, R10,
`tools/korea-pattern-bids.py`) rated with `tools/korea-eb-rating.py` on the pooled decision set with Board of Audit
links (804,491 rows; runner `tools/runs/korea-patterns-1113.sh`), on all labels, on the design folds (1–4) and on the
frozen holdout (fold 0). Reasons as in the section above (`tools/korea-signed-table.py --rows-eb`); raw-rows rating,
so no observed/expected columns.

| Split | Positive | Negative | Too little data | Nothing |
| --- | --- | --- | --- | --- |
| All labels | 2 | 16 | 12 | 3 |
| Design folds 1–4 | 3 | 14 | 13 | 3 |
| Frozen holdout (fold 0) | 1 | 12 | 16 | 4 |

No positive survives the holdout:

| Check | All | Design | Holdout |
| --- | --- | --- | --- |
| R10 lowest-pair gap, 7th decile | +6.3 positive | +7.2 positive | −11.2 too little data |
| R3 office share at ≥ 98 %, 1st decile | +1.7 positive | +1.5 positive | +1.8 nothing |
| R9 competitive to direct | +1.9 too little data | +8.6 positive | −35.8 negative |
| R10 lowest-pair gap, 3rd decile | −6.0 too little data | −9.0 negative | +11.1 positive |

All labels, EB points (raw, 90 % interval): the firm negatives are R20 signed before opening −78.6 (labelled 1 of 733
known), R2 estimate raised after a failed tender −54.8, R17 design then build −20.5 (0 of 663), R7b same-day private
pair −10.2, R5b repeated cover ratio −10.0, R10x two lowest bids < 0.01 % apart −10.5, R6a works increase ≥ 10 %
−6.2, R22 competitive without notice −4.4, R19 shared supplier contact −3.6. Nothing: R7a same pair private three
years −2.2, R8 sole-source but competes elsewhere +0.9. Too little data: R6b increase 9–10 % +4.3, R9 +1.9.

Reading: the labelled contracts are mostly KFTC-rigged competitive tenders, which by construction were opened before
signing, had a notice and rarely follow a design contract; the very large negatives (R20, R2, R17) say these cases
almost never show the pattern, not that the pattern marks honest contracts, and their size is the shrinkage meeting
near-zero labelled hits. The investigators' patterns concern favouritism and private contracts, which these labels
hardly reach (see the scope limit in docs/indicators.md). Kept for other countries (owner: a zero in Korea never
discards a check). Files: /mnt/data/contract-signals/korea/eb/audit/eb-{all,design,confirm}.json.

## Investigator patterns as raw measures with one CV range, and frozen-holdout confirmation (2026-11-13/14)

Same 804,491 pooled rows; every fixed cut-off of the section above replaced by the raw value and one interval chosen by
case-held-out CV (tools/korea-pattern-checks.py, korea-pattern-bids.py; holdout: tools/korea-pattern-holdout.py, range chosen
on folds 1-4, rated unchanged on fold 0). Files: /mnt/data/contract-signals/patterns-1113/continuous/korea/.

| Measure | All folds: range, CV, LR | Design range (folds 1-4), CV | Holdout (fold 0) LR |
| --- | --- | --- | --- |
| R6 last version elapsed days | [336, ∞), yes, 3.06 [2.15, 4.15] | [343, ∞), yes | **3.10 [1.29, 6.18]** |
| R3 winner rate % | [92.1, ∞), yes, 3.07 [2.61, 3.63] | [92.5, ∞), yes | 1.40 [0.80, 2.16] |
| R8 competing elsewhere, days | [49, 121), yes, 3.08 [1.79, 4.73] | [72, 132), yes | 0 labelled hits (0.77) |
| R9 days after a competitive award | [10, 168), no, 2.40 | [88, 176), no | 2.01 [0.77, 3.91] |
| R5b / R10 / R17 / R19 / R7a / R7b / R2 | no range accepted | no | none above 1 with an interval above 1 |

Only R6 holds on the holdout. Controls (tools/korea-r6-controls.py, range [343, ∞) unchanged): single-year contracts
(신규(단기)) 2.08 [1.11, 3.19] all folds, 2.24 [0.63, 5.16] on fold 0 (37 labelled) - multi-year works explain part of it;
signed ≥ 3 years before the data end 2.81 [1.95, 3.81], fold 0 3.20 [1.35, 6.26] - not a truncation artifact. The planned
duration field (versions.period) is empty for these rows, so duration itself is not controlled. Research only; adoption is
the owner's decision.

## Investigator patterns #4, #5a, #16 from goods contract lines (2026-11-14)

Data: CntrctInfoService goods lines (getCntrctInfoListThngDetail) 2002 to 2025-08 (rest still downloading): 37.3M raw lines,
35.9M after keeping the latest version, 31.9M linked to the open-standard contracts (dcsnCntrctNo = cntrct_no + a
2-character version suffix). Tool: tools/korea-line-checks.py (raw measures; one CV range chosen on folds 1–4,
confirmed unchanged on the frozen fold 0; pooled labels, rows-0 export).

| Measure | Labelled rows | Design range | CV gain (SE) | Holdout LR [95 %] |
|---|---|---|---|---|
| R4 private unit price ÷ own supplier's nearest earlier competitive price (log) | 116 | [min, 3.71) | −0.079 (0.036) | 1.03 [1.01, 1.06] |
| R4 days to that reference | 116 | [2, 3283) | −0.056 (0.032) | 1.02 |
| R4 same, any supplier (log) | 191 | [−5.15, max) | −0.023 (0.015) | 1.05 |
| R4 days to that reference, any supplier | 191 | [27, 39) | −0.020 (0.009) | 1.79 [0.56, 4.29] |
| R5a SD of line log ratios to the item's yearly median | 220 | [0.0044, 0.593) | −0.044 (0.018) | 0.83 [0.57, 1.21] |
| R5a mean line log ratio | 220 | [0.734, 0.857) | 0.002 (0.033) | 0.56 [0.42, 0.77] |
| R16 awarded ÷ notice quantity (single-product notices) | 470 | [min, 2.12) | −0.001 (0.008) | 0.91 [0.78, 1.03] |

Rerun on the complete download (2026-11-14 07:35; 47.0M raw lines, 36.3M linked; newer lines than the contracts export
stay unlinked): same result, no range accepted, holdout LRs unchanged within ±0.1 (output ~/.cache/contract-signals/korea/line-checks/full.*).

No range accepted. The labels are mostly works/services cartels, so few labelled contracts have goods lines; these are
"too few labelled goods contracts", not evidence against the patterns. Keep for other countries with goods lines.

### R6 amount control (2026-11-14)

The planned-duration field (versions.period) is empty, so contract amount stands in for duration (size as a control, not
scored). Range [343, ∞) unchanged, rated within quartiles of the comparison amounts (tools/korea-r6-controls.py, output
/mnt/data/contract-signals/patterns-1113/continuous/korea/r6-controls-amount.json):

| Subset | Labelled | LR all folds [95 %] | LR frozen fold 0 |
|---|---|---|---|
| amount quartile 1 | 45 | 0.29 (0 hits) | 0.77 |
| quartile 2 | 84 | 0.17 (0 hits) | 0.56 |
| quartile 3 | 88 | 1.14 [0.19, 3.37] | 0.59 |
| quartile 4 | 112 | 2.12 [1.57, 2.75] | 2.03 [1.06, 3.33] |
| single-year, quartile 4 | 68 | 1.57 [0.92, 2.30] | 1.59 [0.67, 2.86] |

Labels are concentrated in large works (34 % of labelled vs 25 % of comparisons in the top quartile) and long, large
works collect late amendments. What remains inside the top quartile (~2) is not separable from duration with these
fields; R6 is therefore not a site candidate, at most review priority for large works.

## Investigator pattern #12, single bids + restrictive clauses, from the advance-spec texts (2026-11-14)

Counts of seven restrictive-wording families (brand/model, "or equivalent", patent, certification, experience, local
firm, sole supplier; lexicon in tools/korea-spec-clauses.py) in all 2,279,987 advance-spec documents (1,419,873 specs),
scanned on the home server (8 shards, counts only). tools/korea-pattern-12.py links specs to notices (announcement
bfSpecRgstNo and prespec bidNtceNoList) and notices to the pooled rows: 490,217 of 804,491 rows reach a notice, 171,775 a
spec, 156,961 a readable spec (397 labelled), 34,541 single-bid with a readable spec (37 labelled). Range chosen on folds
1–4, confirmed unchanged on frozen fold 0 (output ~/.cache/contract-signals/korea/r12*.json).

| Measure | Design range | CV accepts | Holdout labelled | Holdout LR [95 %] |
|---|---|---|---|---|
| total restrictive density (per 10k chars) | [7.0, max) | yes (gain 0.031, SE 0.024) | 65 | 1.22 [0.88, 1.56] |
| single-bid contracts: experience density | [min, 3.36) | yes (0.173, 0.028) | 8 | 1.04 [0.84, 1.35] |
| single-bid: sole-supplier wording | [0.034, 0.201) | no | 8 | 2.82 [1.33, 5.45] |
| single-bid: local-firm wording | [0.03, 0.27) | no | 8 | 2.04 [1.31, 4.01] |
| winner's prior single-bid wins at the buyer | [1, max) | no | 108 | 0.51 [0.14, 1.40] |
| winner's prior single-bid share at the buyer | [0.22, max) | no | 21 | 1.97 [0.46, 6.56] |
| other families, all and single-bid only (12 rows) | — | no | 8–65 | 0.36–1.49 |

Nothing confirmed: the two accepted ranges fail on the holdout; single-bid sole-supplier and local-firm wording look
enriched on the holdout but rest on 8 labelled contracts and were not accepted by CV. Korean labels are mostly
works/services cartels whose specs are standard; the spec counts are kept for other uses (e.g. sole-source checks).

## Price ratio outside KONEPS: DAPA and KOGAS (2026-11-15)

Out-of-sample test of K6 / PRICE-RATIO on KFTC-rigged tenders bought outside KONEPS, linked to defence (DAPA, D2B)
contracts and KOGAS bids by tools/match-korea-kftc-agencies.py (rerun 2026-11-15 after the KFTC refresh: 223 agency
links, DAPA 89, LH 73, KOGAS 61; LH publishes no planned price). Tool: tools/korea-agency-price-ratio.py (award / planned
price in %, DAPA published rate or award / planned amount, KOGAS rate; comparisons = the same agency's competitive
records of the labels' business types and years; one CV range on folds 1-4, frozen fold 0;
output research/calibration/korea-agency-price-ratio.json). 98 distinct labelled records (14 cases), 77 with a ratio.

| Scope | Design labelled (cases) | Medians label / comparison | Range, CV | Design LR | Holdout LR | ≥ 95 % (K6 cut) LR |
|---|---|---|---|---|---|---|
| DAPA + KOGAS | 63 (10) | 90.8 / 87.9 | [76.2, 99.4), no | 1.40 [1.31, 1.49] | 1.13 (14 labelled) | 1.04 [0.74, 1.39] |
| DAPA | 20 (4) | 96.5 / 87.8 | [88.9, 99.5), no | 2.14 [1.55, 2.64] | none in fold 0 | 1.31 [0.99, 1.60] |
| KOGAS | 43 (6) | 88.8 / 88.0 | [76.5, 97.3), no | 1.13 | 1.10 | 1.01 |

Reading: K6 does not carry over to KOGAS bids (rigged and other bids sit at the same ratio); DAPA labels sit higher
(median 96.5 % vs 87.8 %), as on KONEPS, but 4 cases and no holdout labels cannot confirm it. No CV range accepted.
Too few cases outside KONEPS to test the check there; K6 points on KONEPS are unaffected.
