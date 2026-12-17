# Complete dataset feasibility validation — 16 December 2026

**Verdict: CONDITIONAL PASS for further evidence acquisition and manual feasibility review. The 100 independently usable agreements gate has NOT PASSED; training is blocked.**

The current local files contain 8,042 goods/supply contract candidates, of which 108 have 19,973 matching receipt-type rows. A stronger field/status screen leaves 15 candidate agreements and 107 agreement–item-reference groups. These are screening results, not verified contractual obligations or independent deliveries.

**Genuinely usable agreements demonstrated: 0. Independently source-verified obligations demonstrated: 0. Manually reviewed gold relations: 0.** This means none has yet passed the full evidence gate, not that no usable contracts exist. No model was trained, no application features were built, and no research performance result is claimed.

This report supersedes the earlier 81,811-contract / 59-receipt-agreement report. The old file now exists as `contractsOld.csv` and was excluded. The current `contracts.csv` was identified by its exact filename, header, size, modification time and SHA-256. Historical audit artifacts remain in `data/processed/feasibility/`; this run uses `data/processed/feasibility_current/`.

## 1. Inspection, integrity and completeness

All project documents and AGENTS.md were read. Scans used DuckDB 2.0.1, strings for IDs and original values, a 1 GB memory limit, two threads, and a 16 GB spill cap. About 61 GiB was free on the derived-output filesystem before scanning. CSV records were counted with quoted line breaks respected; physical line counts are inappropriate.

| File | Bytes | Columns | Valid records | Rejected footer records | Strict parse | Official rows checked today |
|---|---|---|---|---|---|---|
| contracts.csv | 351,887,654 | 95 | 183,352 | 5 | failed | 5,761,858 |
| execution.csv | 1,634,561,175 | 16 | 7,778,580 | 0 | passed | 7,778,580 |
| modifications.csv | 674,798,697 | 35 | 672,846 | 5 | failed | unconfirmed: query timed out |
| additions.csv | 481,560,929 | 5 | 1,676,909 | 5 | failed | 8,695,647 |
| processes.csv | 10,500,873,519 | 60 | 9,136,465 | 0 | passed | 9,136,465 |

The five current files total 13,643,681,974 bytes. Contracts, modifications and additions end in a JSON `Internal error` / status 500 response. Each has five wrong-width footer records. Therefore the preliminary totals 183,357, 672,851 and 1,676,914 include five non-data records each. The readable portions contain 183,352, 672,846 and 1,676,909 records respectively. Contracts have 183,352 unique IDs, **no duplicate contract IDs**; the five-record difference is not five duplicate agreements.

Strict failures were recorded explicitly. A separate streaming CSV recovery retained correctly shaped records and their logical source positions; no source file was edited and errors were not silently ignored. Execution and processes pass strict full-file parsing and match today's official aggregate counts. This supports export completeness at the count level, not full historical version coverage or reporting of every real delivery.

Contracts represent 3.18% of today's source count; additions represent 19.28%. They are incomplete, non-random export portions. The modifications count query timed out, but its error footer independently proves interruption. Changes since export and unknown export query bounds remain limitations.

All CSV columns were initially read as VARCHAR to preserve identifiers, comma-grouped quantities and missing values. The saved `schema_catalog.json` lists every header and its official type. Execution's awarded/planned/remaining quantities are officially numeric, received quantity is text, and dates are calendar dates. Type declarations alone do not validate values. Parsing/semantic missingness checks are separate. National IDs, bank fields, addresses and unnecessary names were excluded from retained projections; free text remains local and is represented below only by whitelisted keyword categories.

### Observed contract types

| Tipo de Contrato | rows |
|---|---|
| Prestación de servicios | 157,142 |
| Otro | 6,797 |
| Decreto 092 de 2017 | 6,478 |
| Suministros | 4,449 |
| Compraventa | 3,593 |
| Obra | 1,727 |
| Arrendamiento de inmuebles | 1,426 |
| Interventoría | 422 |
| Consultoría | 369 |
| Comodato | 369 |
| Seguros | 355 |
| Arrendamiento de muebles | 54 |
| Servicios financieros | 46 |
| Acuerdo Marco de Precios | 45 |
| Operaciones de Crédito Público | 25 |
| Asociación Público Privada | 15 |
| Venta muebles | 12 |
| Comisión | 9 |
| No Especificado | 6 |
| Negocio fiduciario | 5 |
| Concesión | 4 |
| No Definido | 2 |
| Venta inmuebles | 1 |
| Acuerdo de cooperación | 1 |

