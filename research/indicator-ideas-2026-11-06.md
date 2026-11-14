# New indicator ideas, 2026-11-06

Brainstorm only: nothing here is fixed in a plan or rated. Sources: a Terra (high) brainstorm over
`docs/indicators.md`, `IDEAS.md`, `research/korea-new-apis-fields.md` and the cross-country matrix, checked against the
existing plans (`korea-labels-plan.md`), plus ideas from the spec-text download. Before any rate, each idea that is
taken up gets a fixed definition in the country plan, as usual (one CV-chosen range per continuous measure, size only
as a control, tested in every labelled country with the fields).

Already covered, so left out: plan-to-award method change (L3), objections to a spec (S3, S4), notice change count and
timing (H1, H2), persistent cover bidder (G1/G3, pair P1), rotation (B10, G2).

## Spec documents (사전규격 text and properties, download running until ~10 Nov)

Since 2026-11-06 01:55 every downloaded spec also keeps its document properties (`meta`: author, last saved by,
company, application, created and saved times; HWP5, HWPX, OOXML, OLE and PDF; per member for archives). About the first tenth of the
documents (fetched before that) have text only; the originals are deleted, so their properties are gone.

| ID | Idea | Fields | Notes |
| --- | --- | --- | --- |
| **SPEC-AUTHOR** | The spec's author, last-saved-by or company property names the winner or another bidder (normalised firm name or business number), not the buyer | `meta.*`, bidder names/business numbers of the linked tender | New with the properties. Most values are generic ("user", "Administrator") or the buyer; a firm's name there means the document passed through it. Expect few hits, high LR. |
| **SPEC-TEMPLATE** | Spec created years before its posting, or the same created timestamp appears in specs of different buyers | `meta.created`, `rcptDt`, buyer | Two specs sharing a creation second come from one source file. Pairs with SPEC-CLONE. |
| **SPEC-BRAND** | A mandatory brand or model without "or equivalent" (동등 이상) | spec text | Needs a brand list (from MAS item names) and negation handling. |
| **SPEC-CLONE** | Rare passages copied across buyers, later won by the same firm | spec text, buyer, winner | Exclude standard clauses (frequency across all specs). MinHash on paragraphs. |
| **SPEC-TAILOR** | Rare combination of mandatory requirements (dimensions, certifications, compatibility) within the item class and period | spec text, item class | Hard; start with certification names. |
| **SPEC-INCUMBENT** | Compatibility with an installed product or proprietary system made mandatory | spec text, prior winner at buyer | Keyword start: 호환, 연동, 기존 시스템. |
| **SPEC-TIGHTEN** | A qualification absent from the advance spec appears in the final notice | spec text, notice attachments | Needs notice attachments (not downloaded). |

## Shopping-mall call-offs (납품요구, download ~2 days at 6 workers from 10:00)

| ID | Idea | Fields | Notes |
| --- | --- | --- | --- |
| **MAS-SPLIT** | Same buyer, supplier and item: call-offs within a short window whose sum crosses the second-stage competition (2단계경쟁) threshold while each stays under it | requests and item lines, amounts with VAT, dated threshold rule | K4 covers private contracts only; this is the call-off version. Threshold from the MAS rules in force on the date. |
| **MAS-BUNCH** | Call-off amounts bunched just under the 2단계경쟁 threshold, by buyer | request amount, buyer | Legal-threshold kind: the X comes from the rule, not from data. |
| **MAS-STEER** | A buyer's share of an item's call-offs going to one MAS supplier, against that item's national supplier shares | items, supplier business number, item id | Concentration within call-offs; size only as a control. |
| **MAS-PRICE** | Line unit price above contemporaneous call-offs of the same item id, unit and region | item lines | Overpricing side, court and audit families. |
| **MAS-BENCHMARK** | Unit price above the PPS price-info reference (가격정보) for the matched item and date | items, 15129415 prices | Matching is the hard part. |

## Plans, notices, contracts

| ID | Idea | Fields | Notes |
| --- | --- | --- | --- |
| **PLAN-QUANTITY** | Awarded quantity far from the planned quantity | plan `qtyCntnts`, contract item lines | Complements L2 (amount growth). |
| **NOTICE-RESTRICT / RELAX** | A notice change adds (or removes) a restrictive condition: region, licence, experience | change history `chgItemNm`, before/after values | Content of the change, not its count (H1). |
| **CONTRACT-SCOPE** | The contract's item lines or title change materially after award | contract versions | Scope substitution after competition. |
| **BID-ABSENCE** | A regular bidder stays away exactly when a particular rival wins | every bid 1995–2026 | Suppression; needs the full bid history (refetch running). |
| **BID-ENTRY-PRICE** | Winning bid rates fall when an occasional outsider enters | every bid, reserve price | Cartel price effect; per buyer-item market. |

## First to test

1. SPEC-AUTHOR: cheap once the download ends, and new evidence that nobody else has.
2. MAS-SPLIT and MAS-BUNCH: the call-off data is new and the rule gives the threshold.
3. SPEC-TEMPLATE: just the properties, no text analysis.
4. BID-ENTRY-PRICE: collusion family, where labels are strongest.
5. SPEC-CLONE: heavier, but the text is the main reason for the download.
