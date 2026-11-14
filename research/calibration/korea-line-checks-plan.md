# Korean goods contract lines: #4, #5a, #16

Definition fixed 2026-11-14. Read only the local cache, snapshot available filenames at each source scan, and never fetch. Downloads arriving after that scan belong to the next run. Source rows and derived contract TSVs stay outside the repository. No amounts are rated.

- Reuse `korea-pattern-checks.metadata` and `write_rows`: the existing export supplies IDs, buyers, cases, groups, weights, values and years. Blank the supplier output column. Use the earliest available contract version, as the existing pattern checks do; map unified IDs only when unique, otherwise require an exact decision-contract ID with compatible unified ID. All goods buyers supply references, including buyers outside the label export. Supplier business IDs live only in an in-memory map to run-local integer surrogates (the explicitly required temporary database snapshot retains its original schema).
- Deduplicate by unified contract ID (decision ID fallback), item ID, and explicit line position where published; otherwise SHA-256 of the product name. Keep latest `chgDt`, falling back to `rgstDt`, with a deterministic hash tie-break. Lines with no item ID cannot supply price references. Indistinguishable same-item/same-name lines cannot be recovered separately without a published position. Removed lines cannot be inferred from an append-only feed.
- **#4:** private means exactly `수의계약`; competitive categories come from `korea-pattern-checks.COMPETITIVE`. For each valid private line, find the nearest strictly earlier competitive date for that item, separately within its supplier and across suppliers. Same-date reference ties use their median unit price. Export each contract's unweighted mean log price ratio and mean day distance over matched lines, separately for the two reference populations. No time window or price cutoff.
- **#5a:** same-item/year median unit price over all valid deduplicated goods lines, across all buyers (includes the line itself). Year follows the original contract signing date. Export population SD and mean of line log ratios where at least two lines have references. Missing/nonpositive prices stay unknown.
- **#16:** cached `bids/announcements/Thng/*.jsonl.gz` contains `prdctQty`; no fetch needed. Deduplicate notice number/order by change/registration date. Match the contract's exact notice number/order. Require all awarded lines to identify one item and one class, with complete nonnegative quantities, and a positive notice quantity. Require matching 8-digit contract class / prefix of 10-digit notice class. Exclude notices whose product list contains multiple products or an unfamiliar nonempty format. Export summed awarded quantity / notice quantity. This is a conservative class match: the contract feed lacks the notice's final two class digits and explicit quantity units; installation, packaging and changed scope remain review questions. Missing inputs are unknown; summary reports `no field` when no non-null notice quantity field is observed.
- **Rating:** import `korea-pattern-holdout.read`, `fold`, and `choose`. The latter uses the same `korea-curves.Data`, comparison-percentile interval candidates, `cv_range`, and `best_range` as `korea-pattern-checks.rate`. Design exclusively on case/buyer hash folds 1–4; rate that single frozen interval on fold 0 with `korea-curves.rated`. Unaccepted design ranges get zero decision points. No handpicked cutoffs or size scores. TSV is directly readable by `tools/korea-pattern-holdout.py`.
- **Resources:** DuckDB directly streams explicit JSON columns from gzip files, with a 3 GB DuckDB memory limit, two threads, and all spill under `~/.cache/contract-signals/spill`. Contract SQLite databases are backed up sequentially into the temporary spill workspace on a full run; `KOREA_CONTRACTS_DB` can supply an already-local primary snapshot, analogous to `KOREA_LINKS_DB`. A sample reads sources directly and caps each source independently. Progress JSON has stage, done/total, rate, ETA and last error; logs suppress source-bearing exception text. Spill workspaces are removed on normal completion or handled failure.

From the repository root, run the sample (partial histories, not population calibration):

```bash
OUT="$HOME/.cache/contract-signals/korea/line-checks-sample"
systemd-run --user --wait --pipe --collect \
  -p MemoryMax=6G -p MemorySwapMax=0 \
  --working-directory=/home/lasu/coding/contract-signals \
  /usr/bin/env OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python3 -B -I tools/korea-line-checks.py \
  /mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz "$OUT/lines.tsv.gz" \
  --sample 10000 --sample-year 2025 \
  --temp "$HOME/.cache/contract-signals/spill" \
  --rate "$OUT/lines.json" --status "$OUT/lines.status.json"
```

Full run, including frozen-holdout rating:

```bash
OUT="$HOME/.cache/contract-signals/korea/line-checks"
systemd-run --user --wait --pipe --collect \
  -p MemoryMax=6G -p MemorySwapMax=0 \
  --working-directory=/home/lasu/coding/contract-signals \
  /usr/bin/env OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 \
  python3 -B -I tools/korea-line-checks.py \
  /mnt/data/contract-signals/korea/eb/audit/rows-0.tsv.gz "$OUT/lines.tsv.gz" \
  --temp "$HOME/.cache/contract-signals/spill" \
  --rate "$OUT/lines.json" --status "$OUT/lines.status.json"
```

Observed inventory during implementation: 8,637 line files, 1.09 GB compressed; latest nonempty day inspected was 2025-08-25. New downloads can expand this. Allow roughly 30 minutes–3 hours for the full scan and rating, provisionally 3–5.5 GB RAM (hard cgroup cap 6 GB), and at least 50 GB free spill space for the ~31 GB SQLite snapshots plus joins/sorts. These are estimates, not measured full-run results.

Validation: small synthetic in-memory/temporary fixtures check ingestion, latest-version deduplication, contract linkage, nearest prior prices/distances, and conservative quantity ratios. The real `--sample 10000 --sample-year 2025` invocation was attempted under the required systemd cap, but the sandbox rejects the user bus with `Operation not permitted`, before Python starts. Therefore no real-data sample results or runtime/RAM measurements are available here; run the sample command above outside the sandbox.
