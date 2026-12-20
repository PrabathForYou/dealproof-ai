# Development progress — initial context snapshot (2026-12-16)

## Confirmed research decisions
- Alignment and monitoring (not feasibility prediction); public procurement measurable goods delivery obligations.
- Colombia SECOP II primary, Paraguay DNCP fallback. Proposed architecture and six feature groups, five candidate relation labels, deterministic state engine and preliminary IPD scope described in the other docs.
- XGBoost and multilingual sentence embeddings are proposed; model selection/accuracy and exact taxonomy remain to be validated.
- Payment full export cancelled; not required for core proof of delivery.

## Verified directly from uploaded samples (rechecked in ChatGPT on 2026-12-16)
- Original six API CSV samples each contain 1,000 data rows. Contracts 95 columns, execution 16, modifications 35, additions 5, processes 60, payments 34. The independent contracts and execution samples had zero overlapping contract IDs.
- Original execution sample contains 983 `Porcentaje` and 17 `Recepción de artículos` rows. Filtered `mfmm-jqmq (1).csv` contains 1,000 receipt rows from 35 unique contract IDs.
- Five targeted one-row contract files (four `Compraventa`, one `Suministros`) match 110 rows in the filtered execution sample: 46 for CO1.PCCNTR.1467201; 2 for CO1.PCCNTR.633979; 10 for CO1.PCCNTR.809159; 35 for CO1.PCCNTR.653427; 17 for CO1.PCCNTR.200124.
- The filtered execution sample has 399 repeated rows when all columns except `fechacreacion` are compared. This confirms repetition, not necessarily that each repeat is a duplicate physical receipt.
- Targeted modification and additions files each contain 16 rows across four of the five contracts. They share the same contract ID distribution. Determine exact modification identity overlap and event semantics before counting them separately.
- These findings demonstrate basic joinability and a promising subset, not obligation-level linkage, unique receipt identity, independent source validity, complete history or model training readiness. No final evaluation scores have been established.

## User-provided local observations (not independently verified)
- Folder `/media/prabath/E67819907819609B/uni/5th year/FYP/datasets`, ~13 GB total. Terminal listing showed five files `export.csv` (150 MB), `export (1).csv` (1.6 GB), `export (2).csv` (644 MB), `export (3).csv` (460 MB), `export (4).csv` (9.8 GB). Owner read/write directory and file permissions for user's local account. ChatGPT does not share that local access.
- User pasted headers, confirming datasets are contracts, execution, modifications, additions and processes respectively. Rename commands were provided but execution not confirmed. See DATASET_SPECIFICATION.md for exact headers and proposed names.
- Local complete export row counts, CSV integrity, source count comparison, record overlap, completeness, disk free space and suitable cases remain unverified. 150 MB contracts export could be incomplete; investigate.

## Status checklist
- [x] Define research direction and candidate architecture.
- [x] Identify official dataset IDs and expected headers.
- [x] Verify small uploaded sample-level contract join and receipt rows.
- [x] Audit actual local exports, completeness, IDs, fields and duplicates — completed 2026-12-16; three exports are interrupted, so complete data acquisition remains unresolved.
- [ ] Verify independent obligations and receipt event semantics on matched goods contracts.
- [ ] Confirm data use/ethics acceptance and official IPD rubric with supervisor.
- [ ] Build adapter, common schema and pilot eligibility report.
- [ ] Finalize annotation protocol; create gold pairs; assess class support.
- [ ] Establish grouped split, baselines, features and train candidate classifier if feasible.
- [ ] Implement graph, deterministic state engine and tests.
- [ ] Integrate minimal UI/API; run real demo and evaluation.

No implementation milestone beyond dataset acquisition/sample analysis is claimed completed. Verify actual repository contents before starting work. Do not assume prior ChatGPT or Work chats are accessible to Codex.

## Decision log template
| Date | Decision or observed result | Evidence/command | Status/limitation | Next action |
|---|---|---|---|---|
| 2026-12-16 | Small sample join is promising | 5 contract IDs match 110 filtered receipt rows | Not full data validation | Audit local exports |

