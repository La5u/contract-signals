# U.S. Census Bureau 8(a) contracting, FY2021–2025

[Open the award table](../us-census.html) · [Download awards](../data/us-census/awards.json) · [Coverage](../data/us-census/coverage.json)

## Selection

The November 29, 2026 Census records request defines the sample. Its 42 unique procurement instrument identifiers (PIIDs) match those in the December 10 response. The initial extract contained 41 of them plus five FY2026 awards outside the request. We excluded those five and verified [1333LC21C00000018](https://www.usaspending.gov/award/CONT_AWD_1333LC21C00000018_1323_-NONE-_-NONE-) against USAspending and the FY2021 transaction file.

The group covers six recipients and two offices. Each original action carries competition code B (not competed) and set-aside code 8AN (8(a) sole source). Selection by request limits any inference about wider purchasing patterns. The table identifies recipients only. It makes no findings about conduct.

## Values and sources

We used [USAspending contract transaction archives](https://www.usaspending.gov/download_center/award_data_archive) drawn from the Federal Procurement Data System. For each Census award (agency 1323), we matched modification 0 and took the action date, awarding office, recipient and potential total value including options. Values are in nominal dollars at signing. They can differ from obligations, payments and later totals on the linked award pages.

We counted original values from $4,000,000 through $4,500,000 inclusive. The lower bound is descriptive. Under [FAR 19.805-1 in the 2024 edition](https://www.govinfo.gov/content/pkg/CFR-2024-title48-vol1/pdf/CFR-2024-title48-vol1-sec19-805-1.pdf), the nonmanufacturing threshold concerned anticipated value including options. Competition also depended on expected offers and exceptions. An award amount alone cannot establish what the agency anticipated or whether two statements of work overlapped.

## Reproduction

Use the FY2021–2025 full contract archives with `tools/import-us-fpds.py --years 2021,2022,2023,2024,2025` to create the annual SQLite files. Run `python tools/build-us-census.py` from the repository root, optionally passing `--db DIRECTORY` for their location. The importer requires one original action per requested identifier and writes only the public fields and coverage summary. Archive corrections can change a later rebuild.

The timeline summarizes correspondence through December 12, 2026. No responsive records have been released. Original correspondence is private.
