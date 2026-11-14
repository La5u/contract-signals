# South Korea: indicator points from corruption and bid-rigging findings — plan (drafted 2026-10-16, before any rate was computed)

Owner request (2026-10-16): repeat the Romanian/Ukrainian label method for Korea, tune Korean checks and test the global ones. Sources: [korea-label-sources-2026-10-16.md](korea-label-sources-2026-10-16.md). Research only; no score, weight or dataset change without the owner.

Owner, 2026-10-16: "any corruption should be detected". The checks are judged on **every officially established form of procurement corruption**, not on bid rigging alone: the decision set is the union of the label families below; each family is also reported alone, as in Ukraine (corruption and fraud reported separately and combined).

## Labels

| Family | Source | Finding |
| --- | --- | --- |
| **Collusion** | Fair Trade Commission decisions (law.go.kr `target=ftc`) | tender rigged by bidders (below) |
| **Corruption** | Court rulings (law.go.kr `target=prec`, full-text queries on bribery, tender obstruction, breach of trust, leaking reserve prices) | conviction of an official or a supplier for bribery (뇌물), obstruction of a tender (입찰방해, 공무집행방해), breach of trust (배임) or leaking secrets (공무상비밀누설) tied to a named public contract or tender |
| **Irregularity** | Local-government, education-office, MOIS and BAI audit annexes | contract found unlawfully split, steered or awarded; reported alone and in a second union, never in the decision set (an audit is not a court or tribunal finding, and splitting findings are circular for K3/K4) |

