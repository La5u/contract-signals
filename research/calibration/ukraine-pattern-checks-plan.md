# Ukraine: investigator-pattern raw measures

Scope: rows 1–22 of `research/investigator-patterns-2026-11-13.md`, AMCU cohort only. Numeric checks emit raw contract-level values, with null for missing or inapplicable context. Counts are numeric measures too. Pure facts remain binary. No score/site changes or network access. Full metadata/rejection and cached-comparison audits are distinct from a full calibration run.

## Existing sources and eligibility

The checker reuses `ukraine-round-amend-checks.py` paths, offline `Fetcher(network=False, budget=0)`, candidate lot/bid selection, rejection and contact/address helpers. Inputs:

- `research/labels/ukraine-amcu-plus-linked-cohort.json.gz`: 11,462 contract rows.
- `research/labels/ukraine-amcu-one-per-case-candidate-features.json`: existing retained positive IDs for the sensitivity variant; no case-selection reimplementation.
- `research/labels/ukraine-amcu-plus-linked.json`: existing `reyestr_id` → `case_number` metadata, joined to cohort `verdict_ids` for CV grouping only. Overlapping case links are merged transitively across the full metadata cohort before sampling. Unlinked labelled records share a buyer fallback rather than being treated as independent contract cases.
- `~/.cache/contract-signals/labels/verdict-cohort`: existing tender response cache, read/decompressed one response at a time, sequentially, without parallel readers or network/cache writes.
- `~/.cache/contract-signals/ukraine-edr/2026-10-13/extract.json.gz`: existing registration dates. No financial/staffing data.

`propose-indicator-points.py::load_rows(..., positive=('collusion',))` supplies the existing label/finality groups. Competitive checks retain its procedure exclusion. Checks **4, 7a, 7b, 8** instead use a separate direct-award arm: pass direct rows to the same loader with procedure suppressed only in its temporary input, then attach the unchanged raw measures. Rating, buyer weighting, case folds, bootstrap and the one-range CV code are shared unchanged. The one-per-case arm uses the existing retained positive IDs and restricts comparisons again to those retained buyers.

The original cohort contains **67 labelled direct contracts** (33 confirmed, 34 presumed), **67 tenders**, **56 buyer IDs**, and **zero direct comparison rows**. Two labelled rows use the shared placeholder buyer ID `00000000`; they remain counted but are excluded from buyer-matched direct calibration. The eligible direct arm therefore starts with **65 labelled contracts across 55 buyers**.

Direct comparisons are discovered offline from cached search pages for those buyers: all buyer-years already observed in the cohort, plus all-year listings when cached. No amount/date risk cut is introduced. A listing alone is not a contract: cached details must resolve to a cached official tender with the same buyer/tender ID, complete status and an existing direct procedure type. Use the cohort builder's existing deterministic representative signed-contract selection. Exclude every labelled tender ID in the input cohort, deduplicate contracts, retain unlabelled comparison status, and report missing pages/details rather than inventing zeros. No network fallback. No comparison rows from other buyers enter the direct rating. Both variants use the same extracted observed history; eligibility and missing-value gates can still leave a measure unratable.

## Measure definitions replacing the fixed rules