Only exact normalized `Suministros` and `Compraventa` types were screened in. Service-only and other contract types were excluded from this candidate cohort. Type alone is not enough: fuel services, mixed purchases, framework arrangements, standing orders and individual call-offs still require document review. No categorical candidate is described as a verified measurable goods obligation.

## 2. Dataset mapping and cardinality

| Source | Join field | Matched rows | Distinct matched agreements |
|---|---|---|---|
| execution | Identificador del Contrato | 150,930 | 20,763 |
| receipts | Identificador del Contrato | 39,083 | 1,022 |
| modifications | ID Contrato | 21,249 | 16,968 |
| additions | ID_Contrato | 52,650 | 41,645 |

Direct process-contract match:

| rows | agreements |
|---|---|
| 17,067 | 17,067 |

Dataset key profiles:

| Dataset | Key | Distinct nonempty IDs | Missing keys | Excess repeated grouping keys |
|---|---|---|---|---|
| contracts | ID Contrato | 183,352 | 0 | 0 |
| execution | Identificador del Contrato | 673,510 | 0 | 7,105,070 |
| modifications | ID Contrato | 541,900 | 0 | 130,946 |
| additions | ID_Contrato | 1,327,206 | 0 | 349,703 |
| processes | ID del Proceso | 9,136,372 | 0 | 93 |

Agreement joins use exact IDs and semi-joins / EXISTS against distinct contract IDs. Execution rows were never expanded by joining simultaneously to item, process and amendment tables. Repeated execution contract IDs are expected and are not event duplicates.

`contracts.Proceso de Compra` uses `CO1.BDOS`; `processes.ID del Proceso` uses `CO1.REQ`. Their exact overlap is zero. The useful dossier connection is `processes.ID del Portafolio = contracts.Proceso de Compra`, with these measured cardinalities:

portfolio_overlap:

| process_rows | distinct_processes | distinct_portfolios |
|---|---|---|
| 184,727 | 184,726 | 177,799 |

contracts_covered:

| contract_rows | goods_contract_rows |
|---|---|
| 183,224 | 8,042 |

contract_key_comparison:

| portfolio_contract_pairs | same_contract_id | unavailable_process_contract_id |
|---|---|---|
| 190,230 | 17,067 | 172,077 |

The portfolio link locates a dossier, not necessarily the same agreement. In the current join, 1,086 process–contract pairs have a different populated contract ID. A different populated process-side contract ID requires review; missing process contract IDs are not an exact agreement match. Process–contract pair counts are not delivery-event counts.

## 3. Execution evidence and data quality

| Tipo de Ejecucion | rows |
|---|---|
| Recepción de artículos | 4,146,493 |
| Porcentaje | 3,616,373 |
| No Definido | 15,714 |

Cohorts before acceptance review or deduplication:

| cohort | rows | contracts |
|---|---|---|
| contracts | 183,352 | 183,352 |
| goods | 8,042 | 8,042 |
| all_receipts | 4,146,493 | 32,689 |
| matched_goods_receipts | 19,973 | 108 |

Of the 8,042 categorical goods candidates, 7,934 have no receipt-type match in this export. That does not establish that nothing was delivered. The 108 receipt-bearing candidates comprise 46 Suministros and 62 Compraventa agreements. A simple Confirmado + description + both-date screen finds 19 agreements; adding positive numeric quantities and present item/unit fields reduces this to the 15-agreement screen above.

Matched goods receipt status:

| Estado del contrato | rows |
|---|---|
| Adhoc | 15,425 |
| Confirmado | 2,915 |
| Pendiente | 1,253 |
| Cancelado | 380 |

