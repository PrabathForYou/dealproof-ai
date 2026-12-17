# Colombia OCDS 2022 dataset feasibility validation

**Audit date: 17 December 2026. Verdict: FAIL for the supplied OCDS 2022 + SECOP II execution combination.**

The new files do **not** solve the missing independently verifiable contractual delivery obligations problem. They contain SECOP I procurement records, while the available receipt evidence is SECOP II. A fresh scan of the entire execution CSV found zero exact identifier matches. The contract item records are classification-level entries without structured quantities, units or item delivery deadlines. All process records are compiled snapshots, not an original release history.

**New matched agreements: 0. New verifiable obligation–receipt cases: 0. New gold labels: 0. The 100 independently verifiable agreements target remains unmet.** This finding concerns these supplied files, not the impossibility of the research or all Colombian OCDS publications. No model training or application implementation was performed.

The previous SECOP II report remains valid for its own source cohort: 108 joined goods/receipt agreement candidates, 15 passing a stronger field screen, and zero fully independently validated agreements. Adding unrelated records does not turn those candidates into validated cases. See [the previous report](DATASET_FEASIBILITY_REPORT.md).

## 1. Scope, files and parsing

Read AGENTS.md, the research context, architecture, dataset specification, IPD scope, implementation plan, development progress and previous feasibility report before making audit changes. The investigation stays focused on measurable goods delivery obligations and auditable monitoring.

New input directory: `/home/prabath/Downloads/colombia_api_2022.csv/2022`. Existing SECOP II directory: `/media/prabath/E67819907819609B/uni/5th year/FYP/datasets`. The two different `contracts.csv` files were kept separate. `contractsOld.csv` was excluded.

All 14 CSV files in the new directory were inspected. All columns were parsed as strings to preserve identifiers and source formats; date/numeric checks were separate. DuckDB 2.0.1 used a 1 GB working-memory limit, two threads and an 8 GB spill cap. About 58 GiB was free before scanning. Source rows were not loaded together into a Python or pandas dataframe.

| File | Bytes | Columns | Data records | Strict CSV parse |
|---|---|---|---|---|
| awards.csv | 96,317,570 | 11 | 276,687 | passed |
| awards_items.csv | 57,730,022 | 9 | 276,570 | passed |
| awards_items_additionalClassifications.csv | 57,925,953 | 8 | 276,570 | passed |
| awards_suppliers.csv | 24,693,777 | 5 | 280,144 | passed |
| contracts.csv | 92,253,494 | 12 | 276,687 | passed |
| contracts_items.csv | 59,389,445 | 9 | 276,570 | passed |
| contracts_items_additionalClassifications.csv | 60,415,089 | 8 | 276,570 | passed |
| main.csv | 354,360,888 | 39 | 317,090 | passed |
| parties.csv | 175,857,032 | 20 | 558,182 | passed |
| parties_additionalIdentifiers.csv | 1,422 | 6 | 13 | passed |
| planning_milestones.csv | 25,473,116 | 7 | 317,090 | passed |
| tender_items.csv | 60,700,690 | 8 | 316,952 | passed |
| tender_items_additionalClassifications.csv | 60,243,152 | 7 | 316,952 | passed |
| tender_milestones.csv | 24,838,936 | 7 | 317,090 | passed |

Total new input size: **1,150,200,586 bytes**. Counts refer to CSV records, including correctly quoted line breaks, rather than physical text lines. All files passed strict parsing with no ignored errors. Main, contracts and contract-items counts were also checked independently with Python's streaming CSV reader.

File SHA-256 fingerprints, complete header lists, retained-column lists and per-column null counts are recorded in `data/processed/ocds_2022_feasibility/inventory.json`. Every new file's final size and modification time matched its scan-start values. Successful parsing does not prove that a complete source-year export was downloaded. No archive manifest or original download query was supplied; source-wide completeness has not been independently established.

All **317,090** main records have `plataforma=SECOPI`, `tag=compiled`, `language=es` and `correcto=1`. The last flag is a source value, not a validation result. Main dates run from **2022-01-01 to 2022-04-20**, with months January–April only. This is not a full January–December 2022 dataset. All main URIs point to SECOP I detail pages at `www.contratos.gov.co/consultas/detalleProceso.do`.