| Check | Raw measure (unit) | Definition and former fixed rule |
|---|---|---|
| 1 | Failed rounds before direct (count), unavailable | Needs linked failed-round history, absent from the completed-contract cohort. No invented zero. |
| 2 | Failed-round estimate increase (%), unavailable | Needs scope/version-linked estimate series. No invented zero or surrogate total-price series. |
| 3 | Buyer exact-ceiling share (%); contract award/estimate (ratio) | Deduplicate procedure+lot; competitive events with same-currency/VAT award and estimate. Share of ratios exactly equal to the published ceiling, attached per buyer contract, alongside each contract’s raw award/estimate ratio. Formerly a ratio in [0.98, 1+1e-9] counted as near-ceiling, then share >=80%, only with >=5 events. All three arbitrary tolerances/minima removed. Exact equality is the ceiling identity; the separate contract ratio retains continuous proximity without a near-ceiling cutoff. No minimum beyond a nonempty observed denominator; unknown buyer → unknown. |
| 4 | Direct unit-price premium (%) | Maximum across matched items of 100*(current/latest earlier competitive unit price−1), same supplier/item, currency and VAT. Latest-date conflicting reference prices are unknown, not resolved by choosing a price extreme. Formerly >=10%. Actual published unit prices only. |
| 5a | Matched-line count; markup spread (percentage points); minimum markup (%) | Nearest earlier same-buyer/exact-title-hash contract with disjoint suppliers and matching item keys. Same-day comparator tie broken by hashed contract ID without labels. Emit count, maximum−minimum markup, and minimum markup. Formerly >=2 lines, all markup >0 and ratio spread <=0.001. A single matched line gives count and markup but unknown spread: two observations are structurally necessary to measure between-line agreement. No positive-markup filter. |
| 5b | Exact ratio recurrence (events) | Maximum ordered winner/loser ratio recurrence through current date, across distinct procedure+lot events, currency/VAT aligned. Ratios use exact rational arithmetic on decimal price representations, without rounding. Includes the current event, so a known first observation has value 1. Formerly ratio >1 rounded to four decimals and >=3 events. |
| 6 | Distance from applicable amendment cap (percentage points), unavailable | Needs original/final comparable unit prices plus a validated dated cap. Total contract increase is not substituted. |
| 7a | Consecutive direct pair-years (years) | Longest run ending in current year for any individual current buyer/supplier pair, using observed direct awards through current date. Never combine years across suppliers. Formerly 3 years. |
| 7b | Same-day direct pair count (contracts); amount/applicable limit (ratio, unavailable) | Maximum distinct direct-contract count for a current buyer/supplier pair on current signing day, including current contract. Formerly >=2 contracts, each in [80%,100%) of unvalidated historic 200k/1.5m/1m/5m UAH bands. Remove both bands and count cut. The applicable-limit ratio stays unknown without a validated dated legal regime; no historical reference constants are retained. Count is explicitly a partial splitting descriptor. |
| 8 | Sole-source winner competitive elsewhere (binary) | Existing no-competition cause/rationale match plus same supplier previously competitive at another buyer in the same CPV four-digit class. More than one participant defines observed competition, rather than a fitted risk cutoff. Missing sole-source context → unknown. Rated in the separate same-buyer direct arm when both groups are known. |
| 9 | Competition→direct (binary); prior minus current offers (count) | Same buyer/exact-title-hash earlier contract. Emit transition fact and maximum observed prior offer count minus current count. Formerly prior >=5 and current =1; neither cut remains. Clause-change attribution unavailable. No earlier comparable record → unknown. |
| 10 | Lowest-two bid gap (%) | 100*(second lowest−lowest)/lowest, requiring complete identifiable awarded-lot prices and currency/VAT parity. Formerly <=0.01%. Two bids are necessary to define a two-bid gap. |
| 11 | Prior cover losses before current win (events) | Maximum prior loss count to one counterpart at this buyer, conditional on never having a cheaper bid on those losses and no observed reverse win before current award. Formerly >=5 losses. No observed qualifying history → unknown. Current award supplies later win; activity mismatch unavailable. |
| 12 | Lone bids with restrictive clause (count), unavailable | Missing lot-linked restrictive-clause document text. Bid counts/document titles alone do not establish the conjunction. |
| 13 | Winner age (days) | Tender creation minus unambiguous registration date for a single identified legal-entity winner, using existing register and identifier validator. Formerly [0,365). No maximum age; negative/ambiguous dates remain unknown as invalid age. Revenue/employee/reference-job arms unavailable. Does not call the fixed `R3 young-winner` test. |
| 14 | Signing during exclusion (binary), unavailable | No linked dated exclusion intervals; register state is not an exclusion timeline. |
| 15 | Cheaper rejected bids below highest winner (count) | Complete comparable lot bids and award; exact highest-price equality and every strictly cheaper bid rejected. Emit cheaper count, including a real zero when no cheaper bidder exists. Formerly >=2 rejected bids and 0.01 currency-unit tolerances. Remove both. Non-highest winners / incomplete or mismatched data → inapplicable/unknown. |
| 16 | Quantity change with unawarded valid lot (%) | Maximum 100*(contract/requested quantity−1) across complete matched contract items, conditional on another lot having an explicitly active non-rejected bid and no active award. Formerly a binary quantity increase. Emit signed change without an increase cut; missing/nonpositive base quantity → unknown. Covers cross-lot version only. |
| 17 | Days since nearest prior design award (days) | Current construction CPV 45*, same buyer/supplier, nearest strictly earlier CPV 712*/7132* award. Formerly <=548 days. No prior linked design → unknown. Category proxy only, not established project identity. |
| 18 | Related reciprocal subcontractor (binary), unavailable | No structured subcontractor identifier/address and reciprocal linkage. Free text is not substituted. |
| 19 | Bidders share contact/address (binary) | Reuse existing awarded-lot shared-contact/address facts. True if either true, false only if both false; otherwise unknown. Staff/estimate-quote arms unavailable. |
| 20 | Dates in wrong order (binary) | Signed before bidding ends, or award before notice (creation fallback). Exact timezone-aware comparisons. True if either inversion known; false only if both comparisons known and ordered. |
| 21 | Upheld complaint on awarded lot (binary) | Official complaint explicitly satisfied by status/resolutionType. Legacy resolved/answered without satisfaction and pending/accepted remain unknown. Claims are not official complaints. |
| 22 | Buyer missing-key-field share (%) | Deduplicate procedure+lot; 100*observed events missing valid offers/procedure/amount divided by observed events. Absent/nonpositive offers/amount are incomplete records. Formerly >=10% with >=5 events. Neither minimum remains; empty/unknown buyer denominator → unknown. This measures selected-cohort completeness, not unpublished awards. |