The [official execution dictionary](https://www.datos.gov.co/api/views/mfmm-jqmq.json), retrieved locally today, describes received quantity as received **to date** and expected/actual dates as those of the **last deliverable** registered in the plan. Creation is defined only as record creation. The [official execution guide](https://operaciones.colombiacompra.gov.co/content/envio-del-contrato-20) describes cumulative percentage plans and selecting goods/services from contract section 3 for item plans. It does not establish that each exported receipt row is a distinct accepted delivery.

Do not add these received totals, deduplicate by quantity alone, or infer increments by subtracting arbitrary rows. There is no exported immutable receipt-event ID. Plan name and item reference are candidate grouping fields, not established event identities. `Confirmado` is a source status; acceptance against a specific original requirement still needs verification. `Adhoc` is not automatically invalid; cancelled/pending records cannot be counted as confirmed receipt contributions.

### Required field availability matrix

| Required field | Matched receipt rows missing/placeholder | Available source | Limitation / action |
|---|---|---|---|
| Agreement ID | 0 | contracts.ID Contrato / execution.Identificador del Contrato | Agreement identity is supported; item identity is separate |
| Item reference | 0 | Referencia de articulos | Scope to agreement; reuse and changing descriptions need review |
| Item description | 14,298 | Descripción | Nonmissing does not guarantee meaningful text; original Spanish kept locally |
| Unit | 2 | Unidad | Coded units; meaning/conversion not verified |
| Awarded quantity | 0 | Cantidad adjudicada | Execution value, not an independent original requirement |
| Planned quantity | 0 | Cantidad planeada | Plan field, not necessarily effective contractual quantity |
| Received quantity | 0 | Cantidad Recibida | To-date value; not established incremental accepted quantity |
| Remaining quantity | 0 | Cantidad por Recibir | Balance contradictions; not a substitute for independent requirement |
| Expected date | 15,425 | Fecha de Entrega Esperada | Last-deliverable plan date, not verified original item deadline |
| Actual date | 1,631 | Fecha de Entrega Real | Last-deliverable date; validate physical acceptance and plausibility |
| Record creation | 0 | Fecha Creacion | Not established publication/update/availability time |
| Execution status | see status table | Estado del contrato | Not contract-level status despite field name |
| Required quantity / deadline | not independently verified | Original item schedule / signed clause / technical annex | No verified standalone obligation table in these five exports |
| Supplier / buyer | see coverage below | Codigo Proveedor / Codigo Entidad | Available on contract; execution has no independent party fields |
| Original clause/page reference | not verified | URLProceso is a dossier locator | Retrieve correct contract/version and item schedule |
| Amendment item scope / effective time | not verified | Modification dates/status/version/text | Not guaranteed by contract ID or extension days |

Contract text / party field missingness:

| rows | Objeto del Contrato missing | Descripcion del Proceso missing | Condiciones de Entrega missing | Codigo Proveedor missing | Codigo Entidad missing |
|---|---|---|---|---|---|
| 183,352 | 309 | 28 | 56,604 | 0 | 0 |

Item consistency:

| agreement_item_refs | multiple_units | multiple_awarded_values | multiple_received_values |
|---|---|---|---|
| 651 | 5 | 53 | 173 |

Receipt quantity/date consistency (direct numeric parse):

| received_gt_awarded | received_plus_remaining_ne_awarded | positive_receipt_no_actual_date | actual_after_creation | expected_after_creation |
|---|---|---|---|---|
| 4 | 991 | 486 | 936 | 2,482 |

Comma-removal sensitivity, not a normalization decision:

| Check | Count |
|---|---|
| received_gt_awarded | 4 |
| received_plus_remaining_ne_awarded | 1,461 |

Comma-grouped values are counted separately in `format_analysis.json`; source strings were preserved. A parser should accept only verified grouping formats and use decimal arithmetic, not blindly strip all commas. Missing quantities must stay unknown, distinct from zero. Some rows have received plus remaining inconsistent with awarded, or positive received quantity without an actual date. None is automatically a supplier failure.

All examined nonmissing dates parse using the observed export MM/DD/YYYY or ISO forms, but extreme years remain. `verification.json` records before-2000 and after-2100 review flags. No dates were silently corrected; timezone and historical availability remain unverified.

Repetitions, counted as excess rows beyond one per content group:

| Cohort | All exported fields identical | Identical except creation time |
|---|---|---|
| receipts | 457 | 1,935,056 |
| goods_receipts | 0 | 12,844 |

These are repetition counts, not counts of invalid deliveries. Removing creation time can collapse genuine repeated deliveries as well as repeated snapshots. No receipt totals or true delivery-event counts were calculated. The quantity-based screens below still contain repetitions. A sampled description keyword hit is not manual semantic validation.

Contract IDs and retained contract contents have no excess duplicates. Modifications/additions have unique event IDs in the readable portions. Processes repeat 93 process IDs; full-row duplicate equality was checked only across retained research columns, not every original process column. Global receipt full-field repeats and plan/item collisions remain documented in `profiles.json`.

## 4. Amendments, additions and scope

| Scope | Modification rows | Agreements |
|---|---|---|
| Matched receipt-bearing goods cohort | 24 | 17 |
| All readable modifications with positive extension days | 231,763 | not an item-scope count |

Matched goods/receipt amendment statuses:

| Estado modificacion | rows | agreements | with_approval_date | positive_extended_days |
|---|---|---|---|---|
| Publicado | 23 | 17 | 23 | 4 |
| Cancelado | 1 | 1 | 1 | 0 |

Matched addition categories:

| Tipo | rows | agreements |
|---|---|---|
| Modificacion General | 11 | 9 |
| No definido | 10 | 10 |
| Conclusion | 8 | 8 |
| Adicion en el valor | 5 | 5 |

Matched addition/modification overlap:

| addition_rows | agreements | shared_modification_rows |
|---|---|---|
| 34 | 30 | 4 |

Across the full readable tables, **139,655 additions** match both modification ID and agreement ID using `additions.Identificador = modifications.Identificador modificacion`. Joining to modifications' other `Identificador` field yields zero. These are shared source events and must not be counted twice.

The source includes extension days, delivery/contract start/end dates, approval/creation/version timestamps, status and version references. Delivery dates are often absent. Global missing delivery-start/end counts are 556,881 / 554,684; 16,338 approval dates are absent. Conversely, **50,811 Cancelado rows have approval dates**. Approval timestamp alone cannot authorize applying a change. Published status alone does not establish current validity, effective date or item applicability.

Additions include suspension, reactivation and other change categories, not just quantity additions. No independently verified old/new item quantity, item deadline, suspension interval, restart applicability or affected-obligation mapping was reconstructed. Full amendment histories are incomplete locally. Do not shift every item deadline by `Dias extendidos` or apply a contract-level amendment to all obligations.

## 5. Six alignment signals

| Signal | Fields / availability | Feasibility and remedy |
|---|---|---|
| Semantic similarity | Contract purpose/process text; receipt Descripción; original Spanish | Conditional. Broad purpose is not an item obligation. Extract independent item text; exclude placeholders; compare BM25/exact item rules. |
| Temporal alignment | Plan expected/actual/creation; contract dates; modification timestamps | Conditional. Need original item deadline, effective revisions and known-at evidence. Creation is unsafe for retrospective availability. |
| Supplier and party | Contract Codigo Proveedor and Codigo Entidad | Weak in current exports. Inherited party equality is constant within an agreement and not an independent signal; verify parties in documents or report/drop this feature. |
| Event type | Tipo de Ejecucion; receipt status; modification status; addition Tipo | Available structurally. Confirm semantic validity; avoid learning trivial type-to-label shortcuts; compare rules. |
| Quantity alignment | Awarded/planned/received-to-date/remaining; unit code | Conditional. Need independent required quantity, decoded compatible units and distinct accepted events. Do not derive gold labels from the same thresholds. |
| Amendment context | Modification ID, status, dates, versions, extension days, text; addition identity | Conditional. Deduplicate source events; review approval, effective time and item scope; unknown scope stays unknown. |

## 6. Five relation classes and example support

**No gold labels exist.** The following are deliberately permissive candidate screens, not class counts, physical events or annotation results. They compare execution received-to-date with execution awarded quantity only. They require Confirmado, non-placeholder description/reference/unit, positive quantities and parseable expected/actual dates. Thus they cannot independently establish any relation label.

Equal reported received and awarded totals:

| rows | agreements | item_ref_groups |
|---|---|---|
| 1,078 | 15 | 100 |

Positive reported received total below awarded:

| rows | agreements | item_ref_groups |
|---|---|---|
| 52 | 1 | 8 |

Reported received total above awarded:

| rows | agreements | item_ref_groups |
|---|---|---|
| 0 | 0 | 0 |

Agreements with multiple described item references:

| agreements_with_multiple_described_refs |
|---|
| 13 |

| Proposed label | Current evidence support | What is needed before annotation |
|---|---|---|
| `satisfies` | Equal-total candidates above; 0 verified gold | Original requirement plus a distinct accepted event that itself fulfils it. A cumulative total may combine partial deliveries. |
| `partially_satisfies` | Positive below-total candidates above; 0 verified gold | Same item, compatible units and distinct accepted contribution below the effective requirement. |
| `modifies` | Amendment candidates/status counts above; 0 verified gold | Valid approved change explicitly applicable to the obligation; shared datasets count once. |
| `threatens` | 0 verified examples; potential count unknown | Real relevant delay/risk notices. Missing/late dates and suspension categories alone are not gold threat labels. Search targeted original records. |
| `unrelated` | Multiple-item agreements offer review opportunities; 0 verified gold | Independently established obligations and genuinely different same-agreement evidence. No all-pairs count is reported as a class estimate. |

Candidate item-reference groups can overlap across quantity screens because totals change. Repeated rows inflate all row counts. In this screen, all 52 positive below-awarded rows (eight item-reference groups) are concentrated in just one agreement. That is inadequate independent group coverage for a train/validation/test comparison of partial relations, even before gold review. Invalid, cancelled, contradictory and ambiguous evidence must remain unresolved/excluded, not forced into `unrelated`. There is no justified five-class distribution or class balance estimate yet.

Use the project's event-level rule consistently: a final instalment may `partially_satisfies` the requirement by itself while cumulative status becomes satisfied. To-date totals cannot be silently substituted for instalment quantities. A prediction and a manually accepted relation must remain separate.

## 7. Real procurement candidates (partially usable, not fully validated)

Twelve distinct public agreements were selected deterministically from agreements with 1–10,000 matched receipt rows, positive reported received quantities and whitelisted goods keywords, preferring Confirmado rows with dates. This is a convenience sample, not representative sampling. Purpose summaries below are local keyword categories from contract purpose/process text; item categories are receipt-description keyword summaries. No personal data or raw descriptions are included. Dates retain source MM/DD/YYYY notation.

| Agreement / contract record | Purpose keyword categories / candidate item | Execution awarded / planned / received-to-date / remaining | Unit code | Expected / actual | Execution record / status |
|---|---|---|---|---|---|
| CO1.PCCNTR.3633226 / 67225 | food / food | 5,900 / 0 / 600.000000 / 5,300 | NXTWY.UMT.3 | missing / 05/18/2022 05:00:00 PM | 2872850 / Adhoc |
| CO1.PCCNTR.326840 / 96463 | unclassified purpose keywords / food | 1,100 / 0 / 450.000000 / 650 | NXTWY.UMT.3 | missing / 03/02/2018 02:00:00 PM | 1994661 / Adhoc |
| CO1.PCCNTR.3600456 / 20037 | paper, printing supplies, stationery / paper | 130 / 130 / 130.000000 / 0 | NXTWY.UMT.3 | 04/01/2022 05:02:00 PM / 03/14/2022 05:02:00 PM | 2420694 / Confirmado |
| CO1.PCCNTR.912920 / 847 | paper, stationery / paper | 35 / 0 / 35.000000 / 0 | NXTWY.UMT.3 | missing / 05/24/2019 02:00:00 PM | 7594048 / Adhoc |
| CO1.PCCNTR.3098908 / 54937 | furniture / printer/supply | 4 / 4 / 4.000000 / 0 | NXTWY.UMT.3 | 12/29/2021 10:49:00 PM / 12/29/2021 10:50:00 PM | 1808983 / Confirmado |
| CO1.PCCNTR.1042124 / 135414 | unclassified purpose keywords / paper | 20 / 20 / 20.000000 / 0 | NXTWY.UMT.3 | 12/30/2019 02:00:00 PM / 12/30/2019 02:00:00 PM | 22773 / Confirmado |
| CO1.PCCNTR.387729 / 75010 | unclassified purpose keywords / food | 1,500 / 0 / 900.000000 / 600 | NXTWY.UMT.3 | missing / 05/02/2018 03:00:00 PM | 3119701 / Adhoc |
| CO1.PCCNTR.604243 / 165310 | unclassified purpose keywords / computer | 176 / 176 / 176.000000 / 0 | NXTWY.UMT.3 | 11/29/2018 07:00:00 PM / 11/23/2018 09:00:00 PM | 5786338 / Confirmado |
| CO1.PCCNTR.8548692 / 180247 | furniture / furniture | 25 / 0 / 25.000000 / 0 | NXTWY.UMT.3 | missing / 12/21/2025 05:00:00 PM | 7166364 / Adhoc |
| CO1.PCCNTR.2731278 / 20139 | food / paper | 5 / 0 / 5.000000 / 0 | NXTWY.UMT.3 | missing / 12/14/2021 07:00:00 PM | 1594281 / Adhoc |
| CO1.PCCNTR.1500062 / 158399 | unclassified purpose keywords / food | 750 / 0 / 500.000000 / 250 | NXTWY.UMT.3 | missing / 05/06/2020 05:00:00 PM | 639311 / Adhoc |
| CO1.PCCNTR.1137709 / 14523 | cleaning supplies / furniture | 18 / 18 / 18.000000 / 0 | NXTWY.UMT.3 | 11/08/2019 01:00:00 PM / 11/18/2019 03:00:00 PM | 81846 / Confirmado |

**For every case:** original delivery obligation/required quantity/deadline = unknown; candidate obligation status = **insufficient evidence**; independently confirmed physical delivery = unverified; gold relation = blank. The awarded quantity shown is an execution field, not an independent contractual requirement. Expected date is a plan field. Required quantities and legal/operational conclusions were not invented. “Received” below means the exported to-date value, not independent acceptance proof.

Source locators count CSV data records from 1, excluding the header and respecting quoted newlines. All twelve receipt locators were checked independently against the original CSV and associated file fingerprint. Reference hashes are local locators, not guaranteed item identities. Full redacted fields, creation dates and uncertainties are saved in `extended_cases.json`.

- **CO1.PCCNTR.3633226** — item-reference hash `6208ef0f7750`; 172 rows for this reference, received values 2630.000000, 270.000000, 600.000000, 900.000000. Modifications: none in incomplete local modifications file. Additions: 1 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.2874185&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.326840** — item-reference hash `2c624232cdd2`; 112 rows for this reference, received values 450.000000, 650.000000. Modifications: none in incomplete local modifications file. Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.321638&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.3600456** — item-reference hash `6b86b273ff34`; 34 rows for this reference, received values 130.000000. Modifications: CO1.CTRMOD.11954493 (Publicado; modification record 322813; approval 07/26/2023 01:38:46 PM). Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.2846022&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.912920** — item-reference hash `4e07408562be`; 8 rows for this reference, received values 35.000000. Modifications: none in incomplete local modifications file. Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.791522&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.3098908** — item-reference hash `4e07408562be`; 49 rows for this reference, received values 4.000000. Modifications: CO1.CTRMOD.7432488 (Publicado; modification record 382088; approval 12/28/2021 10:59:12 PM); CO1.CTRMOD.7841280 (Cancelado; modification record 533697; approval 03/01/2022 03:54:44 PM). Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.2402524&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.1042124** — item-reference hash `25fc0e7096fc`; 18 rows for this reference, received values .000000, 20.000000. Modifications: none in incomplete local modifications file. Additions: 1 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.880633&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.387729** — item-reference hash `ef2d127de37b`; 14 rows for this reference, received values 900.000000. Modifications: none in incomplete local modifications file. Additions: 1 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.386666&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.604243** — item-reference hash `6b86b273ff34`; 24 rows for this reference, received values 176.000000. Modifications: none in incomplete local modifications file. Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.527575&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.8548692** — item-reference hash `e7f6c011776e`; 13 rows for this reference, received values 25.000000. Modifications: CO1.CTRMOD.21073263 (Publicado; modification record 118294; approval 11/28/2025 07:47:40 PM). Additions: 1 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.8863223&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.2731278** — item-reference hash `d59eced1ded0`; 9 rows for this reference, received values 5.000000. Modifications: CO1.CTRMOD.12391414 (Publicado; modification record 507171; approval 12/26/2023 11:01:34 PM). Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.2125013&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.1500062** — item-reference hash `4a44dc153642`; 12 rows for this reference, received values 500.000000. Modifications: none in incomplete local modifications file. Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.1193145&isFromPublicArea=True&isModal=true&asPopupView=true).

