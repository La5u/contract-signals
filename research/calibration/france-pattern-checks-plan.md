# France investigator pattern checks — 2026-11-14

Progress: 22/22 definitions assessed. All numeric components emit uncapped raw measures; each gets one interval from the unchanged existing range CV. Full calibration has not been run. Sample validation is recorded below.

## Existing pipeline and reuse

`tools/france-label-checks.py`: `measures()` deduplicates initial DECP publications by UID and chooses one representative holder; `supplier()` adds registry measures. `rate()` loads both measure Parquets, links and finality JSONL, then selects every contract in a buyer-year containing a linked contract. Positive classes are administrative A1/A2/A3, not collusion or criminal convictions. It combines class probability × linkage probability × finality weight, retaining the highest-weight ruling per contract; overturned/zero-weight findings are excluded. Unlinked contracts form the main comparisons; linked C cases are comparisons, and other linked nonpositives are excluded. The C-only sensitivity uses linked C contracts only.

The new script imports that pipeline and executes its `rate()` function. Because label loading and check registration are embedded in the same function, a checked AST adapter changes only numeric/binary/derived/count/category registrations, names, unavailable descriptions and the variants list. It does not copy or replace label/cohort construction or the statistical method. The original `korea-curves.py` dependency, `pp.analyse()`, buyer weighting, Jeffreys comparison smoothing, ten-buyer shrinkage prior, bootstrap confidence intervals and case-held-out CV all run unchanged. Each continuous component gets one range, using comparison percentiles and the original acceptance rule; rejected ranges retain their descriptive rates/intervals with zero decision points. Null range ends mean unbounded ends. Rates/intervals describe the selected range, not an independent validation of it.

Retained sensitivities: main, C-only comparison, pending weight zero/one, A1+A2 only. The pipeline's special DIRECT-only and BID-COUNT-only sensitivities concern its old checks and are omitted. No new score is installed anywhere.

## Downloaded fields actually inspected

- National snapshot `~/.cache/contract-signals/decp-national-2026-10-30/decp.parquet`: 3,358,206 flattened rows, 66 columns. Initial measures contain 1,870,260 UIDs. Schema inspected directly. Relevant raw fields: `uid`, `id`, `acheteur_id`, `titulaire_id`, `titulaire_typeIdentifiant`, `objet`, `montant`, `type`, `codeCPV`, `procedure`, `dureeMois`, `offresRecues`, `dateNotification`, `datePublicationDonnees`, `modification_id`, `idAccordCadre`, `sousTraitanceDeclaree`. Modification records do not supply a legal change ground or tender history.
- Existing `france-admin/measures-2026-11-01/{measures,measures-supplier}.parquet`: actual schemas inspected; includes `amend_price_pct`, `near_limit_ratio`, `bid_count`, `direct`, `duree_mois`, and precomputed `supplier_age_months`. The original SIRENE default currently resolves through a broken symlink, but these prebuilt measures are available and reused.
- BOAMP now defaults to `~/.cache/contract-signals/france-boamp/`, monthly `YYYY-MM.json.gz` files, 2015-03 through 2026-11. `--boamp` also accepts the old single gzip file. The reader releases each month's records before loading the next. Each notice's `donnees` string is decoded separately. Exact schema keys were inspected in 2015, 2017, 2019, 2021, 2023 and 2024; eForms is selected only by the `EFORMS` key.
- BOAMP safe rows go directly into DuckDB in monthly column batches: buyer/winner IDs, SHA-256 references/outcome IDs, measures, flags, schema and publication year. No notice JSONL is written. Subcontractor identities and addresses are hashed in memory. Normal calibration uses 768 MB and two threads; all temporary measure files and spill stay under `~/.cache/contract-signals/spill`. The in-memory join-count sample uses 3 GB, two threads and disables spill entirely.
- Inspected the bounded `public-boamp-decp-investigation` cache JSON schemas and TED acquisition/follow-up metadata, plus the existing BOAMP/DECP link schema. These are selected investigations, not a national tender-round/bid/quantity/complaint cohort. No network, external registry fetch, or private text search was used.

