# Romania investigator-pattern measures

Research only. Owner rule: emit raw numeric values per contract, then select one
interval [a, b) per measure with the existing case/buyer-held-out curve code.
No fixed feature cutoffs, minimum sample counts, lookback windows or title-overlap
requirements. Missing evidence is unknown (JSON null), never numeric zero.
Only this plan and `tools/romania-pattern-checks.py` are changed by this task.

## Progress

Done 3/3: implementation, focused verification and final sample complete.
Rate: three stages complete; ETA zero; last error: none.
No full run. Runtime file-output status is the requested output stem plus `.md`:
done/total, rate, ETA, elapsed time and last error. The short stdout-only smoke
run uses `--out -`, creates no files and reports progress on stderr.

## Inputs checked, before declaring fields missing

Read `tools/romania-bid-rigging-checks.py`, its plan/results, the investigator
list (rows 1–22), and the owner's-investigations cross-country table. Inventoried
all 56 normalized gzip files (2007–2025; 146,860,546 compressed bytes) and the
headers of the 58 downloaded CSV/XLS/XLSX exports (3,366,615,353 bytes), including duplicate/excluded
exports. Spreadsheets are identified by magic bytes, not filename suffix. Header
rows with report titles are skipped. Only field names/counts were printed.

The older raw schema (2007–2021, and parts of 2022) includes fields discarded by
normalization: `ValoareEstimataParticipare` / `VALOARE_ESTIMATA_PARTICIPARE`, its
currency, `DataAnuntParticipare`, `DataAnuntAtribuire`, `CastigatorAdresa`, and
`Subcontractat`. The latter is a yes/no flag, not a subcontractor identity.
2022 Q1 instead has `VALOARE_ESTIMATA_RON`; 2022 Q4 has `Valoare estimata` and
`Moneda`. Newer exports lack estimates, offer counts and contract titles in
many quarters. `Denumire CPV` is a category description, not a contract title.
2023 notice dates use `DATA_PUBLICARE_AI` or `Data publicare anunt initiere`;
2024–2025 have two identically named `Data publicare` columns immediately after
their respective notice-number columns. Dates exist even when the normalized
record discarded them. No SEAP export contains bid closing dates.

The separate TED cohort is limited to three buyers and 2024–2026; its coverage
file explicitly excludes modification notices. Its XML does contain duration,
overall estimated quantity and subcontracting terms. A read-only scan of all
299 downloaded XMLs found 172 native SEAP notice references, with **zero** overlap
with proven-procedure notice references; its three buyer IDs also have zero
overlap with explicit buyer CUIs in the proven-procedure file. No exact labelled
join is available for those extra fields, so they cannot rate rows 4/16/18 in
this universe. It is not a national bidder, registry, complaint or historical-label dataset. Missing below means missing
for a matchable check in this labelled SEAP universe, not that Romania never
publishes the information elsewhere. Council decision texts describe selected
schemes; they cannot supply a check only to the labelled side.

## Measure definitions replacing the old rules

The rows below cover investigator patterns 1–22. Unavailable fields remain
unavailable; no labels or inferred substitutes are used to manufacture features.

| Row | Measure / availability | Previous fixed definition removed |
|---|---|---|
| 1 | Unavailable: failed-round status, links and rejected/losing bids | Unimplemented |
| 2 | Unavailable: linked failed rounds with unchanged scope | Unimplemented |
| 3 | P03-RATIO: award / estimate × 100 (%), same currency RON and unambiguous notice-to-contract join. P03-BUYER-GAP: mean absolute distance of distinct buyer award ratios from 100 (percentage points), attached to each contract | At least five awards, at least 80% within 98–100% of estimate |
| 4 | Unavailable: quantities/unit prices and duration | Unimplemented |
| 5 | Unavailable: priced lines and independent losing bids | Unimplemented |
| 6 | Unavailable: linked amendments and effective dates | Unimplemented |
| 7 | P07-YEARS: consecutive observed years ending in the contract year with direct awards to the same buyer/supplier pair (years); known competitive contract is zero, missing procedure/pair/year is unknown | Current direct award and preceding two years, requiring three years of coverage |
| 8 | Unavailable: exclusive-supplier legal ground | Unimplemented |
| 9 | Latest strictly earlier signed contract with same buyer, normalized title and CPV, across all observed history: P09-TRANSITION is competitive-to-direct (binary); P09-OFFER-DROP is earlier minus current offer count (offers); P09-DAYS is elapsed days | Previous calendar year only; direct transition OR at least five offers dropping to one |
| 10 | Unavailable: losing bid amounts | Unimplemented |
| 11 | Unavailable: losing bidder identities and histories | Unimplemented |
| 12 | Unavailable: restrictive specification clauses in the labelled universe | Unimplemented |
| 13 | Unavailable: incorporation, employment, revenue, reference jobs | Unimplemented |
| 14 | Unavailable: historical exclusion periods and payments | Unimplemented |
| 15 | Unavailable: all bid prices and disqualifications | Unimplemented |
| 16 | Unavailable: tendered/awarded item quantities and item outcomes | Unimplemented |
| 17 | Same buyer/supplier, latest strictly earlier category-compatible design: P17-DAYS is elapsed days; P17-WORDS is substantive title token intersection size (words), with no minimum token length or overlap | Within 548 days, at least two shared words, at least 548 days of prior observation |
| 18 | Unavailable: subcontractor identities/addresses and reverse links | Unimplemented |
| 19 | Unavailable: co-bidder identities and contacts/staff | Unimplemented |
| 20 | P20-REVERSED: signature before initiation publication OR award publication before initiation publication (binary); missing both comparisons is unknown | Binary chronology retained; closing date unavailable |
| 21 | Unavailable: lot-linked upheld procurement complaint | Unimplemented |
| 22 | P22-MISSING: distinct buyer awards missing any of procedure, offer count or amount / all distinct buyer awards × 100 (%) | At least 20% missing |