- **CO1.PCCNTR.1137709** — item-reference hash `4fc82b26aecb`; 4 rows for this reference, received values 18.000000. Modifications: none in incomplete local modifications file. Additions: 0 local rows. [Public dossier](https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=CO1.NTC.938725&isFromPublicArea=True&isModal=true&asPopupView=true).

No amendment listed above was verified as changing the selected item. Absence from the incomplete amendment files does not prove no amendments exist. Every case still needs original item schedule, quantity/unit/deadline, item identity, acceptance record, snapshot chronology and applicable amendment review. Differences between purpose and item keyword categories are further review flags, not proof of an unrelated relation; keyword summaries can miss context. **Fully validated cases: 0; partially usable candidates shown: 12.**

Targeted attempts to open the public dossiers for current candidate CO1.PCCNTR.3600456 and earlier candidate CO1.PCCNTR.526534 failed in the web reader. The browser inventory was empty, so an interactive review was unavailable. No original contract PDF/annex or receipt document was obtained. This is a concrete access limitation, not evidence that documents do not exist; it prevents a complete independent obligation reconstruction in this run.

## 8. Training feasibility and realistic study size

The proposed frozen multilingual Sentence Transformer + structured features + XGBoost pipeline is plausible, but **not trainable as a defensible five-class research model from the current verified material**. Millions of receipt rows do not imply millions of independent labelled examples. Repetitions, agreement concentration, missing descriptions, coded units, unavailable item requirements and scarce/unknown threat/change examples are the main risks. Model choice remains an experiment, not a validated result.