BOAMP joins apply these exact tiers in order:

1. Buyer SIRET + exact published contract reference (`NUM_MARCHE` / `ContractReference/cbc:ID` = DECP `id`). References are hashed without normalising case, whitespace or punctuation.
2. Buyer SIRET + winner SIREN + award value in EUR excluding VAT, rounded to the nearest euro (half up) on both sides = DECP `montant`.
3. Buyer SIRET + winner SIREN + award/conclusion date = DECP `dateNotification`. eForms uses `cbc:AwardDate`, falling back to settled-contract `cbc:IssueDate` when award date is absent; legacy uses decision `RENSEIGNEMENT/DATE_ATTRIBUTION`. No publication date is substituted and unequal dates are never treated as near matches.

Each key must identify exactly one BOAMP publication/outcome and one initial DECP UID. Uniqueness is computed on the complete sides for the selected buyers before removing earlier-tier links, including DECP contracts absent from the measures table. Repeated BOAMP publications are ambiguous rather than collapsed by reference. A previously linked UID or BOAMP outcome cannot be reused by a later tier. Multiple possible UID/outcome assignments remain unknown. Consequently tier 1 can have fewer links than the old reference-collapse implementation. Missing references no longer prevent tiers 2/3.

Winner extraction is structured only: legacy `DECISION/TITULAIRE/CODE_IDENT_NATIONAL`; eForms winning `LotTender/TenderingParty` → `TenderingParty/Tenderer` → referenced organisation `PartyLegalEntity/CompanyID`. Require a single winner with a 14-digit SIRET and take its first nine digits. DECP keys require all initial holder rows to have valid SIRET identifiers and one common SIREN; no representative consortium holder is chosen for matching. Conflicting DECP references, amounts or notification dates are unknown for the corresponding tier.

The award amount fields are legacy section V.2.4 `RENSEIGNEMENT/MONTANT` (contract/lot value excluding VAT, explicit `@DEVISE=EUR`) and eForms BT-720-Tender `LotTender/cac:LegalMonetaryTotal/cbc:PayableAmount` (Tender Value excluding VAT, explicit `@currencyID=EUR`). This is the eForms business-term binding, not an inference from the generic UBL name. Framework maximums, procedure totals, minimums, alternative bids and reconstructed VAT conversions are not substituted. Existing estimate-ratio exclusions for multi-tender results and frameworks remain unchanged. No network validation was performed.

All BOAMP-derived checks consume the selected link from any tier. Title hashes and the existing DECP history definitions for checks such as 9a remain unchanged. Descriptions, names, phones, emails and addresses are never persisted or printed; only hashes and safe measures/IDs are retained.

`links_by_tier` and `links_by_tier_schema_year` report distinct linked DECP UIDs in the measures/history universe, with explicit zero cells for every observed BOAMP schema/year. Tiers are incremental, not cumulative; year is BOAMP publication year. `linked_labelled_contracts` counts distinct positive A1/A2/A3 UIDs with positive class × link × main-finality weight, excluding overturned findings and comparison C. Label links and finalities are obtained by executing the existing France loader prefix through its finality validation; the rating loader and CV execute unchanged.

## Raw measure definitions, rows 1–22

“Yes, partial” means the stated component is implemented, while the full investigative claim still needs the named field. Missing prerequisites are unknown, not clear.