Append updates only after verifying the evidence. Keep unverified assumptions explicitly marked.


## Full local feasibility audit — 2026-12-16

This update supersedes the initial snapshot's statements that local full-file access/counts were unverified. All six referenced project documents and AGENTS.md were read before audit work. See [the detailed report](DATASET_FEASIBILITY_REPORT.md), reproducible scripts in `scripts/`, and local aggregate evidence under ignored `data/processed/feasibility/`.

- Verified the five renamed CSVs directly: 13,448,834,085 bytes total. Contracts: 81,811 readable rows; execution: 7,778,580; modifications: 672,846 readable rows; additions: 1,676,909 readable rows; processes: 9,136,465.
- Contracts, modifications and additions each fail strict parsing because they end in a JSON `Internal error`, status 500. Each contains five malformed footer records. Their readable portions were separately recovered with explicit error accounting; originals were unchanged.
- Official current counts obtained: contracts 5,761,858; execution 7,778,580; additions 8,695,647; processes 9,136,465. Global modifications count timed out. Execution/processes pass strict parsing and current-count comparison, without proving complete historical event coverage.
- Readable contracts include 1,923 Suministros and 1,647 Compraventa agreements. Execution contains 4,146,493 receipt-type rows across 32,689 agreements. The local goods/receipt join yields 21,903 rows across 59 agreements; a stricter Confirmado + non-placeholder description + expected/actual-date screen leaves 16 candidate agreements. Neither count establishes verified original obligations.
- Goods receipt rows have 10,192 excess repetitions when creation time is excluded, 12,588 missing/placeholder descriptions, 358 Cancelado statuses and coded units not yet decoded. Quantity formatting includes comma-grouped strings; they were preserved, with a separate sensitivity check.
- Official execution dictionary describes received quantity as received to date, expected/actual dates as the last deliverable's dates, and creation time only as record creation. Distinct physical receipt identity, update/availability chronology and full snapshot semantics remain unresolved. Do not sum these rows or reconstruct historical states from creation time alone.
- Additions event identifiers match modifications.Identificador modificacion plus contract ID for 139,655 rows. They must not be counted as independent events. The other modifications identifier field has zero such matches.
- contracts.Proceso de Compra uses CO1.BDOS, while processes.ID del Proceso uses CO1.REQ: zero direct matches. A targeted official API check and full local follow-up scan verify the useful portfolio connection. processes.ID del Portafolio links 81,745 readable contracts, including all 3,570 goods candidates. This yields multiple dossier/process/contract pairs; identity still needs checking.
- Five real redacted cases with logical source-record locators are in the report. No independent original item obligation, physical receipt event or item-specific amendment scope has been verified for them. One candidate's amendment has an approval date but status Cancelado: approval time alone is insufficient. A targeted original dossier request returned HTTP 403; no original annex or acceptance document was obtained.
- No gold relation labels, grouped dataset split, model training or research performance metrics were produced. The feasibility/annotation gates remain NOT PASSED. Next: targeted contract/history recovery, original item schedules/acceptance documents, unit mapping and temporal/event-semantic review, then a reviewed eligibility pilot. Confirm ethics acceptance and official IPD requirements with the supervisor.
- Environment: Python 3.12.3, DuckDB 2.0.1 in .venv; primary scans limited to 1 GB working memory, two threads and 16 GB temporary spill. Original files were only read; SHA-256, file-size and modification-time consistency recorded. No raw data sent to external AI services. Personal/bank/address columns were omitted from retained tables and public-facing reports.
- Git limitation: .git is an empty read-only placeholder; git status reports this is not a Git repository. No commit was possible. .gitignore and requirements-audit.txt were added for future reproducibility.

Reproduction: run the commands in DATASET_FEASIBILITY_REPORT.md. Verification checks table counts, repetition arithmetic, all five case source locators and final source size/mtime. Source metadata/count results include query timestamps; subsequent remote counts may differ.

| Date | Decision / finding | Evidence | Limitation | Next action |
|---|---|---|---|---|
| 2026-12-16 | Hold training; proceed with evidence recovery and manual feasibility review | audit_datasets.py, profile_feasibility.py, check_formats.py, check_portfolio_join.py and local JSON results | Three interrupted exports; independent obligations, units, events and availability not verified | Recover a bounded cohort and review original documents before annotation |


