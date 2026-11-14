# Patterns from the owner's own investigations, 2026-11-13

Source: four summaries the owner collected from earlier investigation chats (Korea: Seoul screen, a façade case, a
tax-system rebuild, a road-survey and a design contract; Colombia: Caldas archive and club contracts, a
building-materials case; Ukraine: Dnipro medals, health-ministry software and fire doors, a reseller tender; Romania:
four Cluj leads; Paraguay: an insurer and a contractor; Chile: Maule; France: Paris; plus method lessons from a
non-procurement billing case). Firms and people are left out on purpose: none of these leads has an official finding
except where stated, so nothing here may be published as an accusation.

Status of the evidence: two outcomes are official (Caldas: the audit office opened proceedings; Dnipro: the buyer
admitted two clauses were discriminatory). Everything else is a lead. These patterns therefore **choose what to build
and test**; they cannot set points. Each one taken up gets a fixed definition in the country plan and is rated on the
labelled cases like every other check.

Data kinds: **D** structured data we already hold, **R** an outside register (companies, sanctions), **T** document
text (specs, contracts), **Q** only through an official request (never scored).

## Checks to build, in rough order of value

| # | Pattern (the rule) | Seen in | Data | Lawful look-alike | Our status |
| --- | --- | --- | --- | --- | --- |
| 1 | **Failed tender(s), then a private/direct contract** to the last lone bidder, or to a bidder rejected in the failed tender at its rejected price | KR (2 deep dives: 7 and 2 failed rounds), CL (2 of 4), UA (fire doors) | D (notice history; KR contract legal ground "재공고입찰 등과 수의계약") | Expressly lawful after failed tenders; thin specialist markets | **New.** KR feasible now |
| 2 | **Estimate raised between failed rounds** with the same declared scope (+19.5 %) | KR | D (base price across linked notices) | Real repricing (surcharges, added quantities: what the façade case turned out to be) | **New**, KR feasible |
| 3 | **Award at ≈ 100 % of the estimate, scored per buyer** (16 of 19 awards at 98–100 %; a single bid at 99.996 % against the buyer's usual 88.7 %) | CL, KR, UA | D | Published ceilings are focal points; a lone bidder bids at the ceiling. In KR the award floor bunches winning rates, so K7 alone is weak | K7/UA-C9 exist per contract; **buyer-level version new** |
| 4 | **Same supplier, same item, dearer without competition** (14–90 % above its own contested price); unit price after normalising quantity/duration (+26 % per seat-month, +117 % with +38 % volume, 81 M vs 18–20 M per month) | UA, CL, CO (2 of 6) | D for line items (Prozorro, Mercado Público, KR MAS call-offs), else value ÷ duration | Supply-only vs installed, higher spec, urgency, VAT status, inflation/wage indexing (CO indexes to the minimum wage) | **New.** Unit-price data exists for UA, CL, KR (MAS, surveyed prices) |
| 5 | **Same markup on every line / a fixed ratio across independent suppliers** (the owner's +30 % per item; the billing case's exactly-6 ratio) | owner's cases, billing case | D (line items) | Fixed price lists, framework contracts | **New**; needs line items |
| 6 | **Amendment just under the legal cap** (+49.97 % against 50 %); amendments crossing a review rule (KR: +12.9 %, cumulative +17.9 % past Seoul's 10 % design-change review for ≥ ₩2 bn) | CO, KR (3 cases) | D (versions; KR 금차 계약금액 is a running total) | Real extra scope; most heavily amended KR contracts are multi-year design contracts | Amendment size exists (G6, C11); **cap-proximity new** |
| 7 | **Same buyer–supplier pair, direct awards year after year** (7 in 6 years; every archive contract 2020–2026) and **two or more direct awards the same day just under the threshold** (KR: 4 contracts of ₩54.7–55.0 M in 24 days; 314 at ₩21.0–21.5 M vs 6 at ₩22.0–22.5 M) | CO, UA, KR | D | Framework call-offs, utilities, subscriptions, separate small purchases | Splitting partly exists (K3, K4); **pair-years new** |
| 8 | **Direct award claiming "no other supplier" while the same supplier wins open tenders elsewhere** for the same category | CO (the core of the Caldas complaint, official) | D (method + reason; same supplier at other buyers) | Switching costs, exclusive rights, different scope | **New**, cross-buyer join |
| 9 | **Recurring service switches from competition to direct award**, or competition collapses after a qualification change (5 bidders → 1) | KR (3 cases) | D (same buyer + similar title, year on year); T for the changed clause | Failed tender, changed scope | **New** |
| 10 | **Two lowest bids almost identical** (0.005 % apart), repeated tiny or regular increments | UA | D (all bids: KR, UA, PY) | Common publisher price list, licence pricing | **New**; B4/B5 cover spread and first gap only |
| 11 | **Persistent cover bidder, then rotation**: loses ≥ 5 times to the same winner, never beats it, later wins elsewhere at the same buyer; bonus if its activity does not match the product | RO | D (bid lists) | Weak competitors, lot specialists | Tested in research (KR G1/G3, P1, B10); not on the site |
| 12 | **Repeated single bids plus restrictive clauses** (local office, sample within one working day, manufacturer letters) | UA, RO, CL (3 of 6) | D for the single bids; T for the clauses (keyword scan where documents are machine-readable) | Niche markets, legal price caps (PY insurer) | Single bid exists; **clause scan new** (KR SPEC-* ideas, indicator-ideas-2026-11-06.md) |
| 13 | **Supplier far bigger than its record**: no revenue and one employee, then a large contract; reference job worth 0.5 % of the contract; **company under ~12 months old**, especially after a cancelled tender | UA, RO | R (registry; KR UsrInfoService employees, registration dates) | New subsidiary, consortium, project company | KR N5 tested, Y1 planned; **size-vs-contract new** |
| 14 | **Excluded or sanctioned supplier signing or being paid** during the exclusion (55 % of invoices inside it; addendum probably backdated) | PY | R (DNCP sanctions, KR debarments, World Bank list) + D dates | Some laws block only new contracts | **New** (PY sanctions already fetched: tools/fetch-dncp-sanctions.py) |
| 15 | **Highest bid wins after all cheaper bids are disqualified** (≥ 2 disqualified) | PY | D | Cheaper bids really non-compliant | KR B6 exists; extend to PY/UA |
| 16 | **Awarded quantity above the tendered quantity** while another line's valid bid gets nothing (50 asked, 64 awarded) | UA | D (OCDS items) | Increase clause, budget moved from a void line | **New** |
| 17 | **Design contract, then the production contract to the same supplier** within ~18 months | UA | D | Design-and-build; buyer owns the tooling | **New** |
| 18 | **Related subcontractor**: supplier and subcontractor share an address, and the reverse arrangement exists on another contract (35.78 % subcontracted) | RO | D (TED subcontracting) + R | Corporate groups, business parks | **New** |
| 19 | **Bidders sharing phone, e-mail, address or staff**; quotes behind an estimate from linked firms | UA, CL, KR (2 KFTC decisions in the pilot) | R; KR raw rows carry the winner's address and phone only | Shared accountants, business centres | **New**, needs entity resolution |
| 20 | **Dates in the wrong order** (signed before bids close, award before notice) | proposal | D | Clerical and timezone errors (common in DECP) | **New**; also a data-quality finding |
| 21 | **Upheld complaint** on the lot (Prozorro complaints, DNCP protests) | proposal | D | None, once matched to the right lot | Pairs with "official finding" |
| 22 | **Missing key fields per buyer** (offers, procedure, amount) | proposal | D | Bad publishing software | Transparency signal, not fraud |

## Document-level flags (checklist, not score)

Conditions dropped between the failed tender and the signed contract (guarantee, fire rating, warranty); material
quantity per unit far off the same estimate's other lines (91× on one line); wrong legal ground for a direct award;
payment before reported delivery or on a funding deadline; reference letter from the bidder's own circle; delivery
late but paid in full with no amendment; early termination with the penalty settled far below the contract rate;
timing that does not fit project milestones (equipment 7 months before groundbreaking; contract 10 days before the
investment review). Gaps or contradictions between official sources belong under "records to request", never as a
signal: a missing record does not prove a skipped step.

## False positives seen (suppress or explain)

Free-use loans, assembly-authorised multi-year loans, community road agreements at standard prices per km (CO);
"paid = contract value" filled by default (UA data quality); VAT regime differences breaking price comparisons; TED
republishing one award under several notices (deduplicate); amounts in different currencies (never add); KR
heavily amended multi-year design contracts, a city's statutory think tank's sole-source contracts, copier purchases,
annual bridge maintenance; the tax rebuild 0.95 % under the ₩4 bn large-firm line (lawful SME protection, line
includes VAT).

Keep off the public score: shared surnames between an official and a supplier; history of predecessor companies.

## Site fixes raised

- **Not-scored vs zero:** most Korean private (수의계약) contracts have no applicable check, so they should read "not
  scored", not ×1.0. To verify against the current display.
- **Investigation reported:** a 2024 Romanian Competition Council bid-rigging probe inspected four firms that hold
  Ministry of Finance contracts in the Romanian export; an "investigation reported" context field would apply.
- Show the lawful look-alike and "what would rule it in or out" as next-step text next to each signal.

## Intake questions for future investigations

1. The exact pattern and measurable rule (fields or clauses, original and comparison values, IDs).
2. Where it was seen (URL, document, page or field) and whether it was public or came from a request.
3. How common, with the denominator, and how the cases were selected.
4. Lawful look-alikes and which fields would confirm or rule them out.
5. What ruled it in or out in the end.
6. The outcome and its source (only an official outcome makes a case a label).

## What the proven Korean cases did (case-mechanism reading, 2026-11-13)

tools/korea-case-mechanisms.py, gemini-4-argon, all 1,221 KFTC decisions and 753 court rulings marked relevant
(1,974 texts, 15.0 M input tokens). 651 KFTC and 463 court texts are about a public buyer's tender or contract.
One reader only so far; a DeepSeek second reading of a sample is still to do, so the counts are rough.

| Scheme | KFTC | Court |
| --- | --- | --- |
| Cover bids | 498 | 88 |
| Allocation or rotation | 462 | 88 |
| Bribe for the award | 1 | 99 |
| Bid suppression or withdrawal | 80 | 19 |
| Consortium to avoid competition | 62 | 18 |
| Kickback through a subcontract | 58 | 15 |
| Related-party supplier | 51 | 19 |
| Failed tender, then private contract | 24 | 10 |
| Forged qualification documents | 1 | 25 |
| Short delivery or fake completion | 0 | 23 |
| Inflated unit price or quantity | 4 | 19 |
| Leaked estimate or reserve | 1 | 18 |

How found: mostly not stated (KFTC 579 of 651, court 239 of 463); where stated, prosecutors or police, complaints,
leniency and audits. Published fields the reader said would have shown the scheme: **all bidders' amounts** (KFTC 415,
court 67), **same bidders across tenders** (321, 60), **notice history with failed tenders** (98, 29), then contract
amendments, supplier registration date and contract unit prices (each ≤ 14).

Cover-bid rules, where stated, are almost always "bid above the designated winner" or "above the base price"; agreed
winning ratios cluster at 85–95 % of the estimate (KFTC, 157 stated) and near 99–100 % in the court cases.

Consequences for the check list above: #1 (failed tender then private contract) is confirmed as a proven route and is
first to build; #10/#11 (bid-pattern and repeated-bidder screens) cover the two fields named most often; bribes,
forged documents and fake completion (mostly court cases) leave no trace in the published fields and stay out of the
score.