| Row | Testable | Fields and rule, or missing field |
|---|---|---|
| 1 | Yes, partial | Exact-linked BOAMP `ProcessReasonCode` in `unsuitable/irregular` or the explicit legacy unsuccessful annex keys AND existing DECP `direct`; unsuccessful-procedure ground only. Missing earlier bidders' IDs and rejected prices, so cannot establish award to the past bidder. |
| 2 | No | BOAMP contains estimates/unsuccessful results, but lacks an established same-scope failed-round chain with an estimate for each round linked to a labelled contract. |
| 3 | Yes, subset | Exact-linked, single-winning-tender lot ratio: (a) `100*abs(PayableAmount/EstimatedOverallContractAmount-1)` in percentage points and (b) buyer mean of these known distances, attached to each contract. No inner near-estimate band or minimum buyer count. Each measure gets one CV interval; the buyer mean replaces the fixed-band share. |
| 4 | Yes, proxy | Direct value/month divided by median contested value/month for the same supplier/title hash/CPV division, minus one, times 100 (percent). All positive comparable amounts/durations qualify; no premium cutoff or minimum reference count. Not unit-price or inflation-adjusted evidence. |
| 5 | No | No matched item prices/reference costs across suppliers (5a), or complete repeated losing-bid price vectors (5b); BOAMP winning totals are insufficient. |
| 6 | Yes, proxy | Existing `amend_price_pct-100` (percent change from original). Includes decreases, unchanged amounts, and increases of any size; missing last dated amount remains unknown. No 50% benchmark or positive-revision filter. Applicable legal cap/ground unavailable, so cap proximity is not asserted. |
| 7 | Yes, two components | (a) Buyer/supplier consecutive direct-award years ending in the contract year (years); known nondirect=0, missing prerequisites unknown; no required streak length. (b) Same buyer/supplier/date direct-award count on direct contracts, including singleton days; unknown when a same-day procedure is unknown. No amount component: check 7c is removed by owner rule; contract size is never a scored signal. No repeat minimum, below-threshold filter, or inherited amount/date threshold. Each retained component gets one CV range. |
| 8 | Yes, subset | Binary fact: exact-linked exclusivity/technical/other-exclusive ground AND direct. Numeric component on eligible direct/exclusivity contracts: days since most recent explicitly open win (`appel d.offres ouvert`) by same supplier/CPV division at another buyer, on/before current date. No fixed lookback. No observed match = unknown elapsed days, not zero; zero is a documented same-day win. Technical grounds do not establish actual absence of alternatives. |
| 9 | Yes, proxy | Same buyer + exact `objet` hash + CPV division, dated previous contract: (a) previous competitive → current direct (boolean), (b) previous minus current `bid_count` (one CV range). Same-day predecessor is unknown. No qualification-change clause; changed titles/scopes are not inferred. |
| 10 | No | No second-lowest individual bid or complete bid vector; BOAMP `LowerTenderAmount/HigherTenderAmount` are extremes. |
| 11 | No | Missing complete losing bidder IDs and bids across tenders; award-side tendering parties cannot establish persistent losses/rotation. |
| 12 | No | `offresRecues` is present, but missing linked tender-specification clauses/text; `objet`, award criteria and specification URLs cannot establish the restrictive clause. |
| 13 | Yes, partial | Reuse raw `supplier_age_months` from existing supplier pipeline (calendar months), one CV interval without age cutoff. No minimum age/streak/sample-size filter introduced. Missing revenue, employees, reference-job values and cancelled-round link remain unavailable. |
| 14 | No | Missing dated French supplier-exclusion register linked to supplier IDs and payment dates; unrelated foreign sanctions are not French award prohibitions. |
| 15 | No | Missing losing bid prices and disqualification decisions/counts; BOAMP rank/highest/lowest amounts do not establish cheaper disqualified bids. |
| 16 | No | BOAMP has some `EstimatedOverallContractQuantity`, but missing matching awarded line quantities and line allocation outcomes. |
| 17 | Yes, partial | Eligible construction (CPV division 45): days since latest strictly earlier design contract (CPV prefixes 7122/7132) at same buyer/supplier. No maximum window. Missing prior design/date/identity = unknown. Manufacturing and true scope identity remain unavailable. |
| 18 | Yes, subset | Exact-linked eForms tendering-party `SubContractor` + `MainContractor` organisation references: distinct legal IDs, identical normalised street/additional street/postcode/country, and reverse main→sub arrangement on another buyer/reference anywhere in the downloaded BOAMP corpus (a reference-free outcome uses its hashed publication/outcome identity); boolean. Repeated publications of the same buyer/reference cannot establish the reverse relationship. Missing IDs/addresses or undeclared subcontractors remain unknown. |
| 19 | No | Missing independent losing-bidder contact/address/staff roster. BOAMP award-side organisations, co-winners and subcontractors are not evidence of independent competing bids. |
| 20 | Yes, partial | Same exact-linked `SettledContract`: `IssueDate < AwardDate` (signing before award), boolean. DECP notification/publication are not bid deadline/notice dates; publication before notification is not automatically an error. Other ordering branches lack exact-linked tender deadlines/notices. |
| 21 | No | Missing independent lot-linked upheld-complaint outcome; BOAMP appeal statistics are counts. Reusing the outcome labels as a predictor would be circular. |
| 22 | Yes | Canonical initial raw `offresRecues`, `procedure`, `montant`: buyer mean of `(offers null + procedure null/blank + amount null/nonpositive)/3`, one CV range. Uses raw offers, not `bid_count`, which masks direct contracts. |