Row 3 uses raw ratios and their buyer mean absolute distance, replacing
the nested near-ceiling-share cutoff instead of hiding a fixed ratio band inside
another continuous measure. A single valid ratio suffices for a mean. The 100
reference and percentage conversion are the definition of equal monetary values,
not a chosen risk threshold. Buyer aggregates use the entire observed history,
without an annual or fixed-day window; calendar years remain only the natural
unit of the consecutive-years measure. No second interval is prescribed: there is no
sample evidence that justifies a second mode.

Row 7 measures an observed streak, not verified complete historical coverage.
Non-direct contracts are zero by definition; absent identities/procedures are
unknown. Same-day splitting against historical legal limits remains untested.
Row 9 has no annual lookback; no earlier match means unknown. Tied earlier
contracts must agree on the method/count or that measure remains unknown.
A missing earlier offer count does not erase known elapsed days.

Row 17 retains the existing semantic CPV mapping: design 7122/7132 → works 45,
software design 7224 → software 48. Codes identify categories, not numeric cuts.
No title similarity threshold selects the predecessor; the latest compatible
design supplies both elapsed days and word overlap as separate measures. Tied
latest designs with different overlaps give unknown overlap. Non-production
contracts and absent earlier designs are unknown. Common procurement words and
the inherited semantic stopwords are excluded, with no token-length cutoff.
These are partial screens; changed scope and design-and-build remain lawful
look-alikes. The numeric measures are rated separately, never combined by an
extra uncalibrated AND/OR rule.

## Labels and calibration reuse

The existing Romania main executes through its existing tightly checked AST
adapter. Only its unconditional identifying ambiguity export is suppressed and
the already constructed weighted-all-procedures rows are returned at `--rows`.
Notice/fallback matching, reviewed choices, appeal weights, comparison selection
and label deduplication are unchanged. Existing diagnostics are discarded without
printing identities. Each returned row keeps groups, buyer and weight; `case`
is its existing decision identifier. No label loader is reimplemented.

`korea-curves.py` supplies Data, cv_range, best_range and rated directly;
its `pp` reference is Romania's existing live rating module. Numeric values use
the shared comparison-percentile grid and shared folds (label cases held out,
comparison buyers held out). The reported interval minimizes the CV loss matrix.
For the acceptance gate each training fold selects its own best_range; its
held-out gain over log(2) must exceed one standard error across folds, exactly
as Korea and France. Two scorable folds are necessary to estimate that error,
not an extra minimum-evidence threshold. No new minimum buyer/count gate is
added. No known labels/comparisons, no scorable folds or no eligible enriched
interval is explicitly non-estimable and not accepted. Sparse training folds
that cannot select a valid split cannot pass the gate.

`rated` reuses existing buyer-weighted labelled/comparison shares, LR and buyer
bootstrap intervals. Binary truth values are rated directly without numerical
range optimization. Rejected numeric ranges receive zero decision points even
if their descriptive in-sample LR exceeds one. Existing live prior/bootstrap
and points policy are inherited, not retuned here. No additional controls or
second-range searches are introduced.

JSON contains every retained contract's raw measure dictionary with numeric
in-run ID only; missing values are null. Per-measure results contain chosen
bounds, acceptance, held-out gain/SE, known/unknown counts and the inherited
rating including both shares and LR interval. Open bounds serialize as strings
`-inf` and `inf`; nonfinite undefined statistics serialize as null. Markdown
and stdout contain aggregate results only. `--out -` constructs and validates
the same JSON in memory but emits only the aggregate Markdown and writes no files.

