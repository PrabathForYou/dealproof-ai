# Dataset specification and feasibility protocol

> Current evidence note (16 December 2026): the full local files have now been audited directly. The current `contracts.csv` differs from the earlier file now named `contractsOld.csv`; the old file was excluded. Initial storage/header observations below are historical context. See [the current feasibility report](DATASET_FEASIBILITY_REPORT.md) for verified counts, integrity failures and unresolved semantics.

## Sources and storage
The user's local downloads are in `/media/prabath/E67819907819609B/uni/5th year/FYP/datasets`. The directory listing and headers were provided by the user; full local files have not been accessed by ChatGPT. The size listing does not prove the exports are complete. Either original `export*.csv` names or renamed names may be present. Never assume a filename means the correct source: inspect header signatures. Official pages are `https://www.datos.gov.co/d/<id>`; inspect official metadata/data dictionary and licences before using or redistributing. Previously suggested full export path was `/api/v3/views/<id>/export.csv`; verify completeness rather than assuming success.

| Dataset | ID | Original / proposed local name | User-reported size | Candidate join |
|---|---|---|---:|---|
| Electronic Contracts | jbjy-vk9h | export.csv / contracts.csv | 150 MB | `ID Contrato` |
| Contract Execution | mfmm-jqmq | export (1).csv / execution.csv | 1.6 GB | `Identificador del Contrato` |
| Contract Modifications | u8cx-r425 | export (2).csv / modifications.csv | 644 MB | `ID Contrato` |
| Contract Additions | cb9c-h8sn | export (3).csv / additions.csv | 460 MB | `ID_Contrato` |
| Procurement Processes | p6dx-8zbt | export (4).csv / processes.csv | 9.8 GB | `ID Contrato` or `ID del Proceso` versus contracts `Proceso de Compra`; verify namespaces |
| Payment Plan | uymx-8p3j | full download cancelled; sample only | N/A | `id_del_contrato` in API sample; verify export schema if needed |