## Current contracts re-audit — 16 December 2026 (supersedes earlier cohort totals)

The user supplied a newer `contracts.csv` alongside `contractsOld.csv`. The previous audit described the older export. This run explicitly excluded `contractsOld.csv`, rebuilt all five minimized audit tables, and retained the earlier artifacts separately. See [the complete current report](DATASET_FEASIBILITY_REPORT.md). Current evidence is under ignored `data/processed/feasibility_current/`.

Verified results:

- Current contracts: 351,887,654 bytes, **183,352 valid records and unique contract IDs**, no duplicate contract IDs. The preliminary 183,357 total includes five malformed error-footer records, not five duplicated agreements.
- Execution: 7,778,580 valid records; modifications: 672,846; additions: 1,676,909; processes: 9,136,465. Contracts/modifications/additions each end in five wrong-width JSON Internal error / status 500 footer records. Execution/processes pass strict parsing and match official counts checked today. Global modifications count timed out. Contracts are only 3.18% of the current official count, additions 19.28%; representativeness is not established.
- Types: 4,449 Suministros + 3,593 Compraventa = **8,042 categorical candidates**. Goods/receipt intersection: **19,973 rows across 108 agreements** (46 Suministros, 62 Compraventa). This is not 108 usable research agreements. Of the goods candidates, 7,934 have no receipt match; this is not proof of nondelivery.
- Exact agreement overlaps, rows / unique agreements: execution 150,930 / 20,763; receipt-only 39,083 / 1,022; modifications 21,249 / 16,968; additions 52,650 / 41,645; processes direct contract ID 17,067 / 17,067. Semi-joins/EXISTS avoid multiplying events.
- Process portfolio link covers 183,224 contracts and all 8,042 goods candidates, but 190,230 process–contract pairs include 1,086 different populated contract IDs and 172,077 unavailable process contract IDs. Portfolio linkage is dossier-level only; direct process-ID namespace join remains zero.
- Matched goods receipt fields: 14,298 missing/placeholder descriptions; two missing/placeholder units; 15,425 missing expected dates; 1,631 missing actual dates. There are 380 Cancelado, 1,253 Pendiente, 15,425 Adhoc and 2,915 Confirmado rows. No full-field receipt duplicates in this cohort; 12,844 excess content repetitions when creation time is excluded. There are 651 agreement–item-reference groups, including five with multiple unit values and 53 with multiple awarded values. No physical receipt totals were summed.
- A simple confirmed/description/both-date screen yields 19 agreements. Adding present item/unit fields and positive parseable quantities leaves **1,130 rows, 107 item-reference groups, 15 agreements**. These are candidates only. Equal execution quantity screen: 1,078 rows / 100 groups / 15 agreements. Positive below-awarded screen: 52 rows / eight groups / **one agreement**. These are not gold labels or independent event counts, and do not support robust five-class grouped training.
- Receipt-bearing goods agreements have 24 local modification rows across 17 agreements (23 Publicado, one Cancelado). All have approval timestamps; the cancelled row demonstrates that a timestamp is insufficient. There are 34 addition rows across 30 agreements, four overlapping modification identity+agreement. Global overlap remains 139,655. Original scope, effective time and complete histories remain unverified.
- Twelve real candidate agreements with positive reported received totals were exported with redacted purpose/item keyword summaries, quantities, dates, statuses, local source positions, amendment references and public dossier URLs. Every receipt locator was verified directly against the original CSV. No original item obligation or distinct accepted physical receipt event has been established. Case category summaries are keyword screens, not manual semantic annotations.
- Original-document access failed in the web reader for a current candidate (CO1.PCCNTR.3600456) and an earlier candidate; no interactive browser is available. Public-ID searches found no indexed documents for three earlier candidates. No original PDF/annex or acceptance document was obtained; this does not establish document absence.
- **Verdict: CONDITIONAL PASS for continued investigation; 100 independently usable agreements gate NOT PASSED. Verified original obligations: 0; fully validated agreements: 0; gold labels: 0.** These are current validation counts, not claims that usable cases do not exist. Training and application implementation remain blocked.