## Interpretation and execution

History-based comparisons are bounded by the downloaded period; absence from it does not establish absence in reality. Pair-year streaks count backward to the current year, while buyer missingness and mean estimate distances use the available complete buyer history. Price medians also use the available full history; they are retrospective screens, not prospective predictions. Exact titles do not guarantee equal specifications, quantities or VAT. The modification measure is the existing last dated amount/original ratio, not a reconstructed payment total. Conjoint holder rows still follow the original representative-holder convention.

Buyer-level values are attached to contracts and rated with the existing buyer-weighted method. Because the pipeline selects comparisons in labelled buyer-years, buyer-level values often coincide across the two groups. A dedicated buyer-level sampling design would be needed to estimate discrimination between labelled and independent unlabelled buyers; this request preserves the existing comparison design.

`--sample N` deterministically chooses N linked buyers ordered by MD5 of buyer ID, preserving all their downloaded histories. It does not change label weights or lower the minimum weighted-buyer requirement. Its history universe differs from the national run, particularly cross-buyer checks 4 and 8, and sample results cannot be treated as national calibration. Source reads are projected sequential Parquet scans and sequential monthly gzip reads, with DuckDB limited to 768 MB and two threads and spill files under `--temp`. The default `--temp` is `~/.cache/contract-signals/spill` (created automatically); no temporary files use `/tmp`. No per-contract source names/descriptions/contact data are persisted. Temporary measure/rating files are removed after the run. Progress is written to `--out/status.json` (done/total phases, rate, ETA and last error); phase-based ETA is approximate. Python bytecode writing is disabled for imported project modules.

## BOAMP schema recovery