Essential initially: contracts, execution, modifications. Additions and processes are support; do not double-count modifications and additions. Payments optional, never proof of physical receipt. Paraguay DNCP OCDS (https://data.open-contracting.org/en/publication/63) is fallback; do not integrate it until Colombia feasibility is measured. Source adapters translate existing data, not manufacture missing data.

## Confirmed local export headers (user terminal output)
- Contracts: `ID Contrato`, `Proceso de Compra`, `Referencia del Contrato`, `Tipo de Contrato`, `Estado Contrato`, `Objeto del Contrato`, `Descripcion del Proceso`, `Codigo Proveedor`, `Codigo Entidad`, `Fecha de Firma`, `Fecha de Inicio del Contrato`, `Fecha de Fin del Contrato`, `Condiciones de Entrega`, `URLProceso`, `Ultima Actualizacion`.
- Execution: `Identificador del Contrato`, `Tipo de Ejecucion`, `Nombre del Plan`, `Fecha de Entrega Esperada`, `Porcentaje de Avance Esperado`, `Fecha de Entrega Real`, `Porcentaje de avance real`, `Estado del contrato`, `Referencia de articulos`, `Descripción`, `Unidad`, `Cantidad adjudicada`, `Cantidad planeada`, `Cantidad Recibida`, `Cantidad por Recibir`, `Fecha Creacion`.
- Modifications: `ID Contrato`, `Identificador modificacion`, `Fecha de aprobacion`, `Fecha creacion`, `Fecha version`, `Fecha inicio contrato`, `Fecha fin contrato`, `Fecha inicio entrega`, `Fecha fin entrega`, `Descripcion`, `Proposito modificacion`, `Dias extendidos`, `Estado modificacion`, `Numero version`, `Sustituto version`, `Version anterior del contrato`, `Valor Modificacion`.
- Additions: `Identificador`, `ID_Contrato`, `Tipo`, `Descripcion`, `FechaRegistro`.
- Processes: `ID del Proceso`, `ID Contrato`, `Descripción del Procedimiento`, `Tipo de Contrato`, `URLProceso`, `CodigoProveedor`, `Codigo Entidad`, `Fecha Adjudicacion`.

API samples have normalized snake-case fields such as `id_contrato`, `identificadorcontrato`, `tipoejecucion`, `referencia_de_articulos`, `descripci_n`, `unidad`, `cantidad_adjudicada`, `cantidad_planeada`, `cantidadrecibida`, `cantidadporrecibir`, `fechadeentregaesperada`, `fechadeentregareal`, `fechacreacion`, `estado_del_contrato`. Export names and API names are not interchangeable. Confirm exact names, including Unicode, and preserve IDs as strings.

## Common DealProof schema (proposed, not source facts)
Use typed Pydantic models, nullable fields for unavailable facts, source/dataset ID, source locator and raw record fingerprint on every object. Keep original Spanish text; normalization/translation is derived and auditable. Normalize dates/timezones carefully; if timezone unknown, record the uncertainty. Never silently turn nulls into zero. Normalize units only when conversion is verified.

| Entity | Core fields |
|---|---|
| Agreement | agreement_id; process_id; contract_type; supplier_id; buyer_id; title/description; start/end dates; source_ref; source_url |
| Obligation | obligation_id; agreement_id; item_id or verified item identity; obligation_text; item_description; required_quantity; unit; delivery_deadline; conditions; source_ref; known_at; revision_id |
| Evidence | evidence_id; agreement_id; item_id if available; original description; event_type; received_quantity if receipt; unit; planned_quantity if applicable; expected/actual date; recorded_at/available_at; status; source_ref; snapshot/event identity; evidence validity |
| Amendment | amendment_id; agreement_id; applicable obligation(s) if verified; description; type; old/new quantity or date if known; effective_at; available_at; approval_status; version; source_ref |
| Candidate/label | agreement_id; obligation_id; evidence_id; time_T; six feature groups; relation; annotation status; rationale; annotator/reviewer pseudonym; guideline version |
| State | obligation_id; as_of; effective quantity/deadline; verified accepted quantity; status; uncertainty/reasons; evidence/obligation/amendment refs; rule version |

An obligation may be derived from an authoritative original contractual line item or clause. Do not assume execution's awarded quantity is the original independent agreement requirement, especially if it is a later snapshot or reflects an amendment. Verify its source, effective time and independent obligation identity. `URLProceso` locates the procurement process, not necessarily the full agreement. Retrieve relevant original contract clauses, goods/services schedules, technical annexes or receipt/acceptance documents when structured fields are insufficient. Record actual source locators. Don't retrieve millions of attachments indiscriminately.

## Feasibility validation sequence
1. Read all header signatures, file sizes, CSV row counts, null counts, parse errors and malformed rows. Compare with official snapshot counts when accessible; record download time, source publication/update time, exact query and file hash. A successful parse alone does not prove completeness. Small contracts export is a concern, not proof of truncation.
2. Inspect unique contract and process IDs. Preserve string IDs and count duplicate keys. Verify matching overlap and cardinality without a huge many-to-many join. Use separate tables and semi-joins. Avoid assuming process IDs are contract IDs.
3. Verify actual contract types; sample values `Suministros` and `Compraventa`. Check other spelling/case values. Filter measurable goods/supply cases; don't use general service contracts just to increase volume.
4. Start with `Recepción de artículos` receipt records; `Porcentaje` records may be financial/progress snapshots, not item receipts. Join matching agreements by verified IDs. Count nonmissing item descriptions/refs, awarded/planned/received values, compatible units, dates, status and source references. Assess item identity independently from the contract join. Distinguish absence, zero, unknown and cancelled rows. Validate receipt record availability time; `Fecha Creacion` may be capture time, not reliable publication time. Test semantics with docs and examples.
5. Identify duplicates and revisions. Exact repeated content except timestamps may indicate snapshots or duplicate events. Do not sum until event identity, incremental vs cumulative values, cancellations and version ordering are understood. Keep raw rows and a deduplication rationale. Use documented IDs where available, otherwise stable fingerprints with caveats. Never discard a legitimate separate receipt only because quantities match.
6. Inspect published/approved amendments and exact applicability. Compare identifiers with additions; approval/creation/effective times differ. Do not use contract end date or `Dias extendidos` to automatically shift every item deadline. No amendment relation if scope/approval is unverified.
7. Report actual counts and a small redacted evidence table. For each usable case: contract and item IDs, independent obligation source, quantity/unit/deadline, matching confirmed delivery records, actual/available dates, amendment applicability, source trace and reason for inclusion. Count rejected cases by reason. Record what remains unknown.
8. Pilot 100–200 agreements and 100–200 initial annotated pairs (proposal targets, not final sample requirements); aim for at least 100 usable cases before scaling, unless a smaller transparent study is agreed. Need diverse contracts/classes and independent examples; five contracts alone are insufficient for reliable five-class generalization. If fails, narrow task/taxonomy or use Paraguay after supervisor discussion. Do not use synthetic rows as empirical evidence.

## Annotation guideline (initial; finalize before modelling)
Annotation unit: one candidate obligation–evidence pair with a specific revision and evidence availability time. Read the sources and relevant prior context. Label only supported relationships and record rationale. Candidate classes:
- `satisfies`: accepted receipt/evidence independently fulfils the effective obligation; cumulative status is separate under the proposed event-level rule.
- `partially_satisfies`: accepted receipt contributes less than full effective requirement (same item and compatible unit), including a final installment that contributes only part but completes cumulative state.
- `modifies`: authoritative approved change explicitly affects that obligation, not merely a contract-wide event whose applicability is unknown.
- `threatens`: real documented relevant delay/risk notice; not a predicted future failure.
- `unrelated`: evidence actually concerns a different item/obligation. Not a synonym for missing information.
Ambiguous, missing, invalid, contradictory or cancelled evidence: record as unresolved/excluded or separate review status, not force one of five labels. Decide whether an event may have multiple effects, and use consistent adjudication; for single-label experiments, document tie-break rules or exclude ambiguous pairs. Do not label from model predictions or quantity thresholds alone; use independently reviewed sources and document uncertainty. Seek second review where practical/approved, document disagreement and resolution. Include realistic hard negatives from same agreement. Avoid generating all positives directly from an item ID join and claiming an ML achievement; compare exact-match and rule baselines.

## Data protection
Raw data may include personal IDs, bank account numbers, home addresses and names. Never print them in prompts, logs, reports, screenshots or tests. Select only necessary attributes, use stable pseudonymous party IDs if appropriate, store originals securely, check licence, exclude secrets and raw data from Git. No uploading datasets to external services. Verify ethics acceptance before work requiring it.


## Additional OCDS 2022 source — verified negative acquisition result (17 December 2026)

The directory `/home/prabath/Downloads/colombia_api_2022.csv/2022` was audited in full (14 CSVs). All main records identify SECOP I and compiled snapshots; contract items contain classification codes/descriptions without structured quantities, units or item delivery deadlines. A fresh full execution.csv scan found zero exact matches to the tested OCDS contract/award/process/release identifiers. Do not treat these contract-item tables as verified requirements for SECOP II receipts, manufacture prefix-based mappings, or interpret compiled snapshots as original signed requirements. See the separate [OCDS feasibility report](OCDS_DATASET_FEASIBILITY_REPORT.md) and evidence manifest under ignored `data/processed/ocds_2022_feasibility/`. The existing SECOP II original-source and annotation gates remain unmet.