Planning recommendations (targets, not observed data sufficiency):

- **Manual feasibility exercise:** review 10–20 agreements, including these twelve, and establish at least one complete item–requirement–accepted-evidence trace. Resolve unit and snapshot semantics before scaling.
- **IPD:** target at least 100 genuinely eligible agreements and roughly 500–1,000 reviewed pairs, plus independently reviewed status references. An initial 100–200-pair annotation exercise can refine guidelines, but is insufficient evidence of robust five-class generalization. If rare classes cannot span independent agreement groups, demonstrate retrieval/rules and supported labels, and disclose the incomplete taxonomy.
- **Final evaluation:** provisionally target 300–500 verified agreements and 3,000–5,000 reviewed pairs, adjusted after a class-coverage and learning-curve study. Seek enough held-out agreements per supported class (a planning floor around 20 per class is useful, not a statistical guarantee). Report actual supports and agreement-cluster uncertainty; do not pad rare classes with synthetic rows.

Split entire agreements before model fitting/tuning, e.g. 70/15/15 only when groups/classes permit. Keep revisions and linked repeated content together; audit cross-agreement identical text and near-duplicate procurement families. Never split rows randomly. Do not tune on test results. Fit corpus-dependent preprocessing on training only. Use only information demonstrably available by target time; do not use later snapshots, future cumulative totals, revised final deadlines or label-derived quantity/status features.