| Field | eForms | Legacy BOAMP |
|---|---|---|
| Buyer | Referenced contracting-party organisation, `cac:PartyLegalEntity/cbc:CompanyID`, exactly 14 digits | `IDENTITE/CODE_IDENT_NATIONAL`, exactly 14 digits; absent or non-SIRET values remain unknown |
| Contract reference | `efac:SettledContract/efac:ContractReference/cbc:ID` | `ATTRIBUTION/DECISION/NUM_MARCHE`; missing values can still join via tiers 2/3. `OBJET/REF_MARCHE` and `CONDITION_ADMINISTRATIVE/REFERENCE_MARCHE` are procedure references and are not substituted |
| Award EUR | Winning lot tender `cac:LegalMonetaryTotal/cbc:PayableAmount` | Decision `RENSEIGNEMENT/MONTANT`, explicit `@DEVISE=EUR` |
| Estimate EUR | Lot `cac:RequestedTenderTotal/cbc:EstimatedOverallContractAmount` | Same decision `RENSEIGNEMENT/ESTIMATION_INITIALE`, explicit `@DEVISE=EUR` |
| Dates | Same settled contract `cbc:IssueDate`, `cbc:AwardDate` | Decision `RENSEIGNEMENT/DATE_ATTRIBUTION`; no separate signing date was found, so check 20 is unknown. `ATTRIBUTION/DATE_DECISION` is not substituted for signing |
| Failed-procedure ground | `cac:ProcessJustification/cbc:ProcessReasonCode` = `unsuitable/irregular` | `ANNEXE_D1/INFRUCTUEUX_OUVERTE` or `INFRUCTUEUX_RESTREINTE`; `ANNEXE_D2/INFRUCTUEUX`, `ANNEXE_D4/INFRUCTUEUX` |
| Exclusivity ground | Codes `exclusive/technical/other-exclusive` | Annex D1/D2/D4 exact keys `PROPRIETE_INTELLECTUELLE`, `RAISONS_TECHNIQUES`, `RAISONS_EXCLUSIVITES`, where present |
| Unsuccessful outcome | Not added as a scored check | Decision `INFRUCTUEUX`; `ATTRIBUE` supplies a false outcome. This is the current outcome, not evidence of a preceding failed round, and is never substituted for the failed-procedure ground |
| Subcontracting | `efac:TenderingParty/efac:SubContractor` organisation references permit the existing reverse/address check | Decision `RENSEIGNEMENT/SOUSTRAITANCE_OUI` or `SOUSTRAITANCE_NON`; declaration only. No structured subcontractor IDs/addresses or reverse relationship found, so check 18 remains unknown |

Annex grounds are copied to decision rows only as explicit procedure facts; absent annexes are unknown. Recognised other grounds (`HORS_SCOPE`, `LAUREATS_CONCOURS`, `MARCHE_COMPLEMENTAIRE`, `PRESTATIONS_IDENTIQUES`, `RAISONS_ARTISTIQUES`, `RECHERCHE`, `URGENCE_IMPERIEUSE`) permit false failed/exclusivity flags, consistent with the eForms code path. Free-text `EXPLICATION`, descriptions and names are never searched for grounds or identifiers.

Legacy ratios require `ATTRIBUE`, one `TITULAIRE`, positive finite EUR amount and estimate, and no `PROCEDURE/AVIS_IMPLIQUE/ACCORD_CADRE_OUI` or `PROCEDURE/TECH_ACHAT/ACCORD_CADRE`. `MONTANT_MINI/MAXI`, `OFFRE_BASSE/ELEVEE`, and procedure-wide `VALEUR_TOTALE` are not lot award values. Missing amounts are not reconstructed. A legacy decision is counted as a parsed lot/outcome even without an exact buyer/reference; linkable coverage is reported separately. eForms counts require a unique settled-contract/tender/result chain and an existing lot. Publication duplicates count in parsing inventory and make the corresponding join keys ambiguous; no conflicting publication is selected. Year means monthly cache publication year, not award year.

The cache also contains distinct `MAPA`, `DSP` and `FNSimple` root schemas, reported separately in the inventory. MAPA: `attribution/attribution/lotMarche/resultat/attribue/montant/{@devise,valeur}`, or `attribution/attribution/resultat` for an unpartitioned outcome; exact `infructueux`, `sousTraitanceOui/Non` flags are recovered. No exact buyer SIRET, awarded contract number, lot estimate or lot date was found; procedure-wide `autresInformations/dateAttribution` and estimates are not assigned to lots. DSP: `attribution/attribution/lotMarche/attributionOui/{dateAttribution,valeurs}`, with `valeurs/@devise`, `montant`, `estimationInitiale`, and `attributionNon/procedureInfructueuse`. No exact buyer SIRET, awarded contract number, signing date, grounds or structured subcontractor relationship was found. Both remain unlinked and have no scored ratio. FNSimple has an optional buyer `organisme/codeIdentificationNational` but `attribution/attributionMarche` is free text; no structured lot outcomes are recovered, and names/text are never mined to reconstruct them. Empty XML elements are treated as absent, not parse errors. Repeated `RENSEIGNEMENT` arrays have no explicit winner/detail join keys; their amounts, dates and subcontracting details remain unknown rather than guessing an array alignment. Notice-wide unsuccessful declarations without structured decisions do not create invented lots.