Validation: full `audit_datasets.py` run; all eight sequential checks in `run_feasibility_checks.py` passed. Case selection was then improved to retain positive reported receipts; the affected case/analysis/verification scripts were rerun successfully. `verify_current_sources.py` confirms all five final source size/mtime values and all twelve direct CSV case checks; the four unchanged source hashes match the earlier audit. `python3 -m compileall -q scripts` passed. Audit DuckDB limit: 1 GB/two threads/16 GB spill; about 61 GiB free before scans. Raw files were read only; no raw rows were uploaded. Git remains unavailable because this is not a Git repository; no commit was made.

Next: review original item schedules/acceptance sources for 10–20 candidates; resolve unit/event/availability semantics; recover bounded necessary contract and amendment histories; build a reviewed eligibility ledger aiming for 100 genuinely usable agreements; finalize manual annotation and grouped class coverage before training. Suggested IPD/final pair sizes in the report are planning targets, not produced datasets or guarantees. Confirm ethics acceptance and official IPD requirements with the supervisor.

| Date | Decision / evidence | Limitation | Next action |
|---|---|---|---|
| 2026-12-16 | Hold training despite 108 joined goods/receipt agreements; full current audit and checks completed | Only 15 stronger field-screen candidates; no independent original obligations, distinct accepted events or gold classes verified | Targeted original-source review and bounded acquisition before annotation/model work |


## Colombia OCDS 2022 investigation — 17 December 2026

Read AGENTS.md, all core project documents and the previous feasibility report. Investigated the additional local directory `/home/prabath/Downloads/colombia_api_2022.csv/2022` without changing raw files. The new [OCDS feasibility report](OCDS_DATASET_FEASIBILITY_REPORT.md) is separate from the previous SECOP II report. Reproducible scripts and aggregate evidence are under `scripts/*ocds_2022*.py` and ignored `data/processed/ocds_2022_feasibility/`.

Verified findings:

- All 14 new CSVs pass strict parsing, totalling 1,150,200,586 bytes. Main: 317,090 rows; contracts/awards: 276,687 each; contract/award items: 276,570 each; tender items: 316,952. Full file sizes, headers, row/null counts and fingerprints are in inventory.json. Main/contracts/contract-items also passed independent streaming counts and width checks.
- All 317,090 main rows have platform **SECOPI** and tag **compiled**. Main dates span 1 January–20 April 2022, not the full calendar year. All source URIs are SECOP I detail pages. The OCP registry describes an archived publication ending April 2022; the exact local archive/query provenance was not independently authenticated.
- All contract item IDs equal six-digit UNSPSC classification codes; descriptions equal classification descriptions. There are only 1,785 distinct codes across 276,570 contract parents, each with one item row. Every contract item has equal ID/description/classification content at tender and award stages within the same process. These are category records, not verified quantified delivery lines.
- The local set contains **no structured item quantities, units, item delivery deadlines, document metadata or amendment history**. General contract periods and preProcurement milestones do not establish item deadlines. Contract purpose text includes 663 numeric-plus-unit keyword candidates, but these are unreviewed and not extracted obligations.
- Verified internal `_link` hierarchy and awardID relationships without multiplying rows. All contract/award IDs are numeric; no verified external crosswalk to CO1.PCCNTR identifiers exists. Prefixing/stripping IDs or joining classifications would invent identity.
- Searched the full prior execution table, then independently scanned **all 7,778,580 raw execution rows**, including **4,146,493 receipt rows across 32,689 agreement IDs**. Exact OCDS contract/award IDs and the union of main release/OCID/tender identifiers produced **zero matching execution rows**. Current raw execution SHA-256 matches the earlier audit. This was not limited to the previous 15 or 108 candidates.
- New matched agreements, matched obligation–receipt cases and gold labels: **0**. Ten real unmatched diagnostic records were exported and checked directly against original main/contracts/items CSV source positions. They are explicitly not successful research cases or gold labels.
- All new records are compiled snapshots with one main record per OCID, not a release history. Epoch-millisecond date interpretation shows later update times than main.date throughout. Signing dates include an outlier in 2094, and 158 populated contract ends precede starts. No dates were corrected and no latest snapshot was treated as a historical original requirement.
- Previous SECOP II duplicate/cumulative receipt, cancellation, unit and amendment-scope limitations remain. No matched new receipt cohort exists to aggregate or label. Existing 108 categorical goods/receipt candidates and 15 stronger field-screen candidates remain unchanged; neither is independently validated by this new dataset.