Compare BM25, frozen semantic similarity, exact item-key rules, structured rules and a simpler supervised model on identical reviewed cases. Evaluate candidate recall separately. Measure macro/per-class F1, class supports and held-out status accuracy only after gold annotation. Avoid contract ID as a learned memorization feature and explain that inherited party equality can be uninformative. Class weighting or grouped resampling can be considered only on training data after class support is known. A smaller, honestly evaluated task is preferable if all five relations cannot be supported.

## 9. Original documents, additional downloads and next steps

**Original sources are necessary for the present candidates**, unless a versioned authoritative electronic item schedule can provide equivalent independent evidence. PDFs are not inherently mandatory: the relevant electronic contract section 3, item/price schedule, technical annex, signed clauses and delivery schedule may be sufficient. Review the correct versions, not merely a matching dossier. Record exact document/item/clause/page, quantity, unit, deadline, parties, approval/effective/known-at evidence and source hash. Obtain acceptance/receipt documentation where the export cannot resolve physical event identity.

Do not use execution's awarded quantity to define the obligation and then “validate” it using received/remaining values from the same execution plan. Contract purpose, contract end date and total contract value are insufficient substitutes for item requirements. If historical evidence availability cannot be recovered, discuss an explicitly narrower current-snapshot study with the supervisor; do not claim retrospective longitudinal reconstruction.

