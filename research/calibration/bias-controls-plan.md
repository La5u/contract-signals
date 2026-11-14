# Bias controls for the strongest checks (plan, fixed 2026-10-20 before any result was computed)

The checks with the most points are the ones whose labels are most selected:

- **Buyer share** (`ua-buyer-share`, 30 points; Colombia 14): prosecutors favour large amounts, and a tender of at least 5 % of its buyer's year is usually a large tender. Its LR may partly measure what gets prosecuted.
- **K1 shared contact / K2 shared address** (AMCU cohort, 36 and 29 decision points, not scored): the Antimonopoly Committee finds cartels through exactly this evidence ([candidate plan](ukraine-candidate-indicators-plan.md), expected bias). Among court convictions K1 fires on 1 of 249 tenders.

Decision rule unchanged (owner, 2026-10-20): points = 10 × log2 of the LR at the 25th bootstrap percentile, at least 10 labelled buyers. The controlled estimate replaces the unadjusted one as the basis for points; less certainty means fewer points.

## 1. Buyer share against size (`tools/ukraine-buyer-share-size.py`)

Same rows as R1 (convicted tenders, verdict-plus-linked cohort, against the census of the same buyer-years). Value bands in UAH: < 50k, 50k–200k, 200k–1M, 1M–5M, 5M–20M, ≥ 20M.

- **A, size-standardised (decision basis):** comparison tenders reweighted so their band mix matches the convicted tenders' (weight = share among convicted / share among comparisons, normalised per buyer so each buyer still counts once). Reported also per buyer half.
- **B, within band:** R1 LR inside each band with at least 10 convicted buyers.
- **C, size alone:** "value ≥ V", V the census value whose convicted hit rate is closest to R1's; what a pure size check would score, for comparison.

Reading: if A stays well above 1 and B is above 1 in most bands, buyer share carries evidence beyond size and keeps the A points; if A falls to about 1, it is a size proxy and its points go.

## 2. K1 / K2 against detection (`tools/ukraine-amcu-evidence-split.py`)

Each AMCU case's judgment texts (cached) are classified for the evidence cited: shared telephone or e-mail (contact), shared address, same IP address. Classifier validated on at least 40 hand-read cases before use.

- **Decision basis:** K1 and K2 LR on AMCU cases whose judgments cite **none** of contact, address or IP (cases found by other means). Also reported: cases citing them (expected to be inflated) and the conviction cohort (already measured).
- Same split for K3 shared document, K4 close submission and R1-related parties where the features exist, since the AMCU also relies on file metadata and submission times.

Reading: the "none cited" estimate is still an upper bound (a judgment may omit evidence the decision used), so it is the most the AMCU cohort can support.

## Amendment 2026-10-30: a smooth size control next to the value bands (not adopted; no score changed)

Owner, 2026-10-30: replace arbitrary cutoffs with gradual ones where possible. `standardise_smooth()` in
`tools/ukraine-buyer-share-size.py` replaces the value bands with a smooth curve, and the Ukrainian, Colombian,
Romanian and Korean tools print it next to the banded result:
- The comparisons' rate of the check is a local-linear kernel regression on log value. At each value the kernel is
  as wide as needed to cover a set comparison weight, in buyers; that weight is chosen by leave-one-out likelihood.
- Each comparison row is weighted by 1 / its buyer's kernel-weighted number of rows near its value, the smooth
  analogue of "each buyer once per band".
- The curve is read at each positive row's value (divided by 1.3).

Three versions were discarded along the way:
- Plain kernel averaging is biased downward where comparisons are denser at lower values.
- Fixed widths left the rate at 0 where comparisons were sparse.
- Choosing the width with weights that themselves depended on the width always picked the widest kernel.

Decision points, value / 1.3 basis (bands → smooth):

| Check | Bands | Smooth |
| --- | --- | --- |
| UA R1 buyer share | 2.2 | 6.3 |
| CO CO4 buyer share | 7.7 (fine bands 4.7) | 4.7 |
| RO RO2 buyer share | 2.0 | 0.0 |
| RO N4 supplier dependence | 3.4 | 0.0 |
| KR G3 buyer share | 8.4 | 10.0 |
| KR N4 supplier dependence | 9.2 | 9.5 |
| KR K6 award near reserve | 12.7 | 13.9 |
| KR B2 two or three bids | 13.4 | 13.8 |
| KR B4 low bid dispersion | 0.6 | 1.8 |
| KR B5 large first gap | 12.1 | 12.1 |

Korea agrees within about 1.5 points. For Romania (31 buyers) and Colombia (10 buyers), the result moved by up to
6 points between the reasonable variants tried. The Ukrainian buyer share came out at 5.3–8.7 points in every smooth
variant, against 2.2 with bands. Not adopted: before the smooth control replaces the bands, it needs a check
against a known answer, either a simulation with a planted size effect and no true effect, or a third method such
as a logistic model in log value with buyer effects. Published points are unchanged.