## Validation and execution — 2026-11-14

The sandbox cannot write under `~/.cache/contract-signals/spill`; only the repository and `/tmp` are writable. No alternate spill directory was used. Validation therefore runs only the requested in-memory join counts with `--sample 24`, using all 470,551 BOAMP notices but retaining 24 deterministically selected linked buyers and all their initial DECP contracts for uniqueness checks. This is not national calibration, and no new rates or fitted ranges are claimed.

```bash
python -B tools/france-pattern-checks.py --sample 24 --join-counts-only
```

Sample output (incremental, nonzero schema/year rows; every labelled count is zero):

| Publication year | BOAMP schema | Tier 1 contracts | Tier 2 contracts | Tier 3 contracts | Labelled contracts, all tiers |
|---|---|---:|---:|---:|---:|
| 2019 | legacy | 0 | 1 | 0 | 0 |
| 2021 | legacy | 0 | 2 | 0 | 0 |
| 2022 | legacy | 19 | 18 | 2 | 0 |
| 2023 | legacy | 42 | 22 | 2 | 0 |
| 2024 | eForms | 45 | 15 | 0 | 0 |
| 2025 | eForms | 75 | 7 | 1 | 0 |
| 2026 | eForms | 26 | 3 | 1 | 0 |
| Total | | 207 | 68 | 6 | 0 |

All other observed schema/year/tier combinations are zero: legacy 2015–2018, 2020, 2024–2026; MAPA/DSP/FNSimple 2024–2026. The JSON output includes each zero cell. These counts cover 281 distinct linked contracts, with 74 additional contracts through tiers 2/3. Sample output also reports `known_estimate_contracts: 9`, `known_date_contracts: 105`, and `boamp_notices_read: 470551`. Zero labelled overlap in this small deterministic sample does not estimate national labelled coverage.

In-memory SQL fixtures passed for tier precedence, ambiguous keys on both sides, duplicate BOAMP publications, reverse-relationship publication handling, date fallback and euro rounding (100.50 → 101). Reference-free legacy/eForms extraction, award-date priority over conclusion fallback, multi-winner rejection, positive-label aggregation, SIRET-only winner extraction and syntax compilation passed. The sample scans the complete notice corpus; it writes no intermediate, result or status files and requires `--sample` to prevent accidental national materialisation.

Full command (not executed; requires the cache spill directory to be writable):

```bash
python -B tools/france-pattern-checks.py --boamp "$HOME/.cache/contract-signals/france-boamp" --temp "$HOME/.cache/contract-signals/spill" --out "$HOME/.cache/contract-signals/france-admin/pattern-checks-continuous-full"
```

Normal full/sample calibration writes progress to `--out/status.json` and includes tier/schema/year counts in results metadata. No fixed scoring cutoffs were introduced: retained continuous values remain raw and receive exactly one range selected by the unchanged CV. Exact euro/date equality is a linkage rule, not a scored threshold.

### Archived parsing inventory before tier expansion

The following inventory predates this revision (it required an eForms reference to parse an outcome). The new parser additionally retains reference-free eForms outcomes for tiers 2/3. These archived counts cover all monthly publications, before DECP matching and deduplication. “Parsed” means at least one structured lot/outcome; it does not imply an exact join.