Corruption labels: final when the Supreme Court ruled or no appeal is found and the ruling is at least 6 months old; a conviction later quashed is excluded; a lower-court conviction with an appeal pending gets weight 0.91 (the Korean figure below is the KFTC's; no court-wide conviction-survival rate is used). Court rulings mask private parties' names but keep public bodies'; linking uses buyer + contract or tender name + date + amount, accepted only when it leaves one contract.

### Collusion

- **Collusion (Korea):** a public tender that a Fair Trade Commission decision (의결서) finds rigged: an unfair concerted act in a tender (부당한 공동행위, 입찰담합; 공정거래법 제40조제1항제9호, formerly 제19조제1항제8호). Tenders only *mentioned* in a decision are not labels. Private-sector buyers are excluded; so are tenders not run on KONEPS (나라장터).
- **Linking:** exact KONEPS notice number (`bidNtceNo`, `20YYMMNNNNN`, any order suffix) to the open-standard contracts' `notice_no`; otherwise buyer + tender name + year + winner (company name, then registration number), accepted only when it leaves one notice. Lot-level when the decision names the lot. Unresolved tenders are listed, not guessed.
- **Finality:** *confirmed* when a court challenge was rejected by a final ruling or none was filed; *presumed* when no challenge is found and the decision is at least 6 months old; *pending* when a challenge is undecided; *annulled* when a court annulled the finding (excluded). Sources: the decision's 후속심결 field and law.go.kr precedents naming the decision (시정명령등취소). Pending decisions are weighted as below (owner request 2026-10-16, fixed before any rate was computed).

### Weighting challenged decisions

Source: KFTC Statistical Yearbook 2024, Table 6-4 "행정처분 확정연도 기준 소송결과" (p. 39; respondents' administrative suits against KFTC dispositions, by year the suit became final, as of 2025-03-31), read directly from the PDF ([mirror](https://repokr.github.io/doc/Yearbook2024%282025%29.pdf#page=50); official collection on fairdata.go.kr):

| Year | Won | Partly won | Lost | Finding survives (won + partly won) |
| --- | ---: | ---: | ---: | ---: |
| 2020 | 43 | 13 | 6 | 90.3 % |
| 2021 | 72 | 8 | 8 | 90.9 % |
| 2022 | 56 | 16 | 7 | 91.1 % |
| 2023 | 54 | 15 | 8 | 89.6 % |
| 2024 | 69 | 8 | 6 | 92.8 % |
| 2020–2024 | 294 | 60 | 35 | **91.0 %** |

A partial win mostly means the violation stands and the fine or order is reduced (KFTC's explanation), so it counts as the finding surviving; a partial win that overturns the rigging finding itself is checked case by case where the ruling is found. **p = 0.91** (pooled 2020–2024, all case types). Sensitivity: cartel cases only, 2024 as reported in the press (42 cases, 40 won, 1 partly won: 0.976; not read in an official table), and 0 / 1.

| Decision status | Weight |
| --- | --- |
| No challenge found and at least 6 months old, or upheld by a final ruling | 1 |
| Challenge pending (no final ruling) | 0.91 |
| Annulled at first instance, appeal pending | 0.5 (sensitivity 0 and 0.91) |
| Annulled by a final ruling | excluded |

A tender of weight w counts w in the labelled group and 1 − w in the comparisons, and buyer-weighted rates use the largest weight of a buyer's labelled rows, as in Romania.

## Comparison

Contracts of the same buyer (`buyer_code`) signed in the same year, from the PPS open-standard contracts (data.go.kr 15058815), excluding labelled ones. Unlabelled, not proven clean. Buyer-weighted rates. Corruption can sit in any contract, so the decision set compares against **all contracts**. Bid rigging needs a competitive tender, so the collusion family is also reported among competitive contracts with a notice (일반·제한·지명경쟁 with `notice_no`), as the Ukrainian 2+ bid restriction.

## Checks tested

Global checks, as defined for the other countries ([untested-checks-plan.md](untested-checks-plan.md)):

| ID | Rule |
| --- | --- |
| G1 single offer | One bid at opening (bid-opening results, `getOpengResultListInfo*`), fetched for labelled notices and up to 20 random competitive comparisons per labelled buyer-year; unknown elsewhere. |
| G2 private contract | `method` 수의계약. |
| G3 buyer share ≥ 5 % | Contract amount ≥ 5 % of the buyer's total for the signing year. |
| G4 concentration | Same buyer, business type and year: the winner holds ≥ 60 % of ≥ 10 contracts. |
| G5 3+ changes | Three or more later versions (`cntrctOrd` ≥ 03) within 24 months of signature. |
| G6 amount increase | Last version's amount > 120 % of the original. |
| N1 December, N2 weekend | Signature in December; on a Saturday or Sunday. |
| N4 supplier dependence ≥ 25 % | The winner receives ≥ 25 % of the buyer's contract value for that year. |
| N5 first-time supplier | No contract between this buyer and supplier in the three preceding years (unknown when those years are not downloaded). |
| U2 repeated private contract | Private contract, and the same buyer and supplier have ≥ 3 private contracts that year. |

Korean checks (rules from the decrees' wording as cited in `prvtcntrctRsn`):

| ID | Rule |
| --- | --- |
| K1 single-bidder private contract | Private contract on the ground "경쟁입찰을 실시했으나 입찰자가 1인뿐인 경우" (국가계약법 시행령 제27조제3항, 지방계약법 시행령 제26조제2항). |
| K2 re-tender private contract | Private contract after a failed tender (제27조제1항, 지방 제26조제1항). |
| K3 just under the small-value limit | Small-value private contract for goods or services (추정가격 2천만원 이하: 국가 제26조제1항5호가2목, 지방 제25조제1항5호나목) with an amount of KRW 19.8–22 million (90–100 % of the limit with 10 % VAT). |
| K4 split contracts | Two or more small-value private contracts between the same buyer and supplier within 30 days whose sum exceeds KRW 22 million. |
| K5 restricted competition | Method 제한경쟁 or 지명경쟁 rather than 일반경쟁. |
| K6 high award ratio | Contract amount ≥ 95 % of the notice's reserve price (`reserve_price`), where known. |

Expected, stated in advance: collusion labels sit in competitive tenders, so G2, K1–K4 should be rare among them (that says little about private contracts as such); K3/K4 are meant for the audit (irregularity) labels, where they are circular and are reported but not decided. K6 and K5 are the classic bid-rigging candidates; G4 and N4 may fire on rotation cartels.

## Method and decision rule

Decision set: collusion ∪ corruption, one tender or contract per case. A contract with labels from both families counts once. Each family alone, and the union with irregularity, are reported beside it.

As for Romania: buyer-weighted hit rates reported first; LR shrunk toward 1 by a prior worth 10 buyers; 95 % intervals by resampling buyers; points = 10 × log2(LR), floored at 0; no proposal below 10 labelled buyers. Holdout: buyers split in halves by hash; a check passes when the learn-half interval is above 1 and the check-half LR is above 1. Points basis: **one tender per decision**; all linked tenders as a robustness set. Points are Korean only.

## Amendments, 2026-10-20 (preparation; a first, unweighted run of the collusion family had already been seen)

- **Linking accepted only when a second field agrees.** A printed notice number links only if the KONEPS tender name shares ≥ 30 % of its character bigrams with the decision's tender name, or the award amount equals the contract amount when the decision gives no name. Amount + buyer needs the same name agreement. Province names alone do not count as a buyer match. Before this rule, 107 notice-number links pointed at unrelated tenders: misread numbers, or other numbering schemes.
- **Case = decision type + number** (의결 / 결정 / 재결 / 의결(약) are numbered separately). A case split into per-respondent decisions counts once for "one tender per case".
- **Finality** comes from law.go.kr court rulings on suits against KFTC orders (case names with 시정명령 / 과징금; `tools/fetch-korea-lawgokr.py --target ftc-suits`). A ruling must cite both the decision number and the decision date. If the KFTC won at first instance and no appeal ruling is found two or more years later, the case counts as upheld; if the ruling is younger, it counts as pending. law.go.kr publishes only some rulings, so "none" means no challenge found, as defined above.
- **Buyer:** 계약기관 `buyer_code` as planned. 수요기관 `demand_code` is reported as a sensitivity, because most rigged tenders were run by the PPS (조달청) for another body, and the plan's buyer then puts hundreds of labels into one buyer.
- **Not yet computed:** G1 single offer (needs the bid-opening results per notice), and the corruption family (court convictions not linked yet). Until both are done, the "decision set" holds collusion only.
- G5 and G6 count as unknown for long-term continuing contracts (장기계속, whose amounts change by instalment) and when the 24-month window runs past the data's end (2026-09).

## Decision rule amendment, 2026-10-20 (owner: the safeguards were too strict; fewer, more lenient, and less certainty means fewer points)

Made after results under the old rule had been seen (Romania, Colombia, Ukraine and the Korean preparation run). It applies to every country alike and is implemented once, in `tools/propose-indicator-points.py` (`decide`).

- **Kept:** at least 10 labelled buyers; buyer-weighted rates (each buyer counts once); LR shrunk toward 1 by a prior worth 10 buyers; 95 % intervals from resampling buyers.
- **Points from the evidence we are 75 % sure of:** points = 10 × log2 of the shrunk LR at the 25th percentile of the buyer resamples (never above the shrunk LR itself), floored at 0. Uncertainty lowers the points instead of excluding the check; any check reliably above LR 1 gets some points, possibly a fraction of one.
- **Dropped:** the requirement that the learn half's 95 % interval lie above 1 and the check half's LR exceed 1 (the halves are still reported), and one tender/procedure per case as the points basis: all linked tenders are the basis, one per case is reported as robustness.
- Hit rate stays the first column reported, as before.

## Bid-level checks, fixed 2026-10-22 (before any bid of a labelled tender or of its comparisons was downloaded)

Seen beforehand: the field list and value vocabulary of one 2024-25 day file (no label, no rate). Bid-opening rows from
the open-standard dataset (`getDataSetOpnStdScsbidInfo`, `tools/fetch-korea-bid-results.py bids`), joined to contracts
by `bidNtceNo` = `notice_no`.

- **Days fetched:** every opening day of a labelled notice (`bids-label-days.txt`, 280 days 2009–2023), plus a fixed
  sample of 24 days per label year (the days whose SHA-256 of `korea-comparison-day:YYYY-MM-DD` is smallest among
  that year's days; weekends included, they are few and cheap). All four business types.
- **Universe:** contracts (as in `contracts_from`, originals only) of the labelled buyer-years whose notice has bid
  rows on a fetched day; everything else is unknown. Same buyer modes, weights, comparisons and decision rule as above.
  Comparisons are contracts of the same buyer-years whose notice opened on a fetched day (label days and sampled days
  alike).
- **Opening used:** of a notice's openings (`bidNtceOrd`, re-tenders), the one whose order equals the contract's
  `notice_ord`; else the latest with a winner (`sucsfYn` Y); else the latest. Bids counted: rows of that opening.
  "Valid" bids (B4, B5) are those with `dqlfctnRsn` 정상: bids below the lower limit (낙찰하한선 미달) lose by rule and
  are left out of the dispersion screens; they are not disqualifications either (B6).
- Amended 2026-10-22, still before any labelled bid was read: opening by `notice_ord` first; B4/B5 on 정상 bids only
  (were: 정상 and 낙찰하한선 미달); B5's gap is between the two lowest valid bids, its spread that of the valid bids
  other than the lowest (at least two, so B4/B5 need three valid bids). Reference percentiles (B4, B5) are computed
  over every opening in the downloaded day files of the same business type and opening year.

| ID | Rule |
| --- | --- |
| B1 single bid (G1) | One bid row at the opening. |
| B2 few bids | Two or three bid rows. |
| B3 just above the lower limit | Winner's bid rate (`bidprcRt`) less than 0.1 points above the lower-limit rate (`sucsfLwstlmtRt`); unknown without a lower-limit rate. |
| B4 low bid dispersion | Three or more valid bids, and the coefficient of variation of their amounts below the 10th percentile of all fetched openings of the same business type and year with three or more valid bids (screen from the cartel literature: cover bids cluster). |
| B5 large first gap | Three or more valid bids, and (2nd lowest − lowest valid amount) / standard deviation of the losing valid amounts above the 90th percentile, same reference (relative-distance screen). |
| B6 better bids disqualified | Two or more bids lower than the winner's excluded for a reason other than 정상 / 낙찰하한선 미달 (cf. Ukrainian C3). |
| B7 same-minute bids | Two to twenty bid rows, and two or more of them submitted in the same minute (`bidprcDate` + `bidprcTm`). |

Not tested: rotating winners and losers who never win (need every tender of a buyer-year, not sampled days). B1 and B2
are expected among collusion labels (cover bidders keep the field small); B3 is common in lawful 적격심사 tenders.
Everything else (weights, buyer modes, points rule) as in the amendments above; size control applies only if a check
turns out size-like.

## Further checks, fixed 2026-10-22 (before any rate of them was computed)

Sources: bid rows as above; for B11 and B12 also the PPS Data Hub report UI-ADOFAA-011R (every bidder of every tender
by notice week, 2010–2023, `tools/fetch-korea-datahub-bids.py`); keyed CEO-name hashes of the fetched days
(`fetch-korea-bid-results.py ceos`: names never stored); bid notices from the open-standard notice dataset
(`fetch-korea-bid-results.py opnstd-notices`, joined by `bidNtceNo`, the notice's latest order). Same universe,
weights, comparisons and decision rule as the bid-level checks; unknown where the input is missing.

| ID | Rule |
| --- | --- |
| B8 exact floor hit | Winner's bid rate less than 0.01 points above the lower-limit rate (B3 at a tenth of its margin: knowing the drawn reserve price, which is set only at opening, is the classic leak). |
| B9 shared CEO | Two or more bidders with different business numbers share a CEO hash, counting only hashes held by at most 3 business numbers in all CEO files (common names left out). Unknown without CEO rows for the opening. |
| B10 rotation | Some other bidder of the opening bid against the winner in at least 3 other openings of the same demand institution within 365 days either side, and won at least one of them while the winner bid. Needs the full bid history (B11 below). |
| B11 repeated quote pair | Openings of 2–20 bids: two bidders whose bid rates differ by the same non-zero amount (3 decimals) in this opening and in at least 2 other openings within 365 days either side. Needs the full bid history. |
| N6 short notice period | Days from notice date to bid deadline (`bidClseDate`) below the general minimum of the State Contract Act decree art. 35: works estimated price < 1 bn KRW 7 days, 1–5 bn 15 days, ≥ 5 bn 40 days; goods and services 7 days. Re-notices (`bidNtceSttusNm` containing 재) left out (5 days allowed); urgent notices cannot be told apart in this dataset, so some lawful 5-day urgent notices count as hits. |
| N7 just below a threshold | Estimated price (`presmptPrce`) in [0.97 T, T) for T in 100 m, 200 m, 300 m, 1 bn, 5 bn, 10 bn, 20 bn, 30 bn KRW (main breakpoints for procedure, regional restriction, PQ and evaluation method; a fixed screening list, not the exact year-by-year legal values). |

Not testable with public data: debarred winner (the public API lists only sanctions active today; a historical register
needs a PPS disclosure request) and evaluation scores (published only as per-tender attachments, mostly from 2020).
The 15 drawn reserve prices (복수예비가격) are fetched under the development quota; a B8 variant on them is left for later
and will be fixed here before it is computed.

## Audit family, fixed 2026-10-24 (owner: audit findings as a separate family; a 80-report pilot had been seen)

Seen before this amendment: the pilot in [korea-bai-pilot-2026-10-24.md](korea-bai-pilot-2026-10-24.md) (80 reports,
97 linked contracts, check rates next to the court family). Everything below applies to the full run, not the pilot.

- **Labels.** Findings of Board of Audit and Inspection reports (감사원 감사결과 공개문, taken from the BAI press
  releases on korea.kr because bai.go.kr's `/api/` is robots-disallowed) that tie an irregularity to a specific
  public contract, linked to KONEPS by the court matcher's routes (`tools/match-korea-court-contracts.py`). Sample:
  every audit-result release 2016–2026 with a report PDF and at least 30 procurement terms. One label weight of 1
  (an audit finding is not appealed like a court ruling); one case = one report.
- **Separate family.** Audit labels are never pooled with collusion (KFTC) or corruption (court) labels. Each check
  is rated in each family with the existing decision rule (shrinkage, LR at the 25th bootstrap percentile, ≥ 10
  labelled buyers).
- **When audit points count.** A check's points from the audit family count only if the corruption family does not
  contradict them: contradiction = the court family has ≥ 10 labelled buyers and its LR's 95 % upper bound is below 1.
  A check's points are the largest among the families that count; the family-max index is unchanged.
- **Size.** Size-like checks (G3 buyer share, N4 supplier dependence, and any check whose rate rises with contract
  value) earn audit points only under the value-band control with labelled prices ÷ 1.3, as for the other families;
  auditors, like prosecutors, select large contracts.
- **Outcome classes.** Each finding is classed by the action the report requests: (a) recovery, fine or payment
  correction (환수, 회수, 변상, 시정 with an amount), (b) criminal referral (고발, 수사요청), (c) discipline or warning only
  (징계, 주의, 통보). Rates are reported for all findings and for (a) + (b) alone; the (a) + (b) result is the
  sensitivity closest to reward-eligible cases and is shown next to the main one, not used for points.
- **Quality.** Quotes are checked verbatim against the report text; reports with flags (quote not found, low
  confidence) get a second reading by another model before linking; a hand check of 20 random links is reported.

## Round-number checks, fixed 2026-10-24 (owner idea; heaping measured on all contracts, no label rate seen)

Measured first on all 1.70 M price increases between consecutive contract versions (opnstd 2010–2026, labels not
looked at): increases heap at ratios of small whole numbers (+100 % ×996 its neighbours, 50 % ×86, 66.67 % ×56,
33.33 % ×32, 25 % ×21, 20 % ×12, 11.11 % ×11, 10 % ×9, 16.67 % ×9, 42.86 % ×9, 71.43 % ×12), i.e. quantity or period
changes (2 → 3 units, 9 → 10 months); exact whole-percent increases outside those ratios are rarer (5 % 550, 15 % 384,
4 %, 8 %, 12 %); 139,379 contracts have 2+ increases, a few hundred of them by the same step. 3.5 % of contract amounts
have one significant digit, 10.8 % two. Checks (contract-level letters in `tools/korea-label-checks.py`; same window
and long-term exclusion as G5/G6):

- **A1 round-percentage increase**: an increase that is an exact whole percentage of the previous amount and whose
  ratio new/old is not a fraction with denominator ≤ 9 (those are the quantity/period heaps). Sensitivities reported
  next to it: all exact whole-percent increases; and A1 without exactly +10 % (also the VAT rate).
- **A2 same step repeated**: two or more increases of the same percentage (to 0.01) of at least 1 % in one contract.
- **A3 / A4 round contract amount**: the original amount has one (A3) or exactly two (A4) significant digits.
- **A5 / A6 round budget**: the notice's allocated budget (asignBdgtAmt, open-standard notices) has one (A5) or exactly
  two (A6) significant digits; unknown without a notice or budget.
- Expected confounders, reported with the rates: round amounts are typical of private contracts at legal limits
  (K3) and of budgets set before pricing; A3–A6 are rated within buyer and by contract method as a control.

## Standard bid indicators, fixed 2026-10-24 (owner: universal, standardised indicators; seen before: B1, B2, UA-C1, UA-C2 results)

Per [indicator-standard.md](indicator-standard.md): BID-COUNT replaces B1/B2/UA-C1 as one graded indicator with bins
1, 2, 3, 4–5, 6–10, 11+ submitted offers (opening `bids`); BID-VALID has the categories "only one valid of 2+" (`valid`
= 1, `bids` ≥ 2) and "2+ better-ranked rejected" (B6). Each bin is rated against comparisons with the decision rule,
for the collusion, corruption (court) and audit families separately, one per case and all linked tenders. A record's
points are its bin's points. Already seen and not to be used for choosing bins: B1, B2, UA-C1, UA-C2 rates (2026-10-24).
PRICE-RATIO (award ÷ reserve price) is next: bins at the comparison deciles, number of bins by case-held-out
cross-validation, not computed in this step.

## PRICE-RATIO curve, fixed 2026-10-24 (before any bin rate was computed; seen before: K6 ≥ 95 % and UA-C9 ≥ 98 % rates)

Per [indicator-standard.md](indicator-standard.md), kind 3. Tool: `tools/korea-curves.py` (research only).

- **Measure:** the first version's contract amount ÷ its reserve price (예정가격, `reserve_price`), the fields K6 uses.
  Unknown without both. Records, labels, weights and comparisons are those of `tools/korea-label-checks.py` (labelled
  buyer-years, original versions, finality and court weights).
- **Bins:** K equal-count bins with edges at the quantiles of the comparisons' ratios (every comparison record with a
  ratio counts once; labels never place edges); edges that coincide (heaping at the legal lower limits) are merged.
  K ∈ {2, 3, 4, 5, 6, 8, 10, 12, 15, 20}.
- **Number of bins by cross-validation over whole cases:** labelled cases in 5 folds by a hash of the case key,
  comparisons in 5 folds by a hash of the buyer. On the training folds each class's bin distribution is estimated
  buyer-weighted (each buyer counts once, with its largest label weight, as in the decision rule) with 0.5 added per
  bin; the score is the held-out balanced log-loss (the two classes weighted equally, buyer-weighted within each).
  Chosen K: the smallest K whose mean loss is within one standard error (over folds) of the best K.
- **Points per bin:** each bin is rated as a yes/no check (in this bin vs any other known ratio) with the decision rule
  (`propose-indicator-points.decide`: ≥ 10 labelled buyers, shrinkage of 10 buyers, 25th bootstrap percentile).
  Bins with LR below 1 are counter-signals (0 points). No further smoothing; a non-monotone curve is reported as is.
- **Best single cut-off:** "ratio ≥ c" with c at the comparison percentiles 1–99; the c with the lowest
  cross-validated loss of the two-bin split, the c chosen on each fold's training part, and a 200-resample bootstrap
  (cases resampled for labels, buyers for comparisons) for its interval; its points by the decision rule. The former
  95 % and 98 % cut-offs are listed beside it for reference only.
- **Families and basis:** collusion (KFTC) is the decision basis, all linked tenders; one tender per case is reported
  as robustness. Corruption (court) and audit (Board of Audit) families are run and reported separately with the same
  bins (edges from their own comparisons). Nothing is adopted on the site without the owner's decision; BUYER-SHARE,
  SUPPLIER-DEPENDENCE, AMEND-PRICE and BID-GAP/SPREAD (within BID-COUNT bins) follow with the same method.
- **Amendment 2026-10-25 (after the collusion, court and audit curves had been seen):** the cross-validated cut-off
  is found by a loss that has no direction, so it is rated on the side where labels are more common than
  comparisons ("≥ c" or "< c"), not always "≥ c". Prompted by the court family, whose signal lies below its best cut
  (87.8 %) and showed LR 0.77 when rated as "≥ c". Bins are unchanged.
- **Fine scan, owner request 2026-10-25 (the binned curves above had been seen):** award ÷ reserve in 0.1 % bins from
  70 % to 100 % (plus < 70 % and ≥ 100 %), each bin rated with the decision rule (bin vs any other known ratio,
  buyer resamples), Benjamini–Hochberg at 10 % over the bins on the bootstrap share of LR ≤ 1, and a replication test:
  labelled cases split in two halves by hash; the correlation between the halves of the fine-scale label excess
  (log label ÷ comparison share minus its ±1 % moving average) against 500 draws in which both halves come from the
  smoothed label distribution. A fine peak counts as replicated only if the correlation is above the draws' 95th
  percentile and the peak appears in both halves. Descriptive: points stay with the binned curve until the owner decides.
  Tool: `tools/korea-price-ratio-fine.py`; graphs in `~/.cache/contract-signals/korea/plots/`.
- **Fine-scan test corrected 2026-10-25 (after the first collusion graph had been seen):** the first replication
  statistic included the comparison share, which both halves share, so pure noise already correlated (null mean 0.51).
  It now uses the label counts only: each half's counts minus the smooth label curve (±1 % moving average) times the
  comparisons' own fine structure (comparison share ÷ its moving average, so heaping at legal floors is expected), in
  standard units; nulls are
  halves drawn from the smoothed label distribution and random case halves. Also checked at 0.2, 0.5 and 1 % widths.

## One range per continuous indicator, fixed 2026-10-25 (owner; PRICE-RATIO curves and 0.1 % scans had been seen, no other measure's rates)

- **Owner decision:** each continuous indicator gets one signal range [a, b) for now; a second range only where it
  obviously helps (reported, not adopted, until the owner agrees). Multi-bin curves and fine scans stay descriptive.
- **Range:** a and b at the comparison percentiles (1–99, plus the minimum and maximum, so one-sided cut-offs are
  included); only ranges where the training labels' share exceeds the comparisons'. Chosen by the lowest mean
  held-out balanced log-loss of the two-bin split (in range / not), the same 5 case folds; the folds' own choices and
  a 200-resample bootstrap (cases, buyers) reported. Points: the decision rule on "in range".
- **Measures in this step** (`tools/korea-curves.py`, contract fields only):
  - PRICE-RATIO: as above.
  - BUYER-SHARE: the contract's original amount ÷ its buyer's total original amount that year (G3's measure).
  - SUPPLIER-DEPENDENCE: the supplier's total original amount with the buyer that year ÷ the buyer's total (N4's).
  - AMEND-PRICE: last ÷ first amount within 24 months − 1 (G6's); unknown for long-term contracts and incomplete windows.
- **Size control:** BUYER-SHARE and SUPPLIER-DEPENDENCE contain the contract amount, so they are size-like (owner
  rule 2026-10-20). The range is chosen with comparisons reweighted, within each buyer, to the labels' value-band mix
  (labelled amounts ÷ 1.3; bands of `korea-bid-controls.py`), and rated both raw and with the value-band control
  (`korea-bid-controls.analyse`, factor value); the controlled points are the decision. PRICE-RATIO and AMEND-PRICE
  are ratios of the contract's own amounts and are not size-controlled; their value-controlled rating is reported.
- Families: collusion (decision basis), court and audit, all linked tenders; one per case as robustness.
- **Fine-scan test revised 2026-10-25 after Sol's review (all fine results had been seen):** cases are counted at
  most once per 0.1 % bin (a case with many tenders at one price counts once), the null draws each half's case-bin
  counts from the smooth curve × the comparisons' heaping, and the smoother is local-linear (no edge artefacts).
  Checked on synthetic data: planted multi-case peak found (0.47 vs 95th 0.15), one clustered case per bin and a
  linear trend not flagged, 7 of 100 clustered null datasets at p < 0.05. Also: bootstrap draws without labels or
  comparisons rejected, points gated at 10 labelled buyers, and in `korea-curves.py` resampling counts now scale a
  buyer's whole contribution (they had cancelled in the normalisation).
- **FLOOR-GAP, added 2026-10-25 before any rate of it was computed (owner agreed to a floor-relative measure; the
  PRICE-RATIO curves and fine scans had been seen):** winning bid rate minus the opening's stated minimum winning
  rate (낙찰하한율, `sucsfLwstlmtRt` in the KONEPS bid results, `lower_rate` in `korea-bid-features.py`), in
  percentage points; unknown without an opening, a winner or a stated floor (0 = no floor). The floor is the legal X
  (kind 2: KONEPS states the value the applicable rule sets; it matches the 적격심사 and small-quotation tables), the
  distance above it is continuous (kind 3) and gets one range as above. Not size-like. Same opening as the B checks.
  Its values heap below 1.5 points (comparisons' mean gap 1.07); rigged tenders were seen to avoid the floor heaps.
- **Range gate, 2026-10-25 (after the first collusion ranges had been seen):** a range is accepted only if its
  nested held-out loss beats "no split" (log 2) by more than one standard error over the case folds (each fold's
  range chosen on its training part and scored on its held-out part; a first, non-nested version accepted pure noise
  in a synthetic test); otherwise the measure
  gets 0 points and its range is reported only. Prompted by BUYER-SHARE, SUPPLIER-DEPENDENCE and AMEND-PRICE, whose
  best ranges came within 0.003 of log 2 and were near-empty or near-full (noise), while PRICE-RATIO gained 0.11.

## Two ranges for audit PRICE-RATIO, fixed 2026-10-25 (owner chose this after the audit one-range result had been seen)

- **Why only here:** the audit family's one-range search split between the folds (three chose just under the
  reserve, 99.4–100 %, two the low end, 72–88 %), the two-ended pattern of the binned curve and the 0.1 % scan.
  Owner rule: a second range only where it obviously helps.
- **Two ranges:** disjoint [a, b) and [c, d), edges at the comparison quantiles in 2 % steps (plus open ends), each
  range alone with a training label share above the comparisons'. Chosen by the lowest in-sample balanced log-loss of
  "in either range" vs not, nested in the same 5 case folds.
- **Gate:** accepted only if (1) the nested held-out gain over no split exceeds one standard error over the folds and
  (2) the nested held-out gain over the one-range choice (paired by fold) also exceeds its standard error.
- **Points:** the decision rule on "in either range" (one check, one set of points); each range's own rate and LR
  reported. Value-band control reported. Collusion and court stay at one range.

## Counter-ranges and negative points, fixed 2026-10-25 (owner: "maybe negative points for close to floor"; FLOOR-GAP results had been seen)

- **Counter-range:** for a measure, one range [a, b) where labels are *less* common than comparisons, chosen and
  gated exactly like the signal range (nested case folds; held-out gain over no split above one standard error).
- **Negative points (research; changes the decision rule's floor at 0, so nothing goes on the site without the
  owner's decision):** 10 × log2 of the shrunk LR at the **75th** percentile of the buyer resamples (the mirror of the
  25th percentile used for positive points; never below the shrunk LR itself), capped at 0, at least 10 labelled
  buyers. Uncertainty pulls negative points towards 0, as it pulls positive points towards 0.
- **Family scope:** negative points count only within the family whose labels produced them (a near-floor bid argues
  against collusion, not against corruption: the court family's labels sat at the floor). How a family combines its
  positive maximum with a negative check is a scoring-design question for the owner; proposal: family score =
  largest positive points + most negative counter points, floored at 0.
- **First tested:** FLOOR-GAP and PRICE-RATIO, collusion family; court and audit reported.
- **Court and audit stay separate families** (owner 2026-10-25), each with its own ranges and points.

## Group and placement indicators, fixed 2026-10-26 (owner: "test all 10"; no rate of any of them had been computed)

Seen before: B7 same-minute bids (2.5 points, on the site), B9 shared CEO, B10 rotation and B11 repeated quote pair
(no points), the bidder-count controls of 2026-10-24, and, for fixing these rules, only field lists and value
vocabularies (rejection reasons, time format: `bidprcTm` is HH:MM, so a finer submission-time check than B7 is not
possible and the owner's indicator 8 is B7 itself, not retested). Tools: `tools/korea-group-measures.py` (G1–G6),
`tools/fetch-korea-group-inputs.py` (G7, G9, G10 inputs); rated with `tools/korea-curves.py`.

**Notation.** Target T: the opening the B checks use (same choice, same coverage). D: its demand institution
(`dmndInsttCd`). w: its single winner (unknown when the opening has no or several winners). R: T's other bidders
(every bid row, rejected ones included, as in B10). W: openings at D with opening date within 365 days either side
of T's, excluding every order of T's own notice. Known only where bid-history coverage holds (`complete_days` of
`korea-bid-history.py`: the whole 731-day window covered). For a firm f, O_f = the openings of W where f bid,
n_f = |O_f|, N = |W|; n_wr = |O_w ∩ O_r|; "won" = the opening's single winner.

| ID | Measure (continuous unless stated) |
| --- | --- |
| G1 CO-BID | max over r in R of n_wr / (n_w · n_r / N + 1): how much more often the winner meets its most frequent rival at D than their activity predicts. 0 when R is empty or N = 0. |
| G2 ROTATION | Group g = {w} ∪ {r in R : n_wr ≥ 3}. M = openings of W ∪ {T} where at least two members of g bid and a member of g won. 1 − (largest member's wins in M) / \|M\|; 0 when g = {w} or \|M\| < 3. High = the group's wins are shared out. |
| G3 COVER | max over r in R that bid in at least 3 openings of W and won none of them, of the share of O_r won by w. 0 when no such r. High = a rival that never wins at D and keeps losing to this winner. |
| G4 TURF | Winner's bids nationwide with opening date within 365 days either side, T excluded: (its wins at D ÷ its wins anywhere) − (its bids at D ÷ its bids anywhere); 0 when it won nothing else. High = it wins at this buyer and loses elsewhere (allocation by buyer). |
| G5 STABLE-GAP | Over r in R with n_wr ≥ 2 and both bid rates known in at least 3 of the openings in O_w ∩ O_r plus T: the population standard deviation of (r's rate − w's rate), percentage points; minimum over such r. Coded 1,000 ("no repeated pair") when none qualifies. Low = the two firms' bids move together. |
| G6 FUTILE | Share of R whose bid could not win: rejected as above the reserve (예가초과) or below the lower limit (낙찰하한선 미달). Unknown when R is empty. Other rejections stay with B6. |
| G7 PICK-MATCH | Share of R (bidders with both 복수예비가격 picks, `drwtNo1`/`drwtNo2`, getOpengResultListInfoOpengCompt) whose unordered pick pair equals w's. Unknown without w's picks or without R. |
| G9 SHARED-CONTACT (yes/no) | Openings of 2–20 bids: two bidders with different business numbers share a telephone number (digits only, at least 8) or an address (road address + detail, spaces removed). Contacts: KONEPS firm registry (UsrInfoService `getPrcrmntCorpBasicInfo02`: telephone, fax, address; current registration, so closed firms are missing), else the open-standard contracts' winner address and telephone. Contacts held by more than 3 business numbers in that table are left out (shared offices, associations), as in B9. Unknown unless at least 2 bidders have contacts. |
| G10 CONSORTIUM (yes/no) | w and some r in R are both members of one joint contract (계약정보서비스 `corpList`, two or more members) signed within 365 days either side of T. Unknown where the contract download does not cover the window. |

**Comparisons for G7 and G9** (one call per opening or firm on the development quota): every labelled opening, and the
comparison openings whose SHA-256 of `korea-group-sample:<notice>-<ord>` falls in the lowest 5 % (fixed now).

**Rating.** Continuous measures: one range [a, b), case-folded, gated against "no split", as in "One range per
continuous indicator" (2026-10-25); yes/no ones by the decision rule. Families: collusion is the decision basis, court
and audit reported. G1, G2, G3, G5, G6, G7 and G9 rise or fall mechanically with the number of bidders (cartel
tenders have few), so each is also rated with the bidder-count control of `korea-bid-controls.py`
(its `BIDDER_BINS`); the **bidder-count-controlled points are the decision**, the raw ones are reported.
G4 is also rated with the value-band control. Nothing goes on the site without the owner's decision.

**Amendment 2026-10-26, 22:50 (after the first G1–G7 ratings).** The range for G1, G2, G3, G5, G6, G7 and G9 was chosen
on raw values and only rated under the bidder-count control afterwards, so the choice followed the bidder count (cartel
tenders have few bidders) and the deciding control then removed it. From now on, for these measures the
cross-validated range, its nested gate against no split and its bootstrap are computed against comparisons reweighted
to the labels' buyer-weighted mix of bidder-count bins (`BIDDER_BINS`), as size-like measures already are for value
bands; points still come from the bidder-count control. Same rule for every bidder-like measure and family; G4 and
G10 unchanged. A post-hoc threshold scan run before this amendment (diagnostic, `/tmp/gscan/out.txt`) suggested
G6 = 1, G3 ≥ 0.29 and G5 < 0.085 pp; those thresholds are not used.

**Pairs, fixed 2026-10-27 ~02:30 (owner: "test only the pairs which logically/intuitively make sense").** Seen
before fixing: G1–G10 rated singly (0 points each), the court G10 fold breakdown; no pair had been computed. Six pairs,
each one collusion mechanism that needs both parts:

| ID | Pair | Mechanism |
| --- | --- | --- |
| P1 | G1 × G3 | Cover bidding: the winner's regular rival at this buyer never wins and keeps losing to it. |
| P2 | G1 × G5 | Complementary bids: regular rivals whose bid rates move together. |
| P3 | G1 × G6 | Planned losers: the winner meets its rivals unusually often and their bids could not win. |
| P4 | G5 × G7 | One hand prepares several bids: identical reserve-price picks and a stable bid gap. |
| P5 | G7 × G9 | One office: bidders sharing a telephone or address also chose identical picks. |
| P6 | G1 × G10 | Partners posing as rivals: consortium partners within a year who also meet unusually often at this buyer. |

Not paired: G2 (already built on the frequent co-bidders of G1), G4 (allocation across buyers, a different scheme).
**Score.** Each continuous member becomes its oriented percentile rank among all target openings where it is known
(mid-rank, label-blind; high = suspicious: G1, G3, G6, G7 high, G5 low, G5's 1,000 "no repeated pair" lowest). A pair's
score is the smaller of its two ranks ("both unusual"); with a yes/no member (G9, G10) it is the other member's rank
where the flag is yes, else 0. Unknown if either member is unknown. The members are maxima/minima over rivals and may
refer to different rivals (accepted: the per-rival link is not stored). Tool `tools/korea-group-pairs.py` →
`group/measures-pairs.tsv`. **Rating** as the single G checks after the 22:50 amendment: all six are bidder-like
(range, gate and bootstrap against bidder-count-reweighted comparisons; bidder-count-controlled points decide);
collusion decides, court and audit reported. Six tests: a single pass near the gate is reported as possibly chance.

**Amendment 2026-10-27 ~12:50: pairs on the same rival (owner: fix the gap).** Seen before fixing: the pair ratings
above (`group/rate19-*`, 0 points for collusion). Their members are maxima/minima over rivals, so P1–P4 and P6 could
join one rival's G1 with another rival's G3, G5, G6 or G7, which is not the mechanism. From now on each pair is scored
per rival r of T and the pair's score is the maximum over r:

| ID | Score for rival r |
| --- | --- |
| P1 | smaller of R1(g1_r) and R3(g3_r) |
| P2 | smaller of R1(g1_r) and R5(g5_r) |
| P3 | R1(g1_r) where r's bid was futile (G6 reasons), else 0 |
| P4 | R5(g5_r) where r's picks equal w's, else 0 |
| P5 | yes/no: r shares a contact with w (G9 keys) and r's picks equal w's |
| P6 | R1(g1_r) where w and r are members of one joint contract within 365 days (G10 rule), else 0 |

g1_r, g3_r and g5_r are G1, G3 and G5 for that one rival (g3_r 0 when r does not qualify, g5_r 1,000). R1, R3, R5 are
oriented mid-rank percentiles among all (target, rival) rows where the value is known (label-blind). Unknown: P1–P3
where G1 is unknown; P4, P5 where no rival has the inputs (P5: picks of both and contacts of both); P6 where G10 is
unknown. P5 now looks only at winner–rival pairs (G9 looked at any two bidders). Per-rival values come from a history
rebuild (`korea-group-measures.py history`, table `group_rivals`) and `assemble` (`group/rivals.tsv.gz`); rating
unchanged (bidder-like, collusion decides). The earlier version is kept as `korea-group-pairs.py --any-rival`.

## Young winner, bid level, last submission, fast signature, fixed 2026-11-03 (owner: "sure" to these four; no rate of any had been computed)

Seen before: every G/P result above (G7 picks, G9 shared contact, G10 consortium, B7 same-minute: 0 points), K6 and
UA-C9 (award close to the reserve: points), Ukraine R3 young winner and C8 fast signature (no points there). Same
targets T, w, R, label families (collusion, court, audit), one CV-chosen range per measure, bidder-count and
value-band controls, and decision rule as the group indicators; rated with `tools/korea-curves.py`. Tool for the
measures: `tools/korea-new-measures.py` (writes `group/measures-y.tsv`, joined on T).

| ID | Measure (continuous) |
| --- | --- |
| Y1 YOUNG-WINNER | Days from w's business opening date (`opened`, UsrInfoService `getPrcrmntCorpBasicInfo02`, `group/firms.jsonl`) to T's opening date. Unknown when w is not found in the registry (closed firms are missing, a known bias against old cases) or the opening date is after T. Low = young firm. |
| Y2 BID-LEVEL | Median bid rate (% of the reserve price) over every bid of T with a known rate, rejected bids included. High = all bids sit near the reserve (cover bids not trying to win). Unknown with fewer than 2 rates. Correlates with K6 (winner's own rate); its controlled LR is reported next to K6's. |
| Y3 LAST-SUBMISSION | Minutes from w's bid submission (`bidprcDt`/`bidprcTm`, minute resolution) to the bid deadline (`bidClseDt`), and as a yes/no variant whether w's submission minute is the latest among all bids of T (ties count as yes). Unknown without both times. Low = submitted at the last moment (leaked prices). |
| Y4 FAST-SIGNATURE | Days from T's opening date to the date of the contract it produced (open-standard contract `cntrctCnclsDate` of the linked contract, first version). Unknown without a linked contract; negative values are reported, not rated. Low = signed unusually fast. |

Expected, stated in advance: Y1 and Y3 matter more on the corruption side (court, audit) than for cartels; Y2 for
collusion; Y4 mostly reflects procedure type and business type, so it is rated within business type. Nothing goes on
the site without the owner.

## Cover-bid digits and out-of-region winner, fixed 2026-11-03 16:00 (owner: "sure"; no rate of any had been computed)

Seen before: A7 Benford on suppliers' contract amounts (labelled firms deviate less: competitive amounts spread
naturally), round amounts and budgets A1–A6 (no points), every result above. Same targets T, w, label families
(collusion, court, audit), one CV-chosen range per continuous measure, bidder-count and value-band controls and
decision rule as Y1–Y4; rated with `tools/korea-curves.py`. Firm statistics use every bid day file 2008–2026
(`bids/bids/<type>/<day>.jsonl.gz`); a cover bid of a labelled tender counts towards its firm like any other bid.
Only derived numbers per tender are written (no losing bidder's identity), as in `korea-bid-features.py`.

| ID | Measure |
| --- | --- |
| Z1 COVER-BENFORD | Per firm (bidder business number): every bid it did not win (`sucsfYn` ≠ Y) with an amount ≥ 10 KRW; mean absolute deviation (Nigrini) of the first-two-digit distribution (10–99) from Benford's law; firms with ≥ 50 such bids; percentile of the MAD among firms in the same count band (50–99, 100–199, 200–499, ≥ 500). For T: the highest percentile among T's losing bidders that have one. Unknown when none has. High = cover bids unlike natural numbers. Caveat stated in advance: Korean bids are a rate times the base amount, so leading digits partly inherit the base amount's; hence Z2. |
| Z2 COVER-LAST-DIGITS | Same firms and bids, amounts ≥ 1,000 KRW: mean absolute deviation of the last two digits (00–99) from uniform (0.01 each), percentile within the same count bands; for T the highest percentile among its losing bidders. Unknown as Z1. High = hand-picked endings. Firm-wide rounding habits are common, which the percentile against other firms absorbs. |
| Z3 OUT-OF-REGION | Yes/no, rated as a category (no range): T's notice is region-restricted (`rgnLmtYn` = Y) with a non-empty eligible-region list (`prtcptPsblRgnNm`), w's registered region is known (the contract's supplier region), and w's province (normalised: 서울특별시 = 서울 etc.) is not among the eligible provinces. Clear when restricted and inside; unknown when not restricted, no list, or no region. Caveat stated in advance: the supplier region is the firm's current registration, so a firm that moved after T reads as outside; the share of hits where the firm's region in another contract of the same year is inside is reported. |

Expected, stated in advance: Z1 and Z2 matter for collusion (cover bids), little for court or audit; Z3 for the
corruption side. Z1–Z3 are scored only for competitive tenders with a bid opening on file (Z3: with a notice).
Nothing goes on the site without the owner.

## Term extension, firm capacity, notice changes, advance specs, procurement plans, fixed 2026-11-04 15:30 (owner: "sure do 1 2"; no rate of any had been computed)

Seen before fixing: every result above; for these sources only column lists, fill rates, one example per column
(`research/korea-new-apis-fields.md`), rows per year, link coverage by year, and, label-blind on all 2015 and 2020
works and services contracts, how the period text compares with the dates (unchanged contracts, change order 00: 94 %
agree within a day, 0.7 % run longer; changed contracts: 45 % run longer). Same targets T, w, R, label families
(collusion, court, audit), one CV-chosen range per continuous measure, bidder-count and value-band controls (V1, V2
with the value-band control as size-like), and decision rule as Y1–Y4; rated with `tools/korea-curves.py`. Sources:
계약정보서비스 day files (`korea/contract-info`, every version of a contract appears once, as its latest change order),
UsrInfoService firm registry, BidPublicInfoService02 change history, 사전규격 (`korea/prespec/spec-*`, `objection-*`,
from 2002) and 발주계획 (`plan-*`, from 2008). Names and contacts of officers, objection writers and CEOs stay in
the private tables as link fields and are never published; free-text remarks are not read.

**Links.** A contract-info row joins T through its notice number (`ntceNo`, first 11 digits as `bidNtceNo`) and the
winner (`corpList` business number). A notice joins its advance spec through the notice's `bfSpecRgstNo` or the spec's
`bidNtceNoList`, and its plan through the notice's `orderPlanUntyNo` or the plan's `bidNtceNoList`. Both carry links
only from 2016 (0 % before, about 50–99 % after, by kind), so S and L measures are decided on tenders noticed from
2016-01-01; older tenders are unknown for them (no title matching). The number of labelled tenders each measure
covers is reported before any rate, and a measure with fewer than 10 labelled buyers covered in the deciding family
is reported, not rated.

| ID | Measure |
| --- | --- |
| E1 TERM-EXTENSION | Works and services: (total completion date − start date + 1) − the days in the period text (`cntrctPrd` "… N 일"), as a share of N. Works: `cbgnDate`, `ttalCcmpltDate`; services: `wbgnDate`, `ttalScmpltDate`. Unknown without the text's day count or either date, or for goods. High = the term grew after signature. Rows of change order 00 are kept (mostly 0, the noise level). |
| V1 CAPACITY | Contract amount (`totCntrctAmt`, KRW) ÷ max(1, w's employees, `emplyeNum`), as a percentile among contracts of the same business kind and year. Employees are the current registry value (closed firms missing, a firm that grew reads as larger then): the hit share among firms registered after T is reported. High = a large contract for a small firm (shell or pass-through). |
| V2 OVERLOAD | Value of w's other contracts (all buyers, contract-info) running on T's signature date (start ≤ date ≤ total completion), ÷ max(1, w's employees), percentile as V1. Unknown without employees or with no dated contract of w. High = more work than the firm can do itself. |
| H1 NOTICE-CHANGES | Number of distinct change times (`chgDt`) among T's change-history records (`getBidPblancListInfoChgHstry{kind}02`, all orders), leaving out records whose item (`chgItemNm`) names bidder entries (contains 사업자등록번호: bid amount and rate rows, not notice changes). 0 when the notice has none. |
| H2 LATE-CHANGE | Days from T's last change record to its bid deadline (`bidClseDt`). Unknown without changes. Low = changed just before closing. |
| S1 NO-PRESPEC | Yes/no: T has no advance spec. Rated within business kind and the buyer's year (only buyers with at least one advance spec that year, so rules on which buyers must publish one do not drive it). |
| S2 COMMENT-WINDOW | Days from the spec's posting (`rcptDt`) to its comment deadline (`opninRgstClseDt`). Low = little time to object. |
| S3 OBJECTIONS | Number of objections (`objection-*`, joined on `bfSpecRgstNo`; reply number `rplyNo` 0 only, higher numbers are replies to it) to T's spec. 0 with a spec and none. High = complaints about a restrictive spec. |
| S4 OBJECTOR-WON | Yes/no: a firm that objected to T's spec (`mkngCorpNm` of reply-0 rows, name normalised as in `match-korea-kftc-tenders.py`) is w. Clear when objections exist and none matches; unknown without objections. |
| L1 UNPLANNED | Yes/no: T has no procurement plan, rated as S1 (buyers with at least one plan that year). |
| L2 PLAN-GROWTH | T's estimated price (notice `presmptPrce`, else the award amount) ÷ the plan's `sumOrderAmt`. Unknown without both. High = the purchase grew after planning. |
| L3 METHOD-CHANGE | Yes/no: the plan's method (`cntrctMthdNm`) is open competition (일반경쟁) and T's is not (restricted, nominated or negotiated). Clear when both are open; unknown otherwise. |
| L4 PLAN-SPLIT | Yes/no: T's plan line lists two or more notices (`bidNtceNoList`), a possible split. Clear when it lists one. |

Expected, stated in advance: E1, V1, V2, S2, S4, L2 and L3 belong to the corruption side (court, audit), H1, H2 and S3
to both, L4 and S1 mostly to corruption; for collusion only H2 and S3 may matter. Inputs still to fetch before rating:
the full firm registry list (UsrInfoService by registration window; the 17,637 firms of the G9 sample do not cover all
winners; about 1,000 calls) and the notice change history. The change history by date runs to 10,000–22,000 goods rows
a day (about 60,000 calls in all), so it is fetched per notice (`inqryDiv=2`, `bidNtceNo`) for every labelled opening
and the G7/G9 comparison sample (SHA-256 of `korea-group-sample:<notice>-<ord>` in the lowest 5 %), and H1 and H2 are
rated on those comparisons only. Both fetchers drop personal fields. Tools: `tools/korea-new-sources.py` (tables from
these sources), measures written to `group/measures-e.tsv`, joined on T.
Nothing goes on the site without the owner.

## DRAFT, not fixed, not rated: estimated price equals the plan amount net of VAT (2026-11-09; waits for the owner)

Seen while rating L2 (results, "Procurement plans"): the cross-validation picked the single point 0.9091 = 1/1.1, for
49 % of audited tenders against 18 % of comparisons (LR 2.4 raw, 1.44 within value bands; gate not accepted). The price
then did not move after planning. Proposed check, to be fixed before any further rate:

- **L5 plan price carried over:** the notice's `presmptPrce` × 1.1 equals the summed `sumOrderAmt` of T's plan lines,
  within 0.01 % of it (rounding to KRW and to the thousand). Signal if equal; clear if the tender has a plan line and
  an estimated price and they differ; unknown otherwise. Goods, services and foreign tenders only until the works plans
  arrive.
- **Which results count:** the idea came from the audit labels, so the audit rate is not independent evidence and is
  reported as such. The rigging and court families have not been read for this exact equality and are the real test.
  Report the share of comparisons that hit it per business kind first: a tax-exempt or routine kind that always copies
  the plan would make this a kind effect, and the value-and-type control is the decision basis, as for L1–L4.
- **Caution:** a price that matches the plan may be ordinary practice (a buyer that plans carefully). The 1.44 within
  value bands is about 5 points before uncertainty. Nothing goes on the site without the owner.

## Floor bands, bid-count bands and two merges, fixed 2026-11-09 (owner: "split indicators which are already scoring points, merge indicators which aren't"; "sure lets test")

Seen before fixing: every Korean result above, including raw office-weighted rates of the three floor bands on the
pooled labels (exact 9.5 % vs 22.5 %, near 6.9 % vs 55.9 %, above 83.6 % vs 21.6 %) and the bid-count rates. These
are therefore checks of a shape already partly seen, not blind tests; the merges have not been seen combined.

Bands (one measure each, mutually exclusive; status signal for the band, clear for the rest of the measure's known values):

- **F1 exact at the floor:** FLOOR-GAP = winning rate − stated floor, 0 ≤ gap < 0.01, stated floor > 0.
- **F2 close to the floor:** 0.01 ≤ gap < 1.01, stated floor > 0. Above it stays B12 (gap ≥ 1.01).
- **Bid count:** the existing bins 1, 2, 3, 4–5, 6–10, 11+. No new definition.

Merges (signal if any part signals; clear only if both are clear; otherwise unknown):

- **M1 contract changed:** G5 3+ changes or UA-C11 price increase.
- **M2 coordinated bids:** B4 low dispersion or B7 same-minute bids.

Decision basis: pooled rigging + court labels, buyer resampling, 25th percentile, MIN_BUYERS 10. Controls: F1, F2 as B12
(competition state × value × type × period); bid-count bins each against every other bid count (value × type × period),
since they replace BC2's clear side rather than add to it; M1 value × type × period; M2 two bids × value × type × period.
A band with LR below 1 earns negative points from the 75th percentile, as FLOOR-GAP's counter-range. Any new or changed points
must also keep false points near the placebo's target (tools/korea-case-placebo.py test2). B8 and its 0.7 are replaced by F1.


## Early termination, fixed 2026-11-10 (owner: "sure" to testing it; no rate of it had been computed)

Korea has no termination field (contract-info and the open-standard contracts carry amounts, dates and change
times, no 해지/해제 status), so Ukraine's C14 (terminated with less than 90 % paid) is read through the amounts:

- **UA-C14 early termination (cut below 90 %):** within the two-year window used by UA-C13, the contract's last total
  amount (총계약금액, else this year's amount) is below 90 % of its original amount. Clear: window complete, amounts
  known, last ≥ 90 % of the original. Unknown: window not complete, long-term (장기) contracts (their yearly amounts
  are not a total), or no amount. It is the deep tail of UA-C13 (any cut, no points), so a cut for a smaller quantity
  and a terminated contract are not told apart; read it as "most of the contract was not delivered".
- Decision basis as the 2026-11-09 bands: pooled rigging + court labels, buyer resampling, 25th percentile,
  MIN_BUYERS 10, controlled for value × type × period (as M1). Audit family reported apart. An LR below 1 earns no
  negative points (it is not a counter-range of a scored check).

## Shopping-mall second-stage call-offs: MAS-PRICE, MAS-STEER, fixed 2026-11-10 (owner: "sure"; no rate of either had been computed)

MAS-SPLIT and MAS-BUNCH (ideas of 2026-11-06) are not testable: the only call-off labels are KFTC bid rigging in
second-stage competition (`ftc/extract/mas-links.jsonl`, `link = amount`: 572 requests, 3 cases, 204 buyers, five
goods classes of pipes and manholes, 2011–2016), and every one of them is above the second-stage threshold by
construction. They are tested instead on:

- **Universe:** Data Hub UI-ADOXFA-190R item lines (`datahub-items/<class>/<year>.csv.gz`, the five classes,
  2010–2016) that are delivery requests (계약납품구분 납품), MAS (MAS여부 Y) and second-stage (이단계경쟁제안서제출여부 Y),
  original version (변경차수 00). A request = its lines summed over every class file. Labelled = the request numbers
  in the links; comparisons = every other such request. Buyer = 수요기관코드; case = the KFTC case number.
- **MAS-PRICE:** per line, unit price (계약납품단가) ÷ the median unit price of the same product (물품식별번호) over the
  other second-stage requests of the same calendar year (at least 3 others, else the line is unknown); the request's
  value is the supply-amount-weighted mean of its known lines. High = little discount won in the competition.
- **MAS-STEER:** the request supplier's share (사업자등록번호) of the buyer's second-stage supply amount in the same
  8-digit class and calendar year, this request left out; unknown when the buyer has no other such request.
- **Rating:** the korea-curves machinery as for every continuous Korean measure: one CV-chosen range with the nested
  gate, buyer resampling, 25th percentile, MIN_BUYERS 10, value-band control deciding (amounts include VAT; labels ÷ 1.3).
  Also reported: one per case.
- **Caution, fixed now:** three cases only, and the cartels may have held most of the second-stage market in these
  classes and years, so comparisons are partly rigged too (which biases toward no effect). A result is evidence about
  these three pipe cartels, not about call-offs in general; nothing goes on the site without the owner.

## Investigator patterns: raw measures (owner revision, 2026-11-13)

Source: [investigator-patterns-2026-11-13.md](../investigator-patterns-2026-11-13.md), rows 1–22.
This revision replaces the numeric rules in both investigator batches. It does not alter any earlier
country checks, public scores, labels or label weights. Already covered elsewhere: #1 = K2/K1;
#11 = G3/B10/P1; #12 partly S1–S4; #13 = V1/V2. #4/#5a/#16 require undownloaded goods
lines; #14 lacks historical exclusions; #18 lacks national subcontract data; #21 lacks complaints.
These remain unavailable here, rather than being given invented zeroes or new surrogate checks.

`tools/korea-pattern-checks.py` and `tools/korea-pattern-bids.py` read the existing
`tools/korea-case-placebo.py` export (pooled rigging, court and audit labels, contracting-office
buyers). The first eight columns, including case IDs, groups and weights, are preserved. Numeric
columns contain raw values, with an empty cell for unknown, not zero. Only the two pure facts
below remain s/c/u. No deciles or hand-selected intervals are emitted as checks.

| Check | Measure definition (unit); applicable universe |
| --- | --- |
| R6a/R6b, merged | Signed percentage change from original amount to latest available amendment amount, for works. Original and latest amounts must be known and original positive. Includes unchanged and decreasing amounts. No increase prefilter or fixed follow-up window. Companion: days from original signature to latest version signature, unknown if undated. These are observed-to-date measures, not complete-lifetime outcomes. |
| R7a | Number of consecutive calendar years, ending at this private contract's signature year, with an observed private award to the same buyer/supplier; only records through this signature date. No first-office-year minimum. Left-censored by available history. |
| R7b | Number of observed private contracts for the buyer/supplier on the signature date, including this contract (contracts). The day is the definition of simultaneous signing, not a cutoff. |
| R8 | Minimum absolute distance in days to a competitive original award to this supplier for this business type at another buyer, for private awards citing the specified sole-source legal grounds. No year window; unknown if no such observed award or missing supplier/type. |
| R9 | Days since the most recent earlier competitive original contract with the same buyer and exact normalised title, for private awards. No 300–430-day window or minimum title length. Empty normalised titles are unknown; titles are hashed before spill storage. |
| R17 | Days since the most recent earlier design service (title contains 설계) to the same buyer/supplier, for works/goods awards. No 548-day window. |
| R19 | Minimum absolute distance in days to a different supplier's original contract at the same buyer sharing a validated phone-ID or address-ID. No 365-day window. Unknown if no observed match; contact text is neither written nor printed. Validity excludes missing strings and strings made solely of zeroes/punctuation/whitespace, without a minimum length. |
| R20 | Binary: signed before opening, with notice and both dates known. |
| R22 | Binary: competitive award without a notice number. |
| R2 | Percentage change of latest notice estimate from the explicitly linked earlier notice estimate; earlier amount positive, both known. The explicit earlier-notice relation is not proof of tender failure. |
| R3 | Winning bid rate (percent) and mean winning bid rate of this office's earlier observed openings (percent), excluding the focal date and later openings. Replaces share above 98% with the unthresholded rate distribution's mean. No calendar-year window, other-opening minimum, or complete-day-file cutoff. A missing rate is omitted from the mean; no earlier known rate means unknown. |
| R10/R10x, merged | (Second-lowest positive bid − lowest positive bid) / lowest positive bid × 100 (percent). Two positive amounts are mathematically necessary to define the gap; the earlier three-bid minimum is removed. No deciles or 0.01% cutoff. |
| R5b | For each focal losing bidder against the focal winner at the same buyer, over all strictly earlier observed openings: repeat count, nearest absolute loser/winner ratio difference × 100 (percentage points), and days since latest pair encounter. Contract measures are respectively maximum count, minimum ratio difference, and minimum elapsed days across focal losers. The minima can refer to different historical openings; they are separate measures, not a joint rule. No 365-day window, 0.1pp tolerance, or repeated-hit minimum. No eligible historical encounter means unknown distance/gap; a known focal losing bidder can have zero observed repeats. |

Contract originals are ord 0. Business and procurement-method categories retain their source meaning.
Title normalisation removes brackets, digits and formatting as before. Bid opening selection retains
the previous choice: latest order with this supplier winning, else latest winning order; for the gap
alone, a latest opening without a winner is also usable. Lots under one notice/order remain pooled;
repeated identical bidder/amount records are deduplicated. Same-day prior bid histories are excluded
because a reliable within-day order is not available.

Rating: `--rate OUT.json` adapts these existing export rows to `korea-curves.Data`, then calls
`cv_range` and `best_range` with the existing comparison-percentile candidate edges. Label folds
use the existing case hash and comparison folds the buyer hash. The nested gate accepts only when
mean held-out gain exceeds its standard error, exactly as the existing curve code. A chosen interval
is rated through `korea-curves.rated` / the existing `propose-indicator-points.analyse`; report the
chosen [a,b), gate result, labelled and comparison buyer-weighted shares, shrunk LR and its 95%
interval. Raw LR and the full existing rating are also in JSON. Binary facts use that same existing
rating. No new minimum buyer count is introduced. Unsupported measures explicitly report no range
and the reason; the existing rating's internal statistical settings are reused unchanged. A rejected
range receives no decision points. Only one interval per measure is tested; no second interval is
justified by the bounded sample. Infinite bounds mean open ends.

Storage and coverage: scan source SQLite tables and gzip files sequentially, never SSH or fetch;
intermediate histories, amounts, contacts, notices and bids spill into SQLite under `--temp`
(default `~/.cache/contract-signals/spill`, explicitly reject `/tmp`). Only IDs, hashed titles and
numeric/category fields enter the spill, never names, phones, emails or addresses. SQLite temporary
sorts use the same directory. Histories describe available records, not certified complete coverage.
Missing source files/fields/matches give unknown measures; zero is reserved for an observed numeric
zero. Day-file counts do not establish completeness and are no longer a cutoff. Exposure lengths
and source coverage must accompany interpretation; sample results are never population calibration.

Sample: `--sample N` bounds each version database and each contact table to N returned records,
and announcement and bid streams to N records each. `--sample-year YYYY` additionally restricts
export rows, returned versions and daily input files to that year; a SQLite source scan may read
other years while filtering. Sample output contains only contracts encountered in the bounded
version scan and is labelled partial. Full runs omit these two arguments. Progress JSON beside each
output records stage, done/total (unknown totals and ETAs are null), rate, elapsed time and last error.
The runner `tools/runs/korea-patterns-1113.sh ROWS OUTDIR [sample options]` reuses existing labels,
writes both numeric exports and ratings, and sets a 3 GiB address-space ceiling. Override its spill
location with `KOREA_PATTERN_TEMP`. No result is promoted to the site by this job.

Bounded verification (2026-11-13, no full run): existing audit export, `--sample 100000
--sample-year 2009`. Both exports have 5,406 rows. The final runner exited 0 in 76.99 seconds,
peak RSS 124,704 KiB (3 GiB address-space ceiling enabled). R3 winning rate selected
[87.99452, 97.5772), labelled/comparison shares .857/.518, shrunk LR 1.271
[.992, 1.748]; R10 selected [.2741628079, .5480110845) percent, shares .286/.035,
LR 2.174 [.588, 6.095]. Neither interval passed nested CV. Other numeric measures lacked
labelled values or two scorable folds; their JSON entries state the reason and known counts.
Binary R20: shares 0/0, LR .5 [.417, .625]; R22: 0/.243, LR .5 [.4, .625]. These are
partial-history smoke-test results, not evidence to publish or deploy. Runtime artifacts and
progress: `data/private/korea-pattern-sample/final/` (ignored private directory).

Additional in-memory fixtures verified long distances beyond the former windows, unchanged/raw
counts, unknown amounts/dates/history, title normalisation without a length minimum, and raw bid
ratio differences. A separate synthetic CV fixture exercised an accepted nested range and the
existing LR interval; it is not Korean evidence.

Exact full command (not executed):

```sh
bash tools/runs/korea-patterns-1113.sh \
  /mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz \
  /mnt/data/contract-signals/korea/eb/audit/continuous
```

Provisional planning estimate: 2–6 hours, peak RSS about 1–2.5 GiB (runner enforces a 3 GiB
address-space ceiling), with disk spill potentially in the tens of GB. Full performance is not
measured: source filtering, history sizes, network-mount throughput and indexed history queries
can change these estimates substantially. The sample primarily verifies correctness and resource
bounds of the execution path; it cannot establish full-run throughput or a full-population peak.
