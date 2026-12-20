# KONEPS workstation pilot · 나라장터 검토용

Use this copy to select public contracts for manual review on one workstation. Keep official findings and sensitive material in the agency's approved systems. This pilot has no shared accounts, access log, retention service or automated updates.

공개 계약의 검토 순위를 정하는 로컬 도구입니다. 지표만으로 위법 여부를 판단할 수 없습니다. 공고와 계약 원문을 대조하고 다른 설명도 기록하세요. 공식 기록과 민감한 자료는 기관이 승인한 시스템에서 관리하세요.

## Start a session

1. Use a trusted checkout and Node.js 22.13 or later. Supply a public KONEPS release built with the project's Korea site and top list builders. It must include `meta.json`, `buyers.json`, `top.json` and `s/`. Include matching `tb/` notice buckets for bidder comparisons. The source checkout alone lacks these large files.
2. Run `node tools/korea-pilot.cjs /path/to/release` from the project root. Omit the argument for the existing `korea-site` mirror. Open the printed address in an approved browser. Use `?lang=en` for English. The server checks for the declared shards and core files at startup. It does not authenticate the release. Keep the release unchanged during a session.
3. Check the build date in the banner and the coverage period under Dataset. Record the code revision, release and scope in your review. Use one known contract to check the institution, amount, dates and notice against KONEPS before relying on a new release. Stop if records disagree and resolve the difference.
4. Save any investigation as an encrypted file to approved storage. Check that the download completed and reopen it before closing the tab. Keep the passphrase separately. Close the tab and stop the process with Ctrl+C.

## Reproduce a comparison

Start with the [index formula and version history](score-v3.md), [indicator definitions](indicators.md) and [threshold calibration](threshold-calibration.md). The [scoring code](../scoring.js) and [comparison tests](../tests/investigate.cjs) show how the explorer applies these rules. Run `sh tests/run-all.sh` from the repository root with the [test dependencies](../README.md).

Supplier profiles use contracts in the loaded selection with one business registration number and an explicit non-joint status. Shared buyers are counted before search filters apply. Both suppliers must have contracts with the same institution. The supplier profile checks up to 20 distinct notices ordered by latest contract record date. For bidder comparisons, two bidders must appear in the same opening, including the same lot and round. Repeated appearances on one notice count once. Check which notices loaded before interpreting a count. Neither comparison changes the index or establishes an affiliation.

## Review and handoff

The initial list deliberately favors high scores. Select an institution for its records and check coverage before comparing suppliers. Missing bids or checks remain unknown. Repeated participation can reflect a small supplier market. Review the procedure, lot, amendments and alternative explanations. Have another reviewer reproduce material observations from original records before acting. Record corrections and decisions in the agency system.

The launcher listens on IPv4 loopback and serves a fixed set of resources. It has no application request log. The explorer reads notices locally, skips identity maps and persistent review notes, and omits the view from the address and JSON exports. Case notes stay in the tab until saved. The plaintext case briefing is disabled. Browser preferences may persist.

Record exports, printing and the clipboard still produce readable information. Even a selection of public records can reveal an investigation. Following an external source or attachment contacts its host. The launcher cannot control browser sync, extensions, device logs or downloaded files. Use an approved workstation and follow local rules for those channels. Never expose the launcher on a network or treat it as a shared case system.