| Year | Schema | Notices read | Notices parsed | Lots/outcomes | Exact-linkable lots | Parse errors |
|---|---|---:|---:|---:|---:|---:|
| 2015 | legacy | 38,794 | 36,746 | 106,498 | 3,955 | 0 |
| 2016 | legacy | 42,533 | 41,124 | 116,463 | 6,408 | 0 |
| 2017 | legacy | 41,667 | 41,014 | 119,768 | 7,498 | 0 |
| 2018 | legacy | 42,353 | 41,699 | 119,166 | 7,656 | 0 |
| 2019 | legacy | 44,124 | 43,388 | 127,915 | 8,326 | 0 |
| 2020 | legacy | 37,109 | 36,426 | 106,104 | 6,010 | 0 |
| 2021 | legacy | 40,837 | 40,222 | 120,454 | 24,747 | 0 |
| 2022 | legacy | 40,802 | 34,619 | 101,525 | 31,449 | 0 |
| 2023 | legacy | 42,003 | 33,134 | 106,416 | 39,154 | 0 |
| 2024 | legacy | 1,913 | 1,582 | 4,776 | 1,716 | 0 |
| 2024 | FNSimple | 7,897 | 0 | 0 | 0 | 0 |
| 2024 | eForms | 24,360 | 21,185 | 55,257 | 46,062 | 0 |
| 2024 | DSP | 120 | 120 | 123 | 0 | 0 |
| 2024 | MAPA | 1,100 | 1,100 | 1,377 | 0 | 0 |
| 2025 | eForms | 26,616 | 23,646 | 65,546 | 39,713 | 0 |
| 2025 | FNSimple | 8,299 | 0 | 0 | 0 | 0 |
| 2025 | MAPA | 1,092 | 1,092 | 1,329 | 0 | 0 |
| 2025 | DSP | 134 | 134 | 137 | 0 | 0 |
| 2025 | legacy | 4 | 0 | 0 | 0 | 0 |
| 2026 | eForms | 21,759 | 19,698 | 53,849 | 31,823 | 0 |
| 2026 | FNSimple | 6,112 | 0 | 0 | 0 | 0 |
| 2026 | MAPA | 845 | 845 | 1,097 | 0 | 0 |
| 2026 | DSP | 74 | 74 | 74 | 0 | 0 |
| 2026 | legacy | 4 | 0 | 0 | 0 | 0 |

Known extracted lot fields (not labelled coverage):

| Schema | Buyer SIRET | Contract reference | Award EUR | Estimate EUR | Award date | Signing date | Ratio | Ground | Subcontracting |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| legacy | 257,168 | 542,104 | 781,783 | 129,049 | 891,857 | 0 | 45,651 | 9,710 | 685,608 |
| eForms | 117,598 | 174,652 | 126,103 | 27,505 | 67,262 | 174,146 | 6,210 | 91,587 | 1,550 |
| MAPA | 0 | 0 | 2,651 | 0 | 0 | 0 | 0 | 0 | 627 |
| DSP | 0 | 0 | 309 | 32 | 316 | 0 | 0 | 0 | 0 |
| FNSimple | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Inventory elapsed: 55.72 seconds; peak RSS: 689.4 MiB. No intermediates were written. This is a parsing inventory, not an end-to-end sample rating.

## Existing pipeline issues observed, left unchanged

- The default SIRENE path is currently a broken symlink; rebuilding supplier measures from it fails. Precomputed supplier measures remain usable.
- `SUPPLIER-CLOSED` in `rate()` still uses a fixed 24-month binary rule despite the plan's continuous range/censoring promise.
- The `framework` measure is true-or-null (never false), so it has no observed clear denominator and cannot discriminate framework presence correctly.
- `near_limit_ratio` uses one amount/date threshold pair across contract types and grounds. It does not identify which legal direct-award threshold applies. The revised checks do not use it; check 7c has been removed and contract size is not scored.
- Initial deduplication picks one holder; supplier-level patterns can miss another consortium holder. Amendment ratios use the last dated nonnull amount and cannot classify legal grounds/caps.
- Administrative award irregularities are not collusion/criminal labels. Some direct-award patterns may overlap the definition of class A2. The original DIRECT-outside-A2 special sensitivity does not automatically apply to these composite checks; inspect the class and finality sensitivities before drawing conclusions.