The [OCP Colombia registry](https://data.open-contracting.org/en/publication/61) describes an archived publication ending in April 2022 and represents processes as compiled releases. That is consistent with this local subset. The registry's general description covers several procurement platforms; it does not establish that this particular 2022 CSV contains SECOP II. The exact local archive provenance has not been authenticated against a download manifest.

## 2. Tender, award and contract items are different stages

The [OCDS schema](https://standard.open-contracting.org/latest/en/schema/reference/) distinguishes items being procured, items awarded and items contracted. A contract links to an award through `awardID`. An item ID is local to its item array. These definitions do not make corresponding rows interchangeable.

| Stage/file | Rows | Parents with items | Item description equals classification description | Item ID equals classification ID |
|---|---|---|---|---|
| tender_items.csv | 316,952 | 316,951 | 316,952 | 316,952 |
| awards_items.csv | 276,570 | 276,570 | 276,570 | 276,570 |
| contracts_items.csv | 276,570 | 276,570 | 276,570 | 276,570 |

The `contracts_items.csv` table exists in the contractual stage, but its name alone does not establish a measurable delivery commitment:

- All **276,570** contract item rows have a six-digit `UNSPSC` classification code as their item ID, and their description is exactly the classification description.
- Those rows use only **1,785 distinct item IDs** across 276,570 parent contracts. Each such contract has exactly one item row. The same classification is reused across agreements; it is not a globally unique product or delivery-line identifier.
- Every contract item has matching item ID, description and classification content in both the award and tender tables of the same process. That is **276,570/276,570** in each comparison. This shows duplicated category content across stages, not three independent confirmations of a specific contractual item.
- No `quantity`, `unit`, per-item delivery deadline or delivery-schedule column exists in any of these three item tables. Their additional-classification tables add classifications, not quantities or units.
- Contract purpose/title text is present, but it is not automatically a verified item schedule. A conservative numeric-plus-unit keyword screen finds **663 contract text candidates**, and a broad purchase/delivery keyword screen finds 33,980. These are unreviewed text matches, not goods eligibility counts or extracted obligations. They do not overcome the agreement/receipt mismatch.

There are **276,687 contracts**, of which 276,570 have one contract item and **117 have no contract item row**. Neither total is a usable-agreement count. Goods-only scope was not inflated using service records. Even retaining every OCDS contract, before any goods filter, produces no verified agreement join to the available execution source.

### Verified local parent relationships

The export uses `_link` foreign keys; use the actual headers rather than assuming another export's flattened naming convention. Parent `_link` values are unique and nonmissing in the six main/core tables. Checks found:

| Child | Parent key | Matching parent rows | Child rows |
|---|---|---|---|
| contracts | contracts._link_main → main._link | 276,687 | 276,687 |
| awards | awards._link_main → main._link | 276,687 | 276,687 |
| contracts_items | contracts_items._link_contracts → contracts._link | 276,570 | 276,570 |
| awards_items | awards_items._link_awards → awards._link | 276,570 | 276,570 |
| tender_items | tender_items._link_main → main._link | 316,952 | 316,952 |
| contracts_items_additionalClassifications | _link_contracts_items → contracts_items._link | 276,570 | 276,570 |

All 276,570 contract-item main links agree with their parent's main link. All 276,687 contracts have an awardID matching an award within the same main process. Contract ID equals award ID in this export for all contracts, but not the release ID or tender ID. These internal links validate the local hierarchy, not cross-platform agreement identity.

## 3. Mapping to the entire SECOP II execution source

All OCDS contract IDs and award IDs are digit-only strings. No CO1 identifier is embedded in the tested main release ID, OCID or tender ID fields. The available SECOP II execution export uses its own contract namespace, including `CO1.PCCNTR...`. Local `_link` values are table-export join keys, not external agreement IDs.

Exact overlap was checked against **all** available execution records, not only the previous 15 field-screen agreements or the 108 goods candidates. The earlier minimized execution table was searched in full, then independently checked with a fresh strict scan of the raw `execution.csv`. The raw file's SHA-256 matches the previous audit fingerprint.

| Fresh raw execution scan | Count |
|---|---|
| execution_rows | 7,778,580 |
| agreement_ids | 673,510 |
| receipt_rows | 4,146,493 |
| receipt_agreements | 32,689 |
| any_ocds_identifier_matching_rows | 0 |
| contract_matched_receipt_rows | 0 |

| Exact OCDS field tested | OCDS records tested | Matching OCDS records | Matching agreement IDs |
|---|---|---|---|
| contracts.id | 276,687 | 0 | 0 |
| contracts.awardID | 276,687 | 0 | 0 |

The raw scan additionally tested the union of `contracts.id`, `contracts.awardID`, `main.id`, `main.ocid` and `main.tender_id`; none exactly matched an execution agreement ID. Contract IDs also have zero exact matches in the existing SECOP II contracts subset. Contract items linked through their verified parent contracts therefore have zero agreement matches to execution.

**No verified crosswalk exists in these supplied files.** Adding `CO1.PCCNTR.` to SECOP I numeric IDs, stripping OCID prefixes, matching descriptions or joining globally on UNSPSC codes would invent agreement identity. Equal numeric suffixes or descriptions across different platforms are not sufficient evidence. A legitimate cross-platform relationship would require an authoritative explicit identifier mapping and source review; none was found here.

Semi-joins/EXISTS tested membership without expanding receipt rows into many-to-many combinations. No contract×item×amendment join was used to manufacture a larger evidence set. Item-level linkage and description/quantity/unit consistency cannot be verified after the agreement-level gate returns zero.

## 4. Required contractual fields, dates and source independence

This file set is separately published procurement information, but “separate dataset,” “contract-stage row” and “original contractual requirement” are different claims. The first two are observable here; the last has not been established. The records concern different platform agreements and lack measurable structured requirements.

| Needed field | Local availability | What can safely be concluded |
|---|---|---|
| Agreement identifier | contracts.id; main.ocid; verified local links | SECOP I identity only; no mapping to available SECOP II receipts |
| Contracted item description | 276,570 descriptions, all equal classification descriptions | Category text is present; independently verified delivery-line text is not established |
| Required quantity | No item quantity column | Unknown. Contract value, classification digits and execution awarded quantity cannot substitute |
| Unit of measurement | No item unit column | Unknown. UNSPSC is a classification, not a unit |
| Item delivery deadline | No item deadline/schedule field | Unknown. General periods or tender milestones cannot be assigned to each item |
| Contract period | Start and duration mostly present; 8,518 end dates present | Agreement period only, not independently verified item due date |
| Supplier and buyer | Party/award supplier tables and references exist | No independent receipt-party match; unnecessary names/IDs/contacts were excluded from retained tables |
| Original contractual documents | No document metadata table/field in this local set; main.uri is a dossier URL | A portal locator is available, not a reviewed original clause, annex or item schedule |
| Amendment approval/effective scope | No amendment table or fields in this local set | No authoritative item revision, extension, suspension or restart can be applied |
| Original/revision history and known-at time | All main rows compiled; dates/update fields exist | No original-versus-amended field history; publication/availability of each requirement is unverified |

Dates deserve particular care:

- `dateSigned` and contract starts are populated and parse as timestamps, but signed dates range from **2008-06-06 to 2094-03-30**. One signed date is beyond the audit day; 22,077 signed dates fall after the corresponding main date. These are review flags, not corrected dates or proof of invalid contracts.
- `period_endDate` is absent in **268,169/276,687 contracts**. Of 8,518 populated end dates, **158 precede the recorded start date**. Duration is not an item deadline. No end date was invented by adding a duration with unverified calendar semantics.
- Both planning and tender milestone tables label all rows `preProcurement` / `scheduled`; **210,935/317,090 dueDate values are missing** in each. Their titles have zero delivery/receipt-keyword hits in the local screen. They cannot be repurposed as contract-item delivery milestones.
- `fecha_$date` and `fechaActualizacion_$date` are 13-digit numbers, not ISO date strings. Under a separately labelled epoch-millisecond interpretation, the former is on the same day as main.date for every process; update times run 2022-01-26 to 2022-04-21 and are after main.date for all rows. This is consistent with later updates, but does not identify which contractual field changed or when a given requirement was public.

The [OCDS releases/records guidance](https://standard.open-contracting.org/latest/en/primer/releases_and_records/) explains that a compiled release holds the latest merged values, while releases/versioned data provide history. The [amendment guidance](https://standard.open-contracting.org/latest/en/guidance/map/amendments/) demonstrates that compiled items can include additions from later amendments. Consequently, signing date or main.date does not prove the item content is the original signed requirement. No latest snapshot was used as a historical original obligation in this audit.

## 5. Duplicates, receipts, cancellations and amendments

The six core OCDS tables—main, contracts, awards and the three item-stage tables—have **zero exact repeats across their retained research columns**. That does not make repeated category content across stages independent evidence or establish that versions are complete. `main.ocid` is unique across all 317,090 main records, so this set has no multiple-release sequence per OCID. Remaining personal-information tables were minimized; no full original-party-row duplication claim is made.

The full execution file is unchanged from the previous fingerprinted audit. Its earlier full-receipt results remain relevant: **457 excess full-field repeats**, and **1,935,056 excess repetitions when creation time is excluded**. These are repetition measures, not distinct physical-event counts. Received quantity is described by the official execution dictionary as received to date; the last-deliverable dates and record creation date do not establish immutable delivery identity or publication chronology. See [the official execution metadata](https://www.datos.gov.co/api/views/mfmm-jqmq.json) and the previous report.

There are **zero matched OCDS receipt records** to deduplicate, cancel, aggregate or label in this combination. No receipt quantities were summed. Absence of a matching source record is not proof of nondelivery.

The existing SECOP II modification and addition exports remain incomplete, with **139,655** shared amendment identifiers plus agreement IDs in their readable portions. They must not be counted twice. The new local OCDS set provides no amendment history that resolves approval, cancellation, effective date or affected-item scope for the SECOP II cohort. “No amendments file here” does not mean the agreements had no amendments. Original obligations cannot be reverse-engineered by subtracting unverified changes from a compiled snapshot.

## 6. Real cases and the 100-agreement gate

**Matched obligation-to-evidence cases reconstructed: 0.** Ten real matched cases cannot be reconstructed from a zero-agreement overlap, and creating them by guessing identities, quantities or deadlines would be fabrication.

For audit transparency, the following are ten real **unmatched diagnostic records**, selected deterministically by source record. They demonstrate the presence and limitations of the contractual item table. They are **not** ten successful research cases, not gold annotations and not usable agreements. Descriptions stay local; their fingerprints are saved for traceability. Every record below lacks a structured item quantity, unit and item delivery deadline and has zero matched receipt records.

| Public SECOP I contract ID | Contract CSV record | Contract item CSV record | Item ID = UNSPSC code | Matched receipts | Independent obligation verified |
|---|---|---|---|---|---|
| 11981046 | 1 | 1 | 721015 | 0 | no |
| 12040948 | 2 | 2 | 721015 | 0 | no |
| 11917313 | 3 | 3 | 901017 | 0 | no |
| 11832791 | 4 | 4 | 781118 | 0 | no |
| 12002318 | 5 | 5 | 781118 | 0 | no |
| 11958114 | 6 | 6 | 301216 | 0 | no |
| 11903170 | 7 | 7 | 721411 | 0 | no |
| 11922332 | 8 | 8 | 921215 | 0 | no |
| 11842789 | 9 | 9 | 901016 | 0 | no |
| 11890661 | 10 | 10 | 851517 | 0 | no |

Each diagnostic's OCID, main record, original source URI, description fingerprint, signing/period dates and explicit missing fields are saved in `unmatched_diagnostics.json`. No contract end date is presented as an item due date. Obligation status is **not assessable**, not satisfied, overdue, unrelated or failed delivery.

For this dataset combination, the evidence chain stops at the first cross-source gate:

| Gate | Count / result |
|---|---|
| Local OCDS contracts | 276,687 |
| Contracts with classification-style items | 276,570 |
| Verified agreements matched to the full SECOP II execution file | 0 |
| Agreements with matched contract items and actual receipt records | 0 |
| Independently verified measurable obligations with compatible quantities/units/deadlines | 0 |
| Fully validated agreement cases | 0 |
| Manually reviewed relation labels | 0 |
| At least 100 independently verifiable agreements demonstrated | No |

No agreement was rejected because a receipt was missing from a complete physical-delivery ledger: no such ledger is established. The zero is a verified cross-source matching result and a current validation count, not a claim that no goods were delivered or that no usable Colombian cases exist.

## 7. Six alignment signals and five relation classes

The assessment below applies to the combined sources, not to whether a model library can technically run.

| Signal | What OCDS adds | Combined feasibility |
|---|---|---|
| Semantic similarity | Contract purpose and classification descriptions | Broad text exists, but no verified same-agreement item–receipt pairs. Category similarity cannot establish identity. |
| Temporal alignment | Signed date, general period, pre-procurement milestones and compiled/update timestamps | No item delivery deadline or original revision/known-at chain. Cross-source timing consistency is unassessable. |
| Supplier/party alignment | Buyer/party/award supplier structure | Separate SECOP I agreements; no receipt-party cross-check. No personal identifiers were exposed or used to guess matches. |
| Event type | Tender/award/contract-stage objects and compiled tag | Stages are distinguishable, but a contract stage is not a receipt, delay notice or approved modification event. |
| Quantity alignment | No structured item quantity or unit in this set | Not supported for independent requirements. Execution quantities cannot fill both sides of the comparison. |
| Amendment context | No amendment table or revision history in these files | Not supported for applicable approved changes. Prior SECOP II history/scope problems remain. |

| Proposed relation | New verified gold examples | Why this set does not establish the relation |
|---|---|---|
| satisfies | 0 | No matched original requirement and distinct accepted receipt; equal category text or contract value is insufficient. |
| partially_satisfies | 0 | No independent required quantity/unit paired to a valid receipt contribution. |
| modifies | 0 | No verified approved amendment affecting a matched original obligation. |
| threatens | 0 | No matched documented delay/risk notice; future signed dates and missing records are not threat labels. |
| unrelated | 0 | Wrong-platform pairs are unresolved/out of scope, not manually reviewed hard negatives from the same agreement. |

Potential class counts cannot be estimated from the number of classification rows or all possible cross-products. Event relations remain separate from cumulative obligation status. No automatic quantity-based labels, synthetic classes, train/validation/test split, model features or performance metrics were produced. The previous class-coverage limitation—52 positive below-awarded screen rows concentrated in one agreement—remains unchanged; these new SECOP I rows do not increase independent class support.

## 8. Comparison with the previous feasibility result

| Question | Previous SECOP II investigation | After adding this OCDS 2022 set |
|---|---|---|
| Agreement coverage searched | All 7,778,580 execution rows, with 108 goods/receipt candidates | Same full source independently rescanned; 276,687 OCDS contracts add 0 verified matches |
| Contract-stage item table | No verified independent item-requirement table | 276,570 contract-stage rows exist, but are classification-only and concern SECOP I |
| Original required quantities and units | Not independently verified | Still not verified for a matched agreement; structured fields absent here |
| Item delivery deadlines | Execution plan dates are not independently verified item deadlines | Still missing; general contract periods and tender milestones do not resolve them |
| Original-versus-amended version | Unresolved | Still unresolved; all new main records are compiled and no amendment history is supplied |
| Receipt validity and cumulative semantics | Repeated totals, missing descriptions/dates, cancellations and identity uncertainty | Unchanged. No newly matched receipt cohort exists |
| Existing candidate counts | 108 goods/receipt agreements; 15 stronger field-screen candidates | Still 108 / 15; not replaced, inflated or independently validated by OCDS |
| Fully validated agreements / obligations | 0 / 0 demonstrated | 0 / 0 demonstrated |
| Gold relation labels / model training | 0 / not started | 0 / not started |
| 100 usable agreements target | Not met | Not met |
| Verdict scope | CONDITIONAL PASS for further targeted evidence recovery | FAIL for this specific proposed OCDS + execution pairing; previous recovery path remains open |

## 9. Recommended next steps

1. **Do not train on this combination.** Retain it as documented negative feasibility evidence. Correct data acquisition is the next task, not model tuning or UI work.
2. Start from **known receipt-bearing SECOP II agreement IDs**, not unrelated OCDS records or only the previous 15 candidates. The execution export contains 32,689 receipt-bearing agreement IDs, although not all are goods or independently usable. Retrieve a bounded necessary-fields contract cohort and verify goods/supply scope.
3. Before another bulk download, inspect a few genuine **SECOP II** source examples. Confirm actual `CO1.PCCNTR...` contract identity, original contractual items, quantity, unit, item deadline, document references and release/version history. An “OCDS” filename or contract-item table is not enough.
4. Obtain the original authoritative electronic item/price list, signed technical annex or delivery schedule for selected SECOP II agreements. PDFs are needed only if they hold the necessary original evidence; a versioned authoritative electronic schedule can also qualify. Record exact item/clause/page/version and availability provenance. Review acceptance documents where execution exports cannot establish a distinct event.
5. Resolve one complete real case, then a diverse 10–20-agreement exercise before scaling toward 100. Recover only the selected agreements' complete amendment/addition histories, reconcile event identity and verify item scope, approval/cancellation and effective time. Preserve all raw sources separately.
6. Do not download the whole OCDS archive or simply more years of this same source expecting the platform or missing fields to change. A small source JSON sample could test whether a CSV conversion omitted fields, but it must first be the correct SECOP II agreement. This audit did not fetch additional raw procurement records.
7. Keep historical reconstruction conditional on immutable releases or equivalent dated source evidence. If only latest snapshots can be obtained, discuss a transparently narrower current-snapshot study with the supervisor rather than using future values as originals. Confirm ethics acceptance and official IPD requirements before subsequent work requiring them.

**Final verdict: FAIL for the available OCDS 2022 and SECOP II execution pairing.** It cannot currently produce 10 matched cases or demonstrate 100 independently verifiable agreements. Targeted SECOP II original-source recovery remains the justified next route; the result does not justify abandoning the broader alignment-and-monitoring research.

## 10. Reproduction, safeguards and evidence

All raw datasets remained read only. No raw rows, personal identifiers, names, addresses, bank details or contact information were sent to external AI services. Research free text remains local in ignored derived storage. Only aggregate counts, public procurement identifiers and sanitized diagnostics appear in this report. Party tables were projected to local links/roles or schemes; unnecessary identifying fields were not retained.

The original 14 CSVs were SHA-256 fingerprinted and checked for final size/mtime consistency. The raw execution file was freshly fingerprinted and rescanned in full; its hash matches the previous audit. Existing SECOP II source size/mtime values also match that audit. A complete before/after hash comparison of all raw files was not performed. Three new core CSVs additionally passed independent streaming record/width checks. No original file was modified, renamed, moved, overwritten, deleted or uploaded.

Use the existing DuckDB environment and pinned `requirements-audit.txt`. No model libraries or weights were installed. Commands, run sequentially from the repository root:

```bash
export DEALPROOF_OCDS_DIR='/home/prabath/Downloads/colombia_api_2022.csv/2022'
export DEALPROOF_DATA_DIR='/media/prabath/E67819907819609B/uni/5th year/FYP/datasets'
.venv/bin/python scripts/audit_ocds_2022.py
.venv/bin/python scripts/profile_ocds_2022.py
.venv/bin/python scripts/verify_ocds_2022.py
.venv/bin/python scripts/extend_ocds_2022.py
.venv/bin/python scripts/ocds_2022_diagnostics.py
.venv/bin/python scripts/render_ocds_2022_report.py
.venv/bin/python scripts/check_ocds_2022_report.py
```

The profile step attaches the previous minimized SECOP II audit database read only. The verification step validates it against the full raw execution source and current source stat checks; it does not rely only on the previous selected cases. Derived audit runs replace only their own outputs under `data/processed/ocds_2022_feasibility/`; preserve a dated copy there if retaining multiple runs. Git status still reports that this workspace is not a Git repository; no commit was possible.

Local evidence:

- `inventory.json`: all 14 filenames, exact bytes, headers, counts, null counts, projections, strict parse results, hashes and stat checks.
- `ocds.duckdb`: minimized local tables. Free text requires local research-data safeguards.
- `profiles.json`: exact SQL and aggregate stage/parent-key, item-content, date, duplicate, platform, identifier and full execution-overlap checks.
- `verification.json`: fresh raw execution scope and zero overlaps, fingerprint comparison, final source stats and independent streaming counts.
- `extended_profiles.json`, `temporal_flags.json`: classification reuse, missing schema fields, text-screen counts, date formats and chronology review flags.
- `unmatched_diagnostics.json`: ten real, explicitly unsuccessful diagnostic records, not obligation–evidence cases.
- `final_verification.json`: independent consistency checks and direct source-record verification for those diagnostics, generated after rendering.
- `run_manifest.json`: final script/report fingerprints and verified run details.

Public references are cited beside the claims they support. Registry/source guidance explains format and version semantics; local statistics come from the saved reproducible queries. Registry-wide counts were not mistaken for local 2022 counts.

## Appendix: exact inspected CSV headers

Headers below are schema names, not personal data values. Identifying columns may appear in this inventory but were excluded from retained party/main projections.

**awards.csv**

`_link`, `_link_main`, `id`, `date`, `status`, `title`, `description`, `value_amount`, `value_currency`, `contractPeriod_startDate`, `contractPeriod_durationInDays`

**awards_items.csv**

`_link`, `_link_awards`, `_link_main`, `id`, `description`, `classification_id`, `classification_uri`, `classification_scheme`, `classification_description`

**awards_items_additionalClassifications.csv**

`_link`, `_link_awards`, `_link_awards_items`, `_link_main`, `id`, `uri`, `scheme`, `description`

**awards_suppliers.csv**

`_link`, `_link_awards`, `_link_main`, `id`, `name`

**contracts.csv**

`_link`, `_link_main`, `id`, `description`, `title`, `dateSigned`, `awardID`, `value_amount`, `value_currency`, `period_startDate`, `period_durationInDays`, `period_endDate`

**contracts_items.csv**

`_link`, `_link_contracts`, `_link_main`, `id`, `description`, `classification_id`, `classification_uri`, `classification_scheme`, `classification_description`

**contracts_items_additionalClassifications.csv**

`_link`, `_link_contracts`, `_link_contracts_items`, `_link_main`, `id`, `uri`, `scheme`, `description`

**main.csv**

`_link`, `id`, `mes`, `tag`, `uri`, `anio`, `date`, `ocid`, `initiationType`, `plataforma`, `language`, `correcto`, `buyer_id`, `buyer_name`, `fecha_$date`, `tender_id`, `tender_procurementMethodRationale`, `tender_title`, `tender_submissionMethodDetails`, `tender_status`, `tender_coveredBy`, `tender_procurementMethodDetails`, `tender_description`, `tender_procurementMethod`, `tender_submissionMethod`, `tender_value_amount`, `tender_value_currency`, `tender_tenderPeriod_endDate`, `tender_tenderPeriod_startDate`, `tender_procuringEntity_id`, `tender_procuringEntity_name`, `tender_expressionAddress_countryName`, `planning_rationale`, `planning_budget_amount_currency`, `fechaActualizacion_$date`, `tender_awardPeriod_endDate`, `planning_budget_projectID`, `tender_awardAddress_streetAddress`, `tender_enquiryPeriod_endDate`

**parties.csv**

`_link`, `_link_main`, `id`, `name`, `roles`, `address_region`, `address_locality`, `address_countryName`, `details_level`, `details_order`, `identifier_id`, `identifier_scheme`, `identifier_legalName`, `contactPoint_name`, `contactPoint_email`, `contactPoint_telephone`, `address_streetAddress`, `additionalContactPoint_identifier_id`, `additionalContactPoint_identifier_scheme`, `additionalContactPoint_identifier_legalName`

**parties_additionalIdentifiers.csv**

`_link`, `_link_parties`, `_link_main`, `id`, `scheme`, `legalName`

**planning_milestones.csv**

`_link`, `_link_main`, `id`, `type`, `title`, `status`, `dueDate`

**tender_items.csv**

`_link`, `_link_main`, `id`, `description`, `classification_id`, `classification_uri`, `classification_scheme`, `classification_description`

**tender_items_additionalClassifications.csv**

`_link`, `_link_tender_items`, `_link_main`, `id`, `uri`, `scheme`, `description`

**tender_milestones.csv**

`_link`, `_link_main`, `id`, `type`, `title`, `status`, `dueDate`
