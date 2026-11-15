# US labels: plan (2026-11-15, research only)

Goal: labelled federal awards (FPDS) so every check with FPDS data can be rated in the US (cross-country matrix "Next
tests" item 4). Rewards focus: US + Korea (owner 2026-10-20).

## What exists (checked 2026-11-15)

- FPDS awards: /mnt/data/contract-signals/us-fpds (46 GB, tools/import-us-fpds.py, 2007-2026).
- Case list: us-labels/sol-cases-1.tsv, 116 cases (DOJ/court/audit), researched per case into
  us-labels/cases/<id>/contracts.json (tools/research-us-case-contracts.py). Families (keyword split of conduct_type):
  collusion 25, corruption (bribery, kickbacks, steering) 33, status fraud (SDVOSB/8(a)/HUBZone/DBE fronts) 52, other 6.
- Matches (tools/match-us-case-contracts.py): by contract number 8 cases / 254 awards (21 collusion, 13 corruption,
  220 status fraud); by company name at the case agency in the conduct years 65 cases / 480,747 awards (too broad:
  a fuel cartel member's every fuel award at DLA in 12 years). Collusion documents name 77 contracts, 21 found.
- DOJ press releases: us-doj/press, 274,792 releases (tools/fetch-us-doj-press.py); 376 mention bid rigging/cover
  bids/collusion together with public procurement words. The case list holds only 25 collusion cases, so these are
  the main source of new collusion labels.

## Label families and tiers

Families are rated separately, as in Korea (collusion; corruption; status fraud is not a procurement-integrity
finding about the award and is kept apart, never pooled with collusion).

- Tier A: the award is named by number in a court/audit document and the awardee is a case company.
- Tier B: awards to a case company at the case's agency/office within the conduct years, restricted to the products of
  the case (PSC/NAICS of tier-A awards or the product named in the case). Without a product restriction, not a label.
- Comparison: same awarding office (else sub-agency) and fiscal year, other vendors, same PSC 2-character group.
- Frozen holdout: case-hash fold 0 (20 %), as in Korea; design on folds 1-4.

## Steps

1. Extract cases from the 376 DOJ releases (public texts, DeepSeek through ~/.local/bin/mistral): companies,
   agency/office, contract or solicitation numbers, products, conduct years, federal vs state/local, outcome.
   Keep only federal (FPDS-visible) cases; state/local cases noted for later.
2. Merge with sol-cases-1, deduplicate by companies + years.
3. Match to FPDS (numbers first, then tier B with product restriction); per-case counts; spot-check 20 cases by hand.
4. Cohort + checks: single offer, not competed / extent_competed, solicitation procedure, modification count and
   growth, award vs base and all options, time from solicitation to award, the investigator patterns with FPDS fields.
   One CV range per continuous measure; holdout confirmation.

Individuals are never written (company names stay in the local cache only); outputs in the repository are aggregates.
