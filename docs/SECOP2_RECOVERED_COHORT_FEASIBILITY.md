# Field feasibility of the recovered SECOP II cohort

**Verdict. The recovered structured files can screen candidates and support an ingestion demo. They cannot establish fully verified obligation-to-delivery cases on their own.** This audit covers the full recovered cohort. The earlier document access check covered three cases.

## Method

Run `.venv/bin/python scripts/audit_secop2_recovered_cohort.py` from the project root. The audit reads the original execution CSV and the recovered contract and amendment Parquet files. It reproduces the strong screen used in contract recovery. Each included agreement has at least one confirmed item receipt row with a description, unit, populated expected and actual date strings, and positive awarded and received quantities according to the original screening rule. Counts use exact contract IDs. DuckDB limits memory to 1 GiB, parallelism to two threads, and temporary disk use to 8 GiB. Output is under `data/processed/secop2_cohort_feasibility/`.

Date coverage uses month-first AM/PM parsing and a timestamp cast for other supported strings. The item-reference and numeric filters are screening checks. A populated unit may still be an unverified code. The audit measures structured field coverage and does not access external dossiers.

## Results

| Field or evidence | Agreements with coverage | Meaning and limits |
|---|---:|---|
| Agreement ID, process ID, contract reference, buyer and supplier codes | 1,072 / 1,072 | Agreement-level keys are populated. |
| Signing, contract start and end fields, delivery conditions, process link and document type description | 1,072 / 1,072 | Metadata fields are populated. The contract end date does not identify the deadline for each item. |
| Receipt description, unit, positive awarded/received quantities and confirmed status | 1,072 / 1,072 | The screen requires these values. The receipt figures can be cumulative, and the unit code still needs interpretation. |
| Item reference on at least one screened row | 1,072 / 1,072 | 2,102,882 of 2,102,914 rows pass the reference check. Matching to an original contractual item remains unverified. |
| Parseable expected, actual and creation timestamps | 1,072 / 1,072 | All 2,102,914 screened rows parse for each date field. Field names alone do not establish original deadline, physical delivery, or when a record became available. |
| Positive planned quantity on a row that has the other screened fields and item reference | 1,043 / 1,072 | 2,093,000 rows have these fields together. The other 29 agreements lack a positive planned quantity on such a row. |
| Any recovered amendment row | 938 / 1,072 | 134 have no row in this recovery. This does not establish that their original contracts were never amended. |
| At least one published amendment | 862 / 1,072 | 1,506 published rows. Another 307 rows across 226 agreements were cancelled. Scope and effective date at item level still need documentary evidence. |
| Independent original item quantity and deadline, matched to verified acceptance | 0 established by this audit | The structured inputs do not contain the signed schedule and matched acceptance evidence needed to verify this. |
| Verified publication or availability time and distinct immutable receipt-event ID | 0 established by this audit | Creation and source item references are available for screening. Distinct receipt events and what was known by a given time need additional evidence. |

Among the 2,102,914 screened rows, 830,599 were excess repeated-content rows when the creation timestamp alone was excluded. That count does not establish how many separate deliveries occurred. On 1,128,638 screened rows across 708 agreements, the recorded actual timestamp was later than the row creation timestamp. The pattern requires interpreting the two fields before using them as a chronological history. In the broader receipt history for these 1,072 agreements, 77,069 rows across 189 agreements had cancelled status. [Earlier execution field analysis](DATASET_FEASIBILITY_REPORT.md)

## Decision

The cohort has broad metadata coverage for prioritizing acquisition. Original signed item schedules, buyer acceptance evidence and amendment applicability remain the deciding evidence for the full study. The previous rebuild traced three dossiers. Their public portal links returned HTTP 403 and exact-ID calls to the official OCDS API timed out. The full-cohort field counts do not show whether the other dossiers have public attachments. [Document access check](SECOP2_PILOT_REBUILD_REPORT.md)