All item/title matching uses existing exact normalized hashes, explicit currencies and VAT parity. Counts are observed-history descriptors, not market-wide absence claims. Buyer descriptors include later selected observations and are retrospective, not prospective predictions. CPV prefixes are taxonomy identifiers; zero baselines, identities, percentage conversion and the number of operands needed for a comparison are mathematical definitions, not tuned risk cuts. Four preferred buyers in sample selection are a smoke-test sampling design only, never a check eligibility minimum.

## Range fitting and rating

Reuse `korea-curves.py::Data`, `cv_range`, `best_range`, `rated` and the existing `analyse`/`decide`. Each numeric measure gets ONE interval [a,b), including open-ended cuts. Comparison percentiles 1–99 define candidate edges exactly as in `curve`; no Ukraine-specific edge grid or minimum buyer/count requirement is added. Labelled folds use whole linked cases; comparison folds use whole buyers, exactly as `Data` defines them. This shared scheme does not promise that a buyer appearing in both classes occupies the same fold.

Choose the finite cross-validated-loss minimum. The nested acceptance gate trains a separate best range in each training fold and scores that choice in its held-out fold. Accept only when mean gain over log(2) exceeds its standard error, with finite quantities. Fewer than two scorable folds or no eligible finite range yields an explicit unavailable result. Do not discard adverse/infinite fold gains to improve acceptance. Report chosen interval, CV acceptance, labelled/comparison buyer-weighted shares, plain hits/known, shrunk LR and existing bootstrap LR interval for each evaluable measure in both variants. Rejected ranges retain descriptive rates/LR but receive zero decision points. No second range: the small sample establishes no need for one. Binary facts use the unchanged existing rating.

JSON additionally emits each contract's raw measures keyed by SHA-256 contract hash, including nulls. There are no person/firm names, phones, emails, addresses, descriptions or titles in written output. Label-loader temporary inputs contain only IDs/hashes, procedure/finality/label and empty checks; raw tender/register text remains in memory only. The reports retain aggregate results; JSON open bounds are null, distinguished from unknown ranges by the result's skip/analysis fields.