**Verdict: FAIL for this supplied OCDS 2022 + SECOP II execution combination.** It does not solve the original obligation gap or demonstrate the 100-agreement target. This is a bounded negative acquisition result, not a finding that the overall research is impossible. The previous conditional recovery path remains: obtain correctly identified, versioned SECOP II item schedules/technical annexes and distinct accepted evidence, beginning with a bounded receipt-bearing cohort. Do not download more years of this same archive or train models expecting the mismatch to resolve.

Validation commands: `audit_ocds_2022.py`, `profile_ocds_2022.py`, `verify_ocds_2022.py`, `extend_ocds_2022.py`, `ocds_2022_diagnostics.py`, `render_ocds_2022_report.py`, `check_ocds_2022_report.py`; script syntax checked using `python3 -m compileall -q scripts`. Seven final checks passed, including source stats, full raw execution scope/zero overlap and direct diagnostic locators. Memory capped at 1 GB/two threads, spill cap 8 GB; roughly 58 GiB disk available before scans. Raw data remained read only and no raw rows or personal information were uploaded. No labels, training, model metrics or application features were produced. Git still reports this is not a repository, so no commit was possible.

| Date | Decision / evidence | Limitation | Next action |
|---|---|---|---|
| 2026-12-17 | Reject this OCDS 2022 pairing as a solution to missing SECOP II obligations; zero overlap in full raw execution scan | SECOP I category-level compiled records lack quantities/units/item deadlines and a verified SECOP II crosswalk | Inspect a bounded correct-platform SECOP II original-source sample before any further bulk acquisition or training |

## Paraguay DNCP bounded document pilot — 17 December 2026

Report: [PARAGUAY_DNCP_FEASIBILITY_REPORT.md](PARAGUAY_DNCP_FEASIBILITY_REPORT.md). This is a separate source investigation, not an expansion of the Colombia export or a model experiment.

- Investigated procurement 446434 and ten additional goods procurement IDs, one selected contract record per ID, across eleven categories. Convenience sample; no representative national success rate is claimed.
- Downloaded 39 PDF URLs / 38 distinct contents, 72,834,633 bytes. Verified PDF magic, size and SHA-256 against provenance. Extracted 172 of 198 pages locally; 37 PDFs fully extracted, two fuel bundles limited to two pages each. Unexamined order links: 119. Uniform receipt bundles are byte-identical and must not become two delivery events.
- Actual contract and acceptance contents support 20 inspected item–quantity correspondences across five agreements. These are candidate links, not fully usable obligations or gold labels. Construction has two brand conflicts; computer and uniform receipts lack explicit unit columns; OCR misread sand 75 as 15 and contract MAG 30 as 20 until visual review.
- Procurement 441376: independent contract requires 50,400 Unidad of lacosamide. Separate partial/final acceptance acts for PO 030/2024 record 22,400 on 31 October 2024 and 28,000 on 25 November 2024. Both events are partial against the original total; cumulative quantity becomes complete after the second. Timeliness is unresolved because order dispatch time is missing.
- Read independent deadline rules for construction (72 hours after supplier receives PO), computers (30 calendar days after PO receipt), medicines (10 working days after PO dispatch) and uniforms (45 calendar days from the day after receipt of a measurement-request note). Original trigger evidence is missing. No standalone original PO was verified; construction PO 32 is listed but its actual document was not recovered.
- Inspected three actual amendment documents across two agreements: fuel 2025 lot monetary ceiling increases; agricultural 2025 lot 1 monetary ceiling increase; agricultural adenda 01/2024 correcting lot 2 lime attributes from Kilogramos to Unidad / 50 kg bag. Effective-time interpretation and complete historical chains remain unresolved. Support documents were not counted again as amendments.
- Zero actual delay notices, verified suspension/restart events, item deadline changes or gold relation labels. Open monetary contracts, dispatch notes, internal stock transfers, later IT attachments and repeated paperwork cannot be treated as fixed requirements or separate accepted deliveries.
- **Verdict: CONDITIONAL PASS for further targeted source validation; zero complete agreements under the strict deadline/identity/version gate. The 100-agreement target and five-class training gate remain unpassed.** Prioritise original orders/acknowledgments and a second 20-contract recovery pilot; no national bulk download is recommended yet.