Additional acquisition is needed **selectively**, not millions of indiscriminate downloads:

1. Review original documents for 10–20 existing receipt-bearing goods agreements first. Resolve access locally using the public dossier links and save only necessary research extracts under ignored data storage.
2. From receipt-bearing contract IDs, request a bounded cohort of necessary contract fields; start with 200–300 candidates if needed to obtain 100 verified eligible agreements. Record query bounds, stable ordering, pagination, source counts and hashes. Keep new acquisitions separate from all existing files.
3. Recover complete modification/addition histories only for the selected cohort, deduplicating shared event IDs. Verify original/amended item scope, approval, effective time, suspension/restart effects and history completeness.
4. Record unit code mappings from authoritative evidence, receipt identity/acceptance semantics and available-at chronology. Exclude or mark unresolved cases that cannot support the stated task; missing evidence is not proof of nondelivery.
5. Maintain a reviewed agreement/obligation eligibility ledger with rejection reasons. Final usable counts and mutually exclusive rejection counts cannot yet be asserted without original-source review. Mechanical failure counts overlap and must not be added as unique exclusions.
6. Finalize event-level annotation guidelines and second-review/adjudication arrangements where feasible. Measure class support across agreements before agreeing to a five-class benchmark, grouped splits or model fitting.
7. Confirm ethics acceptance and the official IPD rubric with the student/supervisor. Only after feasibility and annotation gates pass should adapter/application implementation and model training begin.

