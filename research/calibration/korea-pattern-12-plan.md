# Korea investigator pattern 12 — 2026-11-14

Research only: repeated single bids plus restrictive clauses. No site or points changes.
Use existing pooled export labels/weights; no reconstructed labels, fixed score cutoffs,
size signal, names, contacts or exported supplier IDs. The supplier metadata column is blank.

`tools/korea-spec-clauses.py` scans document links once, stdlib only, accumulating on disk.
The single top-level lexicon counts seven families: brand/model/manufacturer, equivalent,
patent/utility model, certification, experience, local firm and sole supplier. Alternatives
within a family do not overlap; different families may overlap. Total is their sum.
It sums slots and months per spec/kind (month = earliest observed), exports character count,
raw occurrences and occurrences/10,000 characters. Empty/whitespace/failed extraction means
unknown counts, not zero. Other readable documents with no matches have zero counts.
The token scan measures mentions, not whether a requirement is discriminatory; lawful niche
markets, compatibility and statutory certification are plausible explanations.

`tools/korea-pattern-12.py` links original `versions.cntrct_no` to the pooled `id`, then
`versions.notice_no` to specs via both announcement `bfSpecRgstNo` and reverse
`new-sources.sqlite.spec_notices` (`bidNtceNoList`). This is the S1–S4 linkage, across notice
orders; numeric notice+order references reduce to 11-digit notice numbers, new R-style
references retain their 13-character notice key. Raw prespec files are the fallback when
the sources database is absent. Distinct linked specs are pooled by total counts/total chars,
using readable text only; no readable linked spec means unknown. Cross-kind duplicate spec
IDs in the count file fail rather than multiply text. Posting times are not used for linkage.

Bid counts come from `korea-label-checks.Bids.opening`, the existing B1 source, using notice,
order and winner/lot matching. Original contracts of pooled buyers form available history;
suppliers become run-local integers before disk writes. Prior means strictly earlier signed
date (same-day wins excluded), across business kinds. Prior single-bid count is unknown if
any earlier win lacks a bid count; share divides by all earlier wins and is unknown with no
earlier wins. A known empty earlier history has count zero. This conservative treatment also
leaves measures unknown where earlier private awards have no bid records. Missing supplier
or signed date leaves history unknown. No earlier-than-source-coverage history is inferred.
Joint columns contain each density (including total) only when the selected opening has
exactly one bid; other openings stay unknown, so range calibration uses that subset directly.

Each continuous column gets one CV-chosen interval through `korea-pattern-holdout.choose`
(the `korea-curves.py` chooser used by `korea-pattern-checks.rate`). Design uses folds 1–4;
frozen fold 0 confirms the unchanged interval. Rejected design ranges get no points. Value
remains the existing calibration control, never a scored column. `--rate` writes confirmation
JSON; the raw TSV is also directly readable by `korea-pattern-holdout.py`.

Resources: server SQLite cache 32 MiB plus one document; extractor caps source texts at 2 M
characters. Local SQLite cache 64 MiB, disk-backed histories, in-place read-only source DBs,
no 28.7 GB copy. SQLite temporary files use `~/.cache/contract-signals/spill`; DuckDB is not
needed. Run locally under the required 6 GiB systemd cap. Both tools write status JSON;
server stderr also logs done/total files, rate and ETA. Samples truncate sources and histories
and are smoke checks, never calibration.

Validation here: both CLIs and syntax checked; scanner ran on four synthetic document links
(two slots of one spec, one readable zero-match spec, one unreadable spec). No real spec-text
path is mounted here. A read-only first-1,000 pooled-row linkage probe found 1,000 original
contracts, 922 notices and 8 reverse-spec links (0.87% of notices); this excludes direct
announcement links and is neither full-population nor readable-text coverage. Full-run
`*.summary.json` reports pooled/contract/notice/spec/readable/joint coverage and known counts
for each measure. The sandbox blocks the user systemd bus, so the capped local run was not
launched. No tests were added or run.

Run from `/home/lasu/coding/contract-signals` on each machine. On the home server:

```bash
python3 tools/korea-spec-clauses.py /data/contract-signals/cache/korea/spec-clauses-sample.tsv.gz --sample 100
systemd-run --user --unit=korea-spec-clauses --collect --working-directory="$PWD" -p MemoryMax=1G -p MemorySwapMax=0 -p StandardOutput=append:/data/contract-signals/cache/korea/spec-clauses.log -p StandardError=append:/data/contract-signals/cache/korea/spec-clauses.log python3 tools/korea-spec-clauses.py /data/contract-signals/cache/korea/spec-clauses.tsv.gz
```

Transfer only `spec-clauses.tsv.gz` to `~/.cache/contract-signals/korea/spec-clauses.tsv.gz`
on the local machine using your usual transfer method. Then locally:

```bash
r12out="$HOME/.cache/contract-signals/korea/pattern-12"
mkdir -p "$r12out" "$HOME/.cache/contract-signals/spill"
systemd-run --user --unit=korea-pattern-12 --collect --working-directory="$PWD" --setenv="KOREA_CONTRACTS_DB=$HOME/.cache/contract-signals/korea/opnstd.sqlite" -p MemoryMax=6G -p MemorySwapMax=0 -p "StandardOutput=append:$r12out/run.log" -p "StandardError=append:$r12out/run.log" python3 tools/korea-pattern-12.py /mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz "$r12out/measures.tsv.gz" --specs "$HOME/.cache/contract-signals/korea/spec-clauses.tsv.gz" --temp "$HOME/.cache/contract-signals/spill" --rate "$r12out/holdout.json"
```

For a bounded local smoke run, use the same command with a different unit/output name,
append `--sample 1000`, and omit `--rate`. Defaults select `new-sources.sqlite` and
`bid-features-2026-11-02.sqlite` under `--base`; override `--sources`/`--bids` if rebuilt.
Monitor `spec-clauses.tsv.status.json` on the server and `measures.tsv.status.json` locally.