Commands: `python3 scripts/dncp_pilot_audit.py` verifies source bytes and builds the source appendix; `python3 -m py_compile scripts/dncp_pilot_fetch.py scripts/dncp_collect_pilot.py scripts/dncp_pilot_ocr.py scripts/dncp_pilot_extract_batch.py scripts/dncp_pilot_audit.py` checks script syntax. Acquisition/extraction manifests and local Spanish OCR are under ignored `data/processed/paraguay_dncp_pilot/`. No raw existing dataset was modified, no documents were sent to cloud OCR/AI, and no training or application features were produced. This directory still lacks `.git`, so no commit is claimed.

| Date | Decision / evidence | Limitation | Next action |
|---|---|---|---|
| 2026-12-17 | DNCP actual documents solve the existence of independent item schedules and show genuine partial deliveries; one amendment changes an item unit | Missing deadline triggers and historical state checks mean 0 complete agreements; warning-notice class unverified | Recover original PO/measurement-request triggers in the strongest cases, then screen 20 targeted contract records before sizing collection toward 100 retained agreements |

## Paraguay DNCP extended review, 2026-12-17

The [extended feasibility report](PARAGUAY_DNCP_EXTENDED_FEASIBILITY_REPORT.md) covers 20 additional agreements and revisits the original 11. Across the 31, one agreement has verified quantities and a contractual deadline, eight have verified quantities with incomplete deadlines, and 22 have insufficient evidence. Agreement 461580 has four matching lines and a dated acceptance act. Physical arrival remains uncertain. The recovery search found no new original purchase orders or supplier acknowledgments for the earlier 11. No actual delay notice was verified.

Decision: conditional pass for targeted collection. Screen fixed-date and signing-triggered agreements and fully review ten before estimating the cost of reaching 100. Five-class training remains deferred.

## SECOP II pilot rebuild, 18 December 2026

The separate rebuilt pilot contains 150 agreements and 291 amendments. All amendment IDs, agreement joins, and cancellation flags matched the recovered source. The rebuild preserves the month-first AM/PM receipt timestamps. Three public procurement links returned HTTP 403 and the official OCDS API timed out. No independently verified item obligation was added. [Rebuild and source check](SECOP2_PILOT_REBUILD_REPORT.md)

## Recovered SECOP II cohort field coverage, 18 December 2026

The full 1,072-agreement screen yielded 2,102,914 receipt rows. All agreements had an item reference and parseable expected, actual and creation timestamps on screened rows. Of these, 1,043 had a screened row with all audited receipt fields including a positive planned quantity. Recovered amendments covered 938 agreements, including published rows in 862. The structured files still do not independently verify original item obligations, distinct acceptance events or item-specific amendment scope. [Cohort feasibility audit](SECOP2_RECOVERED_COHORT_FEASIBILITY.md)

## SECOP II shelving acceptance follow-up

The user-supplied payment bundle contains a SENA certificate for CO1.PCCNTR.1055627. It confirms acceptance of 104 shelves on a certificate dated 24 September 2019. The contractual annex confirms 104 and the CSV reports 104 received. SECOP's recorded actual date is 3 October. Quantity alignment is independently verified for this case and the contractual deadline is unresolved. [Spot check and page references](SECOP2_DOCUMENT_VALIDATION_SPOT_CHECK.md#follow-up-with-the-buyers-payment-bundle)