**PASS is not justified:** the 100-usable-agreement target and independent obligation/event gates remain unmet. **FAIL is also not established:** real receipt-bearing goods candidates and public source locators exist, so targeted recovery is justified. CONDITIONAL PASS applies to continued investigation, not training readiness or proof that the target will be reached.

## 10. Reproduction and evidence

Raw files were read only, never uploaded, modified, renamed or deleted. Final size/mtime checks match scan-start values for all five. SHA-256 fingerprints for the four unchanged datasets match the earlier independent audit; current contracts deliberately differ from the old file. All twelve receipt case locators were checked directly in the CSV. These checks support scan consistency, not a guarantee that the source itself reports every delivery. Source metadata declares `CC_40_BY_SA`; personal data minimization still applies. Git status reports this directory is not a Git repository, so no commit was possible.

Run from the repository root with the existing pinned audit environment:

```bash
export DEALPROOF_DATA_DIR='/media/prabath/E67819907819609B/uni/5th year/FYP/datasets'
export DEALPROOF_AUDIT_OUT="$PWD/data/processed/feasibility_current"
.venv/bin/python scripts/check_source_metadata.py
.venv/bin/python scripts/audit_datasets.py
.venv/bin/python scripts/run_feasibility_checks.py
.venv/bin/python scripts/render_feasibility_report.py
```

The checks run sequentially to avoid DuckDB writer conflicts. A new run replaces derived audit outputs only; use a new output directory to retain another dated run. The renderer updates this report. Dependencies are in `requirements-audit.txt`; no model dependencies or weights were installed.

Evidence under ignored `data/processed/feasibility_current/`:

- `audit_summary.json`: full headers, file fingerprints, strict parse outcomes, footer record locators, valid counts, key profiles and research-field missingness.
- `schema_catalog.json`: every export header mapped to official type; source dictionaries are in `*_metadata.json`.
- `profiles.json`, `format_analysis.json`, `complete_analysis.json`, `portfolio_join.json`: exact SQL and aggregate counts for joins, fields, repetition, types/statuses, numerical sensitivity and candidate screens.
- `extended_cases.json`: twelve redacted candidate cases with exact source records, plan fields, amendment references and explicit uncertainties. No original obligation or gold label is asserted.
- `verification.json`, `source_verification.json`: arithmetic checks, source stat/hash comparisons, date/approval review flags and direct CSV case checks.
- `*_source_check.json`, `*_count.json`: timestamped official queries/counts or explicit timeout; `original_source_access.json`: document-access limitation.
- Per-script logs and minimized local `audit.duckdb`: restricted local reproducibility artifacts. Free text stays here and is not suitable for public redistribution without review.

Official metadata/count endpoints are recorded in those manifests. Dataset pages: [contracts](https://www.datos.gov.co/d/jbjy-vk9h), [execution](https://www.datos.gov.co/d/mfmm-jqmq), [modifications](https://www.datos.gov.co/d/u8cx-r425), [additions](https://www.datos.gov.co/d/cb9c-h8sn), [processes](https://www.datos.gov.co/d/p6dx-8zbt). Counts are point-in-time observations, not permanent source totals.