## IO, privacy and resource scope

`--temp` defaults to `~/.cache/contract-signals/spill`; /tmp is rejected for
both spills and output. The runner currently needs no spills. `tempfile`'s
default is set to the requested disk path for library temporary files.
Normalized and raw exports are streamed sequentially; binary workbooks are
read sequentially into memory before local seeks by xlrd/openpyxl. No network
requests. Raw joins use source plus identifiers; contradictory joins remain
permanently unknown. Header detection requires actual join keys instead of an
arbitrary minimum number of mapped fields.

`--sample N` retains at most N candidate rows per year, with unchanged legacy
matching subsequently deciding labels. Both legacy passes see the same cached
subset. Raw scans stop after reaching selected rows where possible, so records
examined can exceed N. This is a biased execution sample: histories and buyer
denominators are truncated and these ratings are not research findings.
Output contains only aggregates, field definitions and IDs; no names, contact
information, addresses or source row texts. Output files must be outside the
repository and must not already exist.

Inherited universe limitations remain: KEEP omits lot; legacy hash-based source
deduplication can collide; notice prefixes are stripped; name fallback and
source-year fallback are unchanged; legacy signed() discards January 1 dates.
Only feature aggregation preserves enriched lot keys. Missing fields can track
schema changes. Comparisons are unlabelled, not proven clean. Zero binary hits
on both sides can yield LR below one under inherited smoothing; that is not
evidence that a never-observed pattern is protective.

## Verification and commands

Focused in-memory checks passed: raw ratios with a single eligible award,
a design 731 days earlier with one shared word, a one-offer decline, a binary
method transition, known zero versus unknown, missing histories/dates, and empty
or constant CV input. No test files were added.

Final small sample (stdout only; no temporary or result files):

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python tools/romania-pattern-checks.py --sample 200 --temp /home/lasu/.cache/contract-signals/spill --out -
```

Exit 0; 44.69 seconds; peak RSS 287.4 MiB. Retained 2,048 buyer rows;
rated 460 rows: 21 labelled, 439 comparison, 14 labelled buyers. Raw enrichment
examined 272,877 records sequentially, matched 2,021 contracts and left 27
contradictory joins permanently unknown. No spills, output files or network
requests. JSON serialization was validated in memory. Focused checks passed
again after changing aggregates to the full observed buyer history.

| Measure | Chosen [a, b) / binary | CV accepts | Labelled share | Comparison share | LR [95% interval] |
|---|---|---|---|---|---|
| P03-RATIO | [75.04717532, 99.99448072) | No | 100.00% | 40.60% | 1.549 [1.211, 2.147] |
| P03-BUYER-GAP | [-inf, 26.67512062) | No | 37.10% | 28.40% | 1.125 [0.899, 1.876] |
| P07-YEARS | [-inf, 1.72) | Yes | 100.00% | 84.60% | 1.127 [1.028, 1.331] |
| P09-TRANSITION | true | N/A: binary | 0.00% | 0.00% | 0.917 [0.733, 0.917] |
| P09-OFFER-DROP | [-0.92, 0.84) | No | 100.00% | 88.50% | 1.026 [1.014, 1.113] |
| P09-DAYS | [-inf, 67.2) | No | 100.00% | 52.10% | 1.078 [1.021, 1.495] |
| P17-DAYS | Not estimable | No | NA | NA | NA |
| P17-WORDS | Not estimable | No | NA | NA | NA |
| P20-REVERSED | true | N/A: binary | 0.00% | 0.00% | 0.449 [0.426, 0.493] |
| P22-MISSING | Not estimable | No | NA | NA | NA |

Not-estimable means no chosen enriched interval can be rated from this sample;
it is not a zero raw measure. The sample is too limited to justify a second
range or any substantive finding. Noninteger bounds on integer-valued measures
are inherited comparison-quantile interpolation, not hardcoded counts.

Exact full command, supplied only and NOT executed (existing spill directory):

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python tools/romania-pattern-checks.py --temp /home/lasu/.cache/contract-signals/spill --out /home/lasu/.cache/contract-signals/spill/romania-pattern-checks-continuous-full
```

Estimated full run: 10–40 minutes, 1–2 GiB peak RSS, unmeasured. This allows
two sequential normalized loader passes over approximately 147 MB compressed
per pass, raw enrichment over up to 3.37 GB, workbook materialization and shared
rating. Cold network-mount throughput may extend elapsed time. Sample timing
cannot scale linearly because raw prefixes and workbook overhead dominate.