The existing bootstrap/shrinkage and measured pipeline safeguards remain unchanged, including the shared resampling minimum. Pipeline concern 4 is repaired: both `rejected()` and the qualification-disqualification branch of `awarded_lot_bids()` accept `bid_id` or raw Prozorro `bidID`. **The selector file is also `tools/ukraine-candidate-indicators.py`**, not a separate source file. Lot scoping and other selection rules are unchanged. This affects C2, potentially K1–K8 and shared-owner selection, and investigator checks using selected bids/rejections (including 15/16). Legacy complaint outcomes remain ambiguous.

Rejection audit: the completed labelled-positive scan found **1,699 before and 1,699 after: 0 added**, among **8,397 unique tender/lot/bid observations**, with **0 cache misses** across all **2,783 labelled rows**. The completed combined labelled/comparison audit also found **0 added rejections and 0 changed selector rows**; full counts follow. Rejections are counted once per `(procedureId, awarded lot, bid id)`, restricted to `bids_on_lot()`. No source text is retained or emitted.

## Execution and resource limits

Temporary files and full-run status use `~/.cache/contract-signals/spill`; `/tmp` is rejected. Status records done/total, rate, ETA, phase and last cache error. The spill directory is unwritable in this sandbox, so verification uses `--memory --sample 80`: anonymous in-memory file descriptors feed the **same** existing loader, aggregate reports go to stdout, and no reports/temp/cache files are written. Full calibration is not run. Raw tender/register text is never written or printed.

`--sample N` caps feature/history rows at N and separately caps direct candidate inspections at N. Metadata and cached listing discovery are whole-cohort; this is not a claim of N total cache reads. Sampling alternates labels and direct/competitive rows, retaining the existing deterministic buyer/hash ordering. Sample history is restricted to selected rows. Discovery coverage counts are separate from selected/rated rows. Missing cached comparisons do not prove that no direct awards exist.

The sample output and completed audits are recorded below. Existing 25 candidate tests and 9 related-party tests pass; in-memory assertions cover both bid keys, lot isolation, pre-opening invalid-but-disqualified selection, direct label/finality eligibility, same-buyer comparison filtering, existing binary/CV rating, one-per-case buyer filtering absence of labelled direct awards, and cached direct discovery/labelled-tender exclusion using the existing representative selector.

## Exact rerun commands

Run from the repository root. The first command works in this sandbox with no writes:

```sh
python3 -B -I tools/ukraine-pattern-checks.py --sample 80 --memory
```

Full offline calibration (requires writable spill; progress at `$SPILL/ukraine-pattern-checks-status.json`):

```sh
SPILL="$HOME/.cache/contract-signals/spill"
mkdir -p "$SPILL"
python3 -B -I tools/ukraine-pattern-checks.py --temp "$SPILL" --out "$SPILL/ukraine-pattern-checks-full"
```

Existing result scripts affected by the matching change are `ukraine-candidate-indicators.py`, `ukraine-related-parties.py` (`run`), `ukraine-band-checks.py` and `ukraine-amcu-evidence-split.py`, plus this investigator checker. The last two consume saved features, so rebuild their inputs first. These reruns intentionally refresh generated feature/report files when executed outside this sandbox; they were **not** run as part of this source-only edit:

```sh
SPILL="$HOME/.cache/contract-signals/spill"
mkdir -p "$SPILL"
export TMPDIR="$SPILL"
for spec in amcu-plus-linked:collusion amcu-full:collusion verdict-plus-linked:corruption,fraud; do
  cohort_name=${spec%%:*}
  positive_labels=${spec#*:}
  python3 -B -I tools/ukraine-candidate-indicators.py \
    --cohort "research/labels/ukraine-$cohort_name-cohort.json.gz" \
    --features "research/labels/ukraine-$cohort_name-candidate-features.json" \
    --positive-labels "$positive_labels" \
    --json "$SPILL/ukraine-$cohort_name-candidate-indicators.json"
  python3 -B -I tools/ukraine-related-parties.py run \
    --cohort "research/labels/ukraine-$cohort_name-cohort.json.gz" \
    --features "research/labels/ukraine-$cohort_name-related-candidate-features.json" \
    --positive-labels "$positive_labels" \
    --json "$SPILL/ukraine-$cohort_name-related-parties.json"
done
python3 -B -I tools/ukraine-band-checks.py
python3 -B -I - <<'PYCODE'
import sys
from pathlib import Path
sys.path.insert(0, str(Path('tools').resolve()))
from common import load
m = load('rerun_amcu_evidence', 'tools/ukraine-amcu-evidence-split.py')
# Only relocate its hardcoded temporary root; input constants already refer to the repo.
m.ROOT = Path.home() / '.cache/contract-signals/spill'
(m.ROOT / 'research/labels').mkdir(parents=True, exist_ok=True)
m.main(['--json', str(m.ROOT / 'ukraine-amcu-evidence-split.json')])
PYCODE
```

