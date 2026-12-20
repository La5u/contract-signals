# Bidwatch

**[Open the explorer](https://contracts.lasu.dev)** · [Methods](docs/score-v3.md) · [Data licences](docs/data-sources.md) · [Public evidence](docs/public-evidence.md) · [U.S. Census Bureau 8(a) case study](us-census.html)

A static explorer for published public-procurement records from South Korea, France, Chile, Colombia, Czechia, Paraguay, Portugal, Romania, Ukraine and the United Kingdom. It flags contract characteristics that may deserve a closer look, such as awards without competition, single offers, repeated awards to the same supplier, or long durations. Every row links to its source and shows which checks could or could not be evaluated.

**Use signals to prioritize review.** This prototype lacks independent validation for operational use. Scores neither establish wrongdoing nor estimate its probability. Zero gives no assurance that a contract is free of problems. “Not assessed” means no check ran. The explorer makes no legal findings or automated procurement decisions.

![Explorer showing dataset selection, search, advanced filters and a table of sourced procurement signals.](docs/images/explorer.png)

*French procurement records.*

## Use it

For the [KONEPS workstation pilot](docs/korea-pilot.md), run `node tools/korea-pilot.cjs` with a local public mirror. The launcher limits access to the explorer and selected public files. It disables persistent review notes and plaintext case briefings.

Open **[contracts.lasu.dev](https://contracts.lasu.dev)** (live since **2026-09-26**, Cloudflare Pages; use this launch date wherever one is asked, e.g. data.go.kr use-case forms), or run it locally from this folder:

```sh
python -m http.server 8000   # then open http://localhost:8000
```

You can also open `index.html` directly. If the browser blocks loading built-in data under `file://`, use the local import control for a JSON or CSV file.

- **English, Spanish, French or Korean:** pick a language in the header (or add `?lang=es` / `?lang=fr` to the link). Only the interface is translated; contract descriptions, justifications and names stay exactly as published.
- **Privacy**. Records stay in your browser. The static host receives requests and may process network metadata. No account, cookies, analytics or uploads. Local storage holds theme, filter preferences and review marks. Notes and JSON exports are plaintext. Keep confidential details out.
- **Filters**. Expand advanced filters to see available checks and counts. Your browser remembers the panel setting.
- **Record panel:** click a subject to open its panel: the record's own facts, its signals in one line each, context, sources, and a list of unassessed checks under *Details*. Notes that apply to the whole dataset are under *Scope and limits*, not repeated per record. Step through results with *Previous*/*Next* or <kbd>j</kbd>/<kbd>k</kbd>; <kbd>/</kbd> jumps to search, <kbd>Esc</kbd> closes. *Print* gives a one-record case sheet with its sources and the link it came from.
- **Korean investigations**. Search filters loaded contracts and suggests institutions. Select an institution to load its records. The ranked subset cannot support market estimates. Open a subject for timeline, original sources, follow-up checks and comparisons. Profiles link identified counterparties by institution code or business registration number. Joint awards stay outside single-firm profiles. In a supplier profile, expand shared buyers to compare both firms’ contracts before table filters. Load bidder comparisons separately for up to 20 distinct notices, newest record dates first. Counts use only openings that identify the selected supplier. Shared buyers alone do not establish competition.
- **Comparisons**. Peers share buyer, signing year, business type and procurement method within half to twice the latest declared amount. Comparisons use the loaded institution before table filters and exclude the focal record and records with only a first change date. Medians and check rates need ten known observations each. The ten-record cutoff is a display choice. Scope, geography, partial periods and missing bids can affect comparisons. The index is unchanged.
- **Case files**. Use *Add to investigation* on each record. Compare bidders to count distinct notices where two IDs appear in the same opening, including unsuccessful bids. Only requested notices contribute. Connections describe participation alone. Loading notices reveals their IDs to the data host. Cases stay in the tab until saved. Save each as a separate encrypted file over HTTPS or localhost (10 MB maximum). Keep the passphrase separately. Briefings include your notes in plaintext. Verify imported snapshots against the original sources. Files do not certify authorship.
- **Review marks:** under *Details*, mark a record *Follow up*, *Referred* or *Reviewed*. Marks stay in the browser and do not affect the index or shared links.
- **Sharing**. The address keeps the dataset, institution, structured filters, sort and open record. Typed searches and free-text filters stay out of automatic links and JSON view metadata. Use *Copy search link* to include them explicitly. Anyone with the link can read the terms, and browsers may retain shared links. Opening one applies the search and removes the terms from the address, so refreshing clears them. Click a heading to sort, then again to reverse. The Sort menu adds official findings first, notice publication and amount increase.
- **Export:** *CSV* / *JSON* downloads every filtered record, not just the current page. An empty index means not assessed. *Copy page summary* copies the visible page as sourced notes.
- **Private investigations on localhost.** When a filtered result matches a local identity map, choose *CSV with real names* or *JSON with real names*. These plaintext downloads start with `PRIVATE-` and use the first available local supplier name. Unmatched pseudonyms stay masked. Private addresses and identifiers from the maps stay out. Ordinary downloads and *Copy page* use the public supplier fields. Search link copying is unavailable while identity maps load or when a map contains entries, during local imports and in the workstation pilot. The filters still apply on screen and to downloads.
- **Reading the export.** Sum the signed points marked `counted` in `scoreContributions` to reproduce the index in points. Other entries show context and checks superseded within a family. Check `indexStatus` and `uncheckedFamilies` before interpreting a zero.
- **Theme:** use the sun or moon to switch between light and dark. The three-dot menu offers the system theme, dataset import and help.
- **Your own data:** *Import a dataset*, in the three-dot menu, reads JSON, CSV or OCDS locally and never uploads it. CSV column mapping, a validation preview, and explicit confirmation are required before loading. Browse-only/no scoring is the default; French v3 is opt-in and does not verify jurisdiction, source, or completeness. Limits and JSON/OCDS details: [docs/data-format.md](docs/data-format.md).

## Datasets

| Dataset | Records | Scoring |
| --- | ---: | --- |
| France · eight buyers (Ville de Paris, Ardèche, Rennes, Nantes, Bordeaux, Grenoble, Dijon, Tours) — DECP contracts 2024–2025, reconciled with buyer feeds and open-data lists | 5,286 | French v3 checks |
| France · Tours — BOAMP/TED notices | 66 | linked correction checks; 6 evaluated, 60 not assessed |
| France · 3 Feb 2025 — BOAMP consultation notices | 10 | documents, not assessed |
| France · nationwide BOAMP award sample + 8 CRC audit dossiers | 3,010 | French v3 checks; audit findings outside the index |
| Chile · MOP / Maule region / Puente Alto — Mercado Público licitaciones 2024–2026 | 522 | Chilean checks |
| Colombia · MEN / Caldas / Usaquén — SECOP II contracts 2024–2026 | 7,560 | Colombian checks |
| Paraguay · Fernando de la Mora — DNCP OCDS 2024–2025 | 84 | Paraguayan checks |
| Paraguay · MOPC / Central / Asunción — DNCP OCDS 2024–2026 | 293 | Paraguayan checks |
| Portugal · Infraestruturas de Portugal / CIM Cávado / Lisboa — TED award notices 2024–2026 | 488 | EU eForms checks |
| Romania · Ministry of Finance / Cluj county / Cluj-Napoca — TED award notices 2024–2026 | 321 | EU eForms checks |
| Czechia · Ministry of Finance / Moravian-Silesian region / Ostrava — TED award notices 2024–2026 | 630 | EU eForms checks |
| Ukraine · Ministry of Health / Vinnytsia region / Dnipro — Prozorro contracts 2024–2026 | 488 | Ukrainian checks |
| United Kingdom · FCDO / Lincolnshire / Milton Keynes — Find a Tender award notices 2024–2026 | 1,081 | UK checks |

Choose a country, then its source/cohort. Korea opens the 5,000 highest-scored contracts nationwide; choose a contracting institution to see all of its contracts. The subset is built with `node tools/build-korea-top.cjs <site-dir>` and published as `top.json` alongside the static buyer shards. All filters, sorting and exports apply to the loaded subset or institution.

Every check belongs to one universal indicator catalogue ([docs/indicators.md](docs/indicators.md)), while eligibility and thresholds follow each jurisdiction.

Each dataset is a bounded cohort chosen before scoring. None of them is exhaustive or representative. Underlying datasets are never silently merged or deduplicated; the global scan preserves collection provenance. Amounts are never converted between currencies or summed across sources. For suppliers with a French SIREN, the explorer shows the **current** public name from the company register, not the name at the contract date. Companies with restricted register listings are not named. Provenance and gaps are in each `data/*-coverage.json`, and licences in [docs/data-sources.md](docs/data-sources.md).

**Profiles.** Open any row and choose *Buyer profile* or *Supplier profile* to see that organisation's contracts, its signal rates next to the whole dataset's, and its main counterparts.

**Personal data.** Suppliers who are private individuals are shown by name, as the publishers release them, but their national ID numbers (Colombian cédulas, Ukrainian individual tax numbers, Chilean RUNs, Paraguayan cédula-based RUCs) are replaced by a stable pseudonym (`tools/personal_ids.py`). Publishers release these numbers lawfully; this site does not need to repeat them. Contact details are never imported.

**Check it yourself.** *Sources and how to verify*, above the table, gives each dataset's publisher, portal, API, licence, raw snapshot and rebuild command. Every row has a *Verify it yourself* section with the official pages and documents published for that contract (for Paraguay: the award page with tenderers and evaluation report, the call page, and the signed-contract PDFs), plus the identifiers to search on the portal if a link moves. Copied summaries and CSV/JSON exports carry the same links (`verifyUrls`).

## Accuracy reviews

- **BOAMP↔DECP links:** of nine candidate pairs, seven remain unconfirmed candidates and two were dismissed, with reasons in the [correction log](research/link-corrections-log.md). Three BOAMP↔TED notice versions are verified; no DECP link or amount is confirmed. Sources and reproduction: [docs/public-evidence.md](docs/public-evidence.md) (`python tools/build-public-link-evidence.py` rebuilds the ledger offline).
- **Ukraine:** a [public-only audit](research/ukraine-public-audit.md) of the 488-contract cohort found seven of eleven amount differences explained by net/VAT basis; four remain unresolved. An omitted amendment list means zero changes, so the importer's zero default is correct. No scores changed.

These are targeted checks, not a measured accuracy rate.

## The index

See the [index formula and interpretation](docs/score-v3.md). Only measured points count: a check takes its country's own measurement on labelled cases, else the lowest points any labelled country measured for the same kind of check, else it is context at ×1.0 ([docs/score-v3.md](docs/score-v3.md)). Each row shows 9 checks for France, Paraguay and the TED cohorts (the jurisdiction's own eight and the universal late-publication check; Tours adds a linked-notice check), 10 for Colombia and 13 for Ukraine, plus the five evidence-based checks only on records that carry evidence, each as *signal*, *evaluated*, *not assessable* or *out of scope*. Larger contracts earn no extra points. A few checks use an amount only as a threshold or share (the French legal direct-award threshold, the relative amount increase, the Ukrainian UAH 200,000 direct-contract report, and the buyer-share checks). Legal citations, company names and official findings never add points. Colombia, Paraguay, Ukraine and the TED cohorts (Portugal, Romania) use their own checks. TED holds only procedures above the EU thresholds, so the Portuguese and Romanian cohorts are not a picture of those countries' procurement.

- French method: [docs/score-v3.md](docs/score-v3.md)
- Colombian method: [docs/score-colombia.md](docs/score-colombia.md)
- Paraguayan method: [docs/score-paraguay.md](docs/score-paraguay.md)
- Ukrainian method: [docs/score-ukraine.md](docs/score-ukraine.md)
- Portugal and Romania (TED eForms) method: [docs/score-ted.md](docs/score-ted.md)
- Court outcomes and reported investigations (kept outside the index): [docs/adjudicated-outcomes.md](docs/adjudicated-outcomes.md)
- Paraguay pilot notes and other candidate countries: [docs/paraguay-pilot.md](docs/paraguay-pilot.md), [docs/international-pilots.md](docs/international-pilots.md)
- Dated history of every delivery, count and design decision: [docs/project-journal.md](docs/project-journal.md)
- Low-cost, voluntary adoption and usability-feedback proposal: [docs/adoption.md](docs/adoption.md)
- Bounded source/coverage expansion and metadata evidence: [docs/expansion.md](docs/expansion.md)

## Development

Plain HTML, CSS and JavaScript: no framework, build step, dependency or runtime API call. Importers under `tools/` use the Python standard library and keep raw source snapshots in `data/` (large ones gzipped, byte-exact).

```sh
sh tests/run-all.sh            # every suite; NO_BROWSER=1 skips the Chromium test
```

The browser test needs Playwright **1.58.2**, installed outside the project: `npm install --prefix /tmp/procurement-browser playwright@1.58.2` (set `PLAYWRIGHT_PATH` for another location, `CHROMIUM_PATH` for another browser). GitHub Actions runs the same script on every push (`.github/workflows/tests.yml`). After any change to the scoring engine (`scoring.js`, `checks-*.js`, `records.js`, `views.js`; listed in `index.html` with `data-engine`), run `node tools/review-score-v3.cjs` so the review report matches the new engine hash, and `node tools/build-first-pages.cjs` (the prepared first pages are scored by it). Interface translations live in `tools/i18n_table.py`; run `python tools/i18n-strings.py` after editing it.

BOAMP-published dataset content is documented under Licence Ouverte 2.0 based on DILA's legal notice and official data.gouv.fr dataset records; null licence fields in the BOAMP API catalogue do not undo that dataset-level evidence. Third-party attachment/content scope and privacy questions remain. The documented Annuaire business dataset supports LO 2.0 for the project's limited supplier name/status/identifier enrichment, not every API field. Retained source evidence: [docs/source-rights-evidence.json](docs/source-rights-evidence.json). See [docs/data-sources.md](docs/data-sources.md) and [personal-data inventory](docs/personal-data.md).

Every dataset can be rebuilt offline from its raw snapshot. The snapshots are kept privately, not in Git or on the site, because they hold contact details and names of people (2026-11-09); without them, the importers fetch again from the source:

| Dataset | Rebuild |
| --- | --- |
| Paris & Ardèche DECP | `python tools/import-decp-paris-ardeche.py --offline` |
| Six cities DECP | `python tools/import-decp-cities.py --offline` |
| Tours notices | `python tools/import-tours-notices.py --offline` |
| 3 Feb 2025 consultations | `python tools/import-consultations.py --offline` |
| Nationwide BOAMP sample | `python tools/import-boamp-sample.py --offline` |
| Chile (Mercado Público) | `python tools/import-chilecompra.py --offline` |
| Colombia SECOP II | `python tools/import-colombia-secop2.py --offline` |
| Paraguay DNCP | `python tools/import-paraguay-dncp.py --cohort fernando\|3buyers --offline` |
| Portugal, Romania, Czechia (TED) | `python tools/import-ted-cohorts.py --cohort portugal\|romania\|czechia --offline` |
| Ukraine (Prozorro) | `python tools/import-prozorro.py --offline` |
| United Kingdom (Find a Tender) | `python tools/import-find-a-tender.py --offline` |

Linked notice/bid checks and the bounded three-contract API sample: [method and collection controls](docs/linked-evidence.md). `python tools/fetch-linked-records.py` shows its plan without making requests.

**Portugal BASE preparation (not yet bundled):** `python tools/import-portugal-base.py` prints its plan without archive reads or network calls. The implemented streaming importer retains published supplier names but omits supplier NIFs and competitor identities; it produces a private, browse-only candidate before explicit publication review. Extraction is deferred while on battery. Commands, coverage/conflict handling and limits: [docs/portugal-base.md](docs/portugal-base.md).

After any rebuild, refresh the browser copies: `python tools/build-web-data.py` (slim DECP and SECOP II files in `data/web/`, without archival fields the explorer never reads) and `node tools/build-first-pages.cjs` (each dataset's default first page, shown while the full file downloads). `tests/test_build_web_data.py` fails when either is stale.

`--download` fetches a new snapshot instead; it is not a fixed archive (the DECP index, for instance, keeps only the latest modification of each contract). `python tools/enrich-suppliers.py` refreshes French supplier names and `python tools/fetch-dncp-sanctions.py` the Paraguayan sanction snapshot (`--offline` re-applies either).

## Hosting

Any static host works; all paths are relative. For Cloudflare Pages: no build command, output directory `/`. `_headers` sets a Content Security Policy that only allows the site's own files, plus `Referrer-Policy: no-referrer`. Keep Rocket Loader, Email Address Obfuscation and Web Analytics off: they rewrite pages or add scripts. The largest file, `data/colombia-secop2.json` (15.6 MB), is under Cloudflare Pages' 25 MiB per-file limit.

## Licence

Code and original documentation: [MIT](LICENSE). Third-party data and source documents retain their original rights; see [data/LICENSE.md](data/LICENSE.md) and the [source-by-source licence register](docs/data-sources.md).