The evidence-split wrapper above relocates its hardcoded merge temporary file under spill without editing that script. `TMPDIR` relocates the band checker’s temporary file.

The retained-ID lists for one-per-case selection are unchanged by bid matching. `ukraine-round-amend-checks.py`, `ukraine-relative-candidates.py`, `ukraine-direct-contract-census.py`, `ukraine-buyer-share-size.py`, `ukraine-untested-checks.py` and `ukraine-execution-points.py` do not consume the changed matching results. Their imports of other candidate helpers do not require rerating. `ukraine-points-robustness.py` can copy refreshed candidate features for one-per-case artifacts, but its own checks/ratings do not use these changed candidate checks.

## Verification status

- Full rejection/selector audit complete: **11,462 / 11,462 rows**, **0 cache misses**, **0 added rejections**, **0 added selected bids**, **0 rows with changed selected-bid membership**. The qualification-key fault is latent in this cached cohort: the existing bid/lot rejection states already supply the observed rejection facts.

| Population | Rows | Unique tender/lot/bid observations | Rejections before | Rejections after | Added | Selector rows changed |
|---|---:|---:|---:|---:|---:|---:|
| Labelled collusion | 2,783 | 8,397 | 1,699 | 1,699 | 0 | 0 |
| Comparison | 8,679 | 20,989 | 2,765 | 2,765 | 0 | 0 |
| Total | 11,462 | 29,386 | 4,464 | 4,464 | 0 | 0 |

- Metadata audit complete: 11,462 total rows; 2,783 labelled and 8,679 comparisons; direct counts above.
- Full offline direct discovery complete: 81 buyer-year listings (0 cached all-year listings); 15 listing gaps; 2,217 unique candidate tenders inspected; 1,869 uncached candidates; **0 usable direct comparison contracts**. Therefore checks 4/7a/7b/8 are still unratable on the present cache, despite 65 eligible labelled direct contracts (16 in the existing one-per-case variant). This is a local-data coverage limitation, not absence of labelled directs or evidence of no direct awards at these buyers.
- No full calibration result is claimed.

- Full-cohort rejection/selector audit status: `{"ETA_seconds": 0, "done": 11462, "last_error": null, "rate": 32.71, "total": 11462}`.

## Latest sample output

Final source run: `python3 -B -I tools/ukraine-pattern-checks.py --sample 80 --memory`, exit 0, 7.84 seconds. No disk artifacts. Selected rows: 20 competitive labelled, 20 direct labelled, 40 competitive comparisons; 80 cached tender feature reads, 0 missing. Direct discovery separately inspected 80 candidates (72 uncached), capped from 2,217; it does not establish full comparison coverage. Existing one-per-case selection retains 8 competitive labelled and 4 direct labelled sample rows. All selected direct comparisons: 0.

```text
Input: 80 rows (original cohort 11462); 80 cached tender reads; 0 unavailable.
Direct arm: 20 labelled, 0 comparison.
4 / 7a / 7b / 8: No cached same-buyer comparison direct awards
3-ratio: [0.9976263193547577, 0.9990178100298328), CV accepts False
10: [0.0012440783384966001, 37.07086236550916), CV accepts False
Direct arm (one per case): 4 labelled, 0 comparison.
```

Raw measures and the single CV-selected interval are retained. No fixed risk cutoff, score/site change, entity text output or network request was added. Only this plan, `tools/ukraine-pattern-checks.py` and the two matching expressions in `tools/ukraine-candidate-indicators.py` were edited.
