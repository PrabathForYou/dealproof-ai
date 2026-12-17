# Paraguay DNCP document feasibility pilot

Date: 17 December 2026. Project: DealProof AI. Scope: measurable goods delivery obligations and their own execution evidence. No model training or application development was performed.

## Verdict and decision

**CONDITIONAL PASS — promising source, further validation necessary. The target of 100 fully verifiable agreements has NOT passed.**

Actual downloaded document contents, rather than document titles alone, establish that DNCP contains independent contractual item tables and subsequent goods acceptance records. The medicines example also contains distinct partial and final acceptance events. This is a substantial improvement over the supplied Colombia OCDS export.

However, this pilot validates **zero complete agreements** under the strict gate below. Important delivery deadlines depend on purchase-order communication or acknowledgment dates that have not been established from the original orders. Some agreements are open contracts with spending ceilings rather than fixed total item quantities. Other attachments are dispatch notes, invoices or internal stock transfers. Do not describe these 11 selected records as 11 successful research cases, or the source as a ready-made five-class training dataset.

Proceed with a second, targeted document-recovery pilot. Do not download the entire DNCP dataset or train the classifier yet.

## What was investigated

The sample contains procurement 446434 plus ten additional contract records, each from a different procurement ID, covering construction materials, computers, furniture/equipment, stationery, cleaning goods, uniforms, tyres, fuel, food, medicines and agricultural inputs. It is a purposive convenience sample, not a random sample. Results cannot be extrapolated into a national success rate.

The investigation read AGENTS.md, the six project context documents and the previous dataset reports. Collection used official public DNCP pages and document links. PDF text extraction and Spanish Tesseract OCR ran locally, one document/page at a time. Critical example quantities were checked against rendered table crops. This was assistant-assisted document inspection, **not independently human-reviewed gold annotation** or forensic verification of signatures.

The collector bounded acquisition to candidate contracts, amendments and a few receipt bundles. For agreements with many purchase orders it examined the first two and last order indicator pages. There are **119 unexamined order indicator links**: 55 for stationery, 48 for fuel and 16 for agricultural inputs. It downloaded at most four receipt bundles per agreement. Counts of listing rows below are discovery counts only, not counts of deliveries. Listings sometimes repeat the same attachment under an order and under the contract.

The source appendix and generated audit give exact URLs, hashes, sizes and extraction coverage. Raw downloaded files and OCR output are private, ignored research working files under `data/processed/paraguay_dncp_pilot/`. The report excludes personal identifiers, addresses, bank details and signatories. No procurement documents were uploaded to an external AI or cloud OCR service. No existing SECOP or OCDS raw file was changed.

The bounded acquisition contains **39 PDF URLs, 38 distinct PDF contents, 72,834,633 bytes**, and **198 PDF pages**. Text/OCR covers **172 pages**; **37 PDFs** have all pages extracted. The two remaining fuel bundles have only two pages extracted each, leaving 26 pages unexamined. Uniform evidence bundles E1 and E2 are **byte-identical**, verified by content SHA-256, and must not count as two delivery events. Local OCR was Tesseract 5.3.4 with Spanish language data; no cloud OCR was used.

### Success gate

A complete agreement must have at least one independently recorded goods obligation, an identifiable accepted delivery, compatible quantities and units, an independently established deadline including its trigger, actual acceptance/delivery date, contract/order identity, and a checked amendment/version history sufficient for the target time. Unknown fields do not pass. A listed order date is not automatically the date the supplier received it. Missing evidence is not proof of nondelivery.

Five agreements have **20 inspected item–quantity correspondences**: six construction rows, three computer rows, three cleaning rows, four uniform rows and four medicine rows. These are useful candidate links, not 20 fully validated obligations: some have absent receipt units, description/brand conflicts or unresolved deadline triggers. There are **zero gold relation labels**, zero verified delay notices, and zero demonstrated 100-agreement cohort.

## Procurement 446434: actual original requirements and acceptance

The actual filled and signed contract candidate is contract **03/2024**, four scanned pages. Page 2 contains the goods schedule. The actual one-page acceptance document gives procurement 446434 and contract code **MN-30260-24-244562**. Its written date is **5 December 2024**. See sources `446434-C1` and `446434-E1` in the appendix.

| Original item, contract p.2 | Required | Acceptance document p.1 | Accepted | Finding |
|---|---:|---|---:|---|
| Tubos, TUBOTEC | 140 Unidad | Tubes, 6 m, diameter 600 mm, TUBOTEC | 140 Unidad | Quantity/unit match; acceptance is more descriptive |
| Tubos, TUBOTEC | 80 Unidad | Tubes, 6 m, diameter 400 mm, TUBOTEC | 80 Unidad | Quantity/unit match |
| Varillas, HIERROPAR | 150 Unidad | Bars, 12 m, diameter 6 mm, TUBOTEC | 150 Unidad | Quantity/unit match, **brand conflict** |
| Varillas, HIERROPAR | 150 Unidad | Bars, 12 m, diameter 8 mm, TUBOTEC | 150 Unidad | Quantity/unit match, **brand conflict** |
| Piedra triturada 4ta | 75 Tonelada | Same goods description | 75 Tonelada | Quantity/unit match |
| Arena lavada | 75 Tonelada | Same goods description | 75 Tonelada | Quantity/unit match |

The sand requirement is **75**, visually checked. OCR initially read it as 15. Numeric extraction without review would have produced a false discrepancy. The two bar brand conflicts could be errors or substitutions; neither explanation is established. Do not silently declare exact compliance or a breach.

Contract p.3 clause 8 incorporates the PBC delivery plan. The actual [version 1 delivery-plan section](https://www.contrataciones.gov.py/licitaciones/convocatoria/1ef5ef75-65b2-6118-8dd1-f56ecbeb3852/pliego/1/seccion/suministros-requeridos-especificaciones-t%C3%A9cnicas.html) says delivery within **72 hours after the supplier receives the purchase order**, with a specified delivery window. Thus the deadline rule is independently available.

The [order page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef880d3-81e5-6550-8b21-d3abd05a45b4/ordenes-compra.html) lists order **32** and the receipt indicator. **An actual purchase-order PDF was not obtained from the inspected public links.** Its communication/acknowledgment time is unknown. The portal's planned 4 December / actual 5 December dates cannot replace that trigger. This case supports item/quantity alignment, but neither verified lateness nor complete temporal alignment. No relevant executed amendment was established for this agreement in the inspected sources.

## The ten additional agreements

Each source code below points to an actual downloaded document in the appendix. “Not found” means not recovered in this bounded inspection, not absent from every possible public source.

| Procurement / category | Actual content extracted | Evidence and dates | Complete alignment? Missing information |
|---|---|---|---|
| **444322 — computers** | C1 p.2: advanced desktops 10 Unidad; intermediate desktops 40 Unidad; advanced notebooks 10 Unidad. Contract p.17: delivery within 30 calendar days after receipt of the order. | E1 p.1, acceptance 55/2024, refers to PO 201/24 dated 4 Dec 2024; acceptance dated **5 Dec 2024**. Table has HP advanced desktops 10, intermediate desktops 40, notebooks 10. | **Partial.** Original PO/acknowledgment missing; acceptance table lacks an explicit unit column. Intermediate computer type wording differs. E1 p.2 is a separate remittance dated **30 Sep 2025**, quantity 10 Unidad; do not attach it to the 2024 event without resolving its identity. |
| **443814 — furniture and equipment** | C1 p.2: ice-making machine 1 Unidad and vacuum cleaner 1 Unidad; other furniture rows are present in the contract. | No acceptance attachment was found in the two inspected order indicator pages. | **No paired case.** Original items exist, but no inspected physical acceptance content supports an obligation–delivery link. |
| **440896 — stationery** | C1 p.2 identifies an **open contract by amount**. Its item schedule contains unit-price rows; repeated quantity 1 is not a fixed total delivery commitment. | E1/E3 show **6,500 lamination sheets 225×330** and **4,500 sheets 19×22**; remittance explicitly uses Unidad. E2 is an acceptance document; E4 is a further six-page delivery bundle. | **Partial.** Original call-off PO quantities, deadline and event identity need recovery. Three documents describing the same quantities must not be summed as three deliveries. 58 order links exist; only three were inspected. No complete delivery history or total is asserted. |
| **438570 — cleaning goods** | The file selected by its listing as a PO candidate is actually **contract 08/24**, not proof of a purchase order. C1 p.2 includes disposable paper towels 50 Unidad, presentation FARDO, and 5-litre alcohol among many rows. | E1 p.1 reports total delivery: contract dated 29 Jan 2024, PO dated **8 Feb 2024**, actual delivery **13 Feb 2024**. E1 p.11 is an actual acceptance/fiscalisation act: toilet-paper packs **1,000**, paper towels **50**, serviettes **50**, matching C1 p.2. Other pages include invoices and administrative supporting material. | **Partial.** Item-level acceptance quantities are present, but the act does not explicitly repeat the unit/presentation. Invoice quantities were not substituted for acceptance quantities. Original PO contents and incorporated delivery schedule are not established. Do not treat a bundle of tax/compliance documents as delivery events. |
| **448478 — uniforms** | C1 p.2: women's long-sleeved shirts **208 Unidad**, women's trousers **208 Unidad**, men's reflective shirts **36 Unidad**, men's reflective cargo trousers **36 Unidad**. | E1 p.2 acceptance references contract 38/2024; corresponding rows give 208, 208, 36, 36, with remittance date **11 Dec 2024**. Other rows include reflective men's shirts/cargo trousers 625 each. | **Partial.** Receipt quantity columns are present, but no explicit receipt unit column was established. Remittance date is not automatically the acceptance act date. Two acquired bundles repeat the reviewed table; distinct delivery events are not established. C1 p.13 requires **45 calendar days from the day after receipt of the measurement-request note**, in one consignment. That trigger date and full version history remain unresolved. |
| **451197 — tyres** | Two six-page contract scans. C1 p.2: truck tyre 700×15 liso **2 Unidad**, 700×15 semi-pantanera **2 Unidad**. | No receipt attachment was recovered from the inspected contract/order sources. | **No paired case.** Two scans are not two obligations or an amendment. Establish document/version identity and obtain acceptance. |
| **442150 — fuel** | C1 p.2: **open contract by amount**, diesel/nafta unit-price rows with quantity 1. These are not fixed required annual quantities. | E1 p.1 is an **internal remittance to requesting units**, dated **1 Dec 2025**, recording 110 litres for a municipal department. It is not demonstrated supplier-to-buyer acceptance. More bundles remain partly inspected. | **Not a verified delivery pair.** Need supplier acceptance, call-off quantity/unit and deadline. Actual signed amendment A1 increases the ceilings for lots 1 and 2; it does not establish quantities physically delivered. 51 order links, three inspected. |
| **449159 — food** | C1 p.2: soluble coffee 200 g **16 Unidad**, ground coffee 500 g **20 Unidad**, soluble mate cocido **15 Unidad**, mate cocido sachet packs **32 Unidad**. | E1 p.1 is a handwritten **dispatch/remittance note** with the corresponding 16, 20, 15, 32 Unidad. Issuance and transport dates read **20 Dec 2024**. | **Partial.** Matching quantities support a candidate, but issuance/estimated transport end are not independently verified acceptance dates. Original PO, delivery plan and explicit acceptance evidence need recovery. |
| **441376 — medicines** | C1 p.2, contract **08/2024**: amlodipine **6,000 Unidad**, gabapentin **3,000 Unidad**, lacosamide **50,400 Unidad**, methotrexate **1,000 Unidad**. | E1, **ACTA DE RECEPCIÓN PARCIAL**, PO **030/2024**, **31 Oct 2024**: respectively 6,000; 3,000; **22,400**; 1,000 Unidad. E2, **ACTA DE RECEPCIÓN DEFINITIVA**, same PO, **25 Nov 2024**: lacosamide **28,000 Unidad**. Different remittance identifiers corroborate distinct events. | **Strongest partial case.** Lacosamide 22,400 + 28,000 = **50,400**; both individual events are partial against that total, while cumulative quantity is complete after the second. Deadline plan exists, but order dispatch time is missing; cannot calculate lateness. Full amendment history still needs checking. |
| **446987 — fertiliser / agricultural lime** | C1 is **contract MAG 30/2024**, verified visually where OCR read 20/2024. Pp.2–4 describe **open contracts by amount** and unit-price quantities of 1, not total quantities ordered. | E1 p.1: **74,250 Kilogramos** of agricultural lime, act dated **26 Nov 2024**. E4 p.1: **18,850 Kilogramos**, act dated **25 Nov 2024**. E2 uses Unidad / 50 kg bags and includes several fertilisers; the attachment covers more than just lime. | **Partial.** Recover original call-off quantities, units, deadlines, lots and order IDs before linking or summing. Do not use the two receipt quantities to invent the original requirement. Actual 2025 amendment A1 changes lot 1's monetary ceiling; A2, adenda 01/2024, corrects lot 2 lime from Kilogramos to Unidad / 50 kg bag; its applicable date must be resolved. 19 order links, three inspected. |

The ten additional agreements were investigated, but the pilot **did not produce ten fully validated obligation-to-evidence cases**. The table deliberately includes negative and partial cases rather than substituting attractive listing metadata for missing contents.

### Medicines: historical and temporal limits

The actual incorporated PBC delivery plan was read in [version 1](https://www.contrataciones.gov.py/licitaciones/convocatoria/1eef1b80-cf97-6d78-a11e-43aa88788e62/pliego/1/seccion/suministros-requeridos-especificaciones-t%C3%A9cnicas.html) and [version 2](https://www.contrataciones.gov.py/licitaciones/convocatoria/1eef1b80-cf97-6d78-a11e-43aa88788e62/pliego/2/seccion/suministros-requeridos-especificaciones-t%C3%A9cnicas.html). Both say **10 working days after dispatch of the purchase order**. That is not the same trigger as “supplier receipt” in the construction and IT examples. The timetable also mentions August 2024; a planned evidence month is not a substitute for the operative order-triggered deadline. Version selection/incorporation must be checked against award and signing history. Neither receipt establishes when PO 030/2024 was dispatched.

The quantities of the medicines contract are independently recorded in a different source from the receipts. They were not reconstructed by summing delivery outcomes. Conversely, current downloads prove what the sources contain **as retrieved in December 2026**, not that exactly these bytes were publicly available in October 2024. Preserve both document/event dates and first-observed/publication times. A later upload cannot become an input to an earlier historical prediction or alignment decision.

## Field availability and data quality

| Required field | Actual availability in this pilot | Restriction / recovery needed |
|---|---|---|
| Agreement identifier | Contract pages expose distinct contract UUIDs; PDFs contain contract numbers; some receipts carry procurement ID/contract code | Procurement ID is a tender/process identifier and can have several suppliers/contracts; never join all its receipts to every award |
| Original goods description | Present in actual contract schedules across the 11 selected records | Contract text can be generic; expand only with demonstrably incorporated annexes/PBC, preserving the original text |
| Original required quantity/unit | Explicit fixed quantities in construction, computers, equipment, cleaning, uniforms, tyres, food and medicines | Three open contracts—stationery, fuel, agricultural inputs—need call-offs; quantity 1 in a price schedule is not the total obligation |
| Accepted quantity/unit | Explicit together in construction and medicines; quantities in computers/uniforms; dispatch quantities in food | Dispatch/invoice/internal-transfer quantities do not establish supplier acceptance; package vs piece vs kg must be resolved |
| Deadline rule | Actually read for construction, computers, uniforms and medicines | All four depend on missing order or measurement-request communication/receipt triggers; other contracts often incorporate an unread PBC plan |
| Actual acceptance date | Read in construction, computers and both medicines acceptance acts; agricultural acts also dated | Invoice, remittance, creation, printing and upload dates have distinct meanings; uniforms' remittance date does not establish act date |
| Original PO contents/identifier | References to PO 32, 201/24 and 030/2024; cleaning report gives a PO date | **No standalone original PO was verified as such.** One listing-selected PO candidate was actually a contract |
| Supplier and buyer | Official contract context and document headers allow local identity checks | Use stable organisational identifiers locally; omit personal IDs and contacts from research outputs; no process-level cross-supplier joins |
| Amendments | Three executed amendment documents inspected; three modification listing entries across two agreements | Approval, signature, effective date, lot/item scope and earlier history must remain separate |
| Cancellation/voided receipt state | No explicitly cancelled receipt was verified in the inspected contents | This is an unknown, not evidence that DNCP has no cancellations; “finalizada” is not an item-level fulfillment label |
| Provenance | Actual download URL, retrieval time, content hash, local file, PDF page and OCR method retained | A filename or title alone is not evidence of a clause or event |

Critical failures observed: OCR 75→15 and contract 30→20; handwritten food text; differing bar brands; differing computer type names; a later-dated IT attachment; repeated acceptance tables; different document genres in a single evidence bundle; open-contract unit-price quantities; and kg-versus-bag presentations. These are material annotation and engineering requirements, not cosmetic cleanup.

## Amendments and relation-class evidence

The fuel [modification page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef2d86d-589f-6100-8752-dbf125057349/modificaciones-contrato.html) lists published modification 1. Actual A1, **Adenda modificatoria 1/2025**, p.2 clauses 3–4, increases lot 1 (gasoil) by **882,697,914 guaraníes** and lot 2 (nafta) by **80,000,000**, stating that the amount is changed while other clauses remain unchanged. The total equals the listing's 962,697,914. It also contains a validity clause; this was not treated as a newly extended individual delivery deadline. No receipt quantities were recalculated from the increased budget.

The agricultural [modification page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef80e62-9402-68de-a93f-47f85336f290/modificaciones-contrato.html) lists 01/2024 and 02/2025. Actual A1, adenda 2 to contract MAG 30/2024, pp.1–2, states a **600,000,000 guaraníes / 20% increase for lot 1**, with the remaining conditions unchanged. The supporting three-page technical/legal bundle is not itself another amendment. Approval references, upload date and unclear handwritten execution date are not interchangeable. Do not apply a 2025 amendment retrospectively to November 2024 receipts. Actual A2, **Adenda 01/2024**, was also obtained and inspected. Clause 3 rectifies the lot 2 schedules. The original C1 p.4 lime row uses **Kilogramos**, quantity 1, presentation BOLSA; A2 p.2 uses **UNIDAD**, quantity 1, presentation BOLSA, explicitly 50 kg. Both retain unit price 44,750. This is a real item-attribute modification candidate, not a new total required quantity of one bag. Approval is referenced as resolution 1547 of **7 November 2024**; the execution-date handwriting/effective state still needs review. Version choice is essential for November 2024 receipts. No receipt was automatically converted using an amendment not yet shown to apply.

Initial support documents were downloaded before the signed amendment was located. They were not counted as executed changes. A request, opinion, approval resolution, registration and signed adenda can all concern **one amendment**, so document count must not become amendment count.

| Proposed relation | Actual pilot support | Feasibility and limits |
|---|---|---|
| `satisfies` | Same quantities on 20 inspected item correspondences across five agreements; medicine rows 5, 35 and 54 each have one receipt equal to the contractual quantity | Candidate examples only. Review specification/brand/unit/date/amendment criteria before assigning a relation; equal quantity alone is insufficient |
| `partially_satisfies` | **One original medicine obligation, two separate acceptance events**, 22,400 and 28,000 against 50,400 | Strong real candidates. Both event relations can be partial while cumulative quantity becomes complete; do not relabel the second event as full merely because it completes the balance |
| `modifies` | **Three actual executed amendment documents** tied to two original contracts/lots | Two ceiling changes plus **one visually checked lot 2 lime unit correction** (Kilogramos → Unidad / 50 kg bag). This supplies a real item-level modification candidate. Effective date and annotation remain unresolved; gold labels are zero. No item delivery-quantity or deadline change was established |
| `threatens` | **Zero actual delay/shortfall warning notices verified** | Needed class remains unsupported. General penalty clauses, financial fines, a missing receipt or an uncertain due date are not warning notices. Require an attributable notice with event date and affected delivery obligation |
| `unrelated` | Internal fuel distributions and tax/compliance attachments demonstrate real non-delivery document genres | These are candidate exclusions, not automatically gold unrelated pairs. A locally verified pair must show why evidence does not concern the target obligation; avoid random cross-contract negatives that make classification trivial |

A bounded official-site search used the IDs 441376, 446434, 448478 and 446987 with atraso/incumplimiento/mora/prórroga terms. It did not establish an actual delay notice for a sampled agreement. Returned payment-fine pages concerned other supplier contracts under the same medicines procurement ID; they were not attributed to the sampled supplier or used as delivery evidence. One [official payment-page example](https://www.contrataciones.gov.py/pagos-a-proveedores/hXCfVb4CFmgogs1qFIugjtmVaCDHqWjj8xEMKcDB%252BkOZBPT01P%252B0eMkfoB%252Fnm7ok.html) identifies a different contract code. This search is not exhaustive. Suspension/restart events and approved item-specific deadline/quantity changes were **not verified** in the inspected contents.

## Six alignment signals

| Signal | Demonstrated fields | Assessment |
|---|---|---|
| Semantic similarity | Spanish contract and acceptance descriptions; brand, dimensions, formulation and packaging | **Supported for candidates.** Preserve Spanish and distinguish specifications from loose text similarity. The bar-brand and computer-type conflicts need review |
| Temporal alignment | Actual acceptance dates, independent relative deadline clauses and document versions | **Partially supported.** Need original PO dispatch/acknowledgment triggers and working-day calendar. Do not use listed planned date or later upload as contractual due date |
| Supplier / party alignment | Contract UUID/context, contract code, PO references and document organisations | **Supported with local checks.** Process ID alone is unsafe; organisations can have several contracts and orders |
| Event type | Signed contract, partial/final acceptance, remittance, internal transfer, invoice, executed amendment | **Supported.** Listing categories are noisy; classify actual contents and distinguish receipt from financial evidence |
| Quantity alignment | Fixed original quantities, receipt quantities, explicit units and presentation | **Supported for some pairs.** Resolve bags/kg/pieces, substitutions, repeated documents and open-contract call-offs; do not aggregate snapshots or duplicate paperwork |
| Amendment context | Actual adendas, a lot/item unit correction, published modification identities and approval references | **Partially supported.** No verified item-specific deadline change, suspension/restart or complete historical chain yet |

These sources are compatible with the proposed multilingual embedding plus structured-feature approach in principle. They do not yet justify fitting a five-class XGBoost model. Agreement/process-grouped train/test splits, manual adjudication, evidence deduplication and target-time feature construction remain mandatory. In particular, final cumulative totals, future attachments, amendment outcomes, and relation-derived status must not leak into earlier event features.

## Can collection scale to 100 agreements?

**Document discovery/download can be automated for these public pages. Reliable extraction and complete historical case recovery have not been demonstrated at 100-agreement scale.** The bounded collector successfully follows actual document links, including newer `/api/proveedor-adjudicado/.../files/.../download` routes and older encoded `/documentos/download/...` routes. Order indicator pages and amendment document tabs require separate traversal. An API-looking file URL is a public document endpoint, not proof that a structured API contains its item table.

The main cost is not storage. Local OCR and manual verification dominate. Long scanned bundles and server response times caused interrupted local command sessions; page caching allowed resumption. Extraction runtimes include warm-cache reuse and are not a valid throughput benchmark. The acquisition audit reports coverage explicitly; partially extracted bundles are not called fully reviewed. Do not estimate “100 usable agreements” from the 11 selected cases or from the number of published orders.

Recommended targeted pipeline, after this pilot:

1. **Screen a small second cohort, initially 20 contract records**, with actual acceptance attachments and fixed goods quantities. Prefer explicit dated schedules, or accessible original POs with dispatch/acknowledgment. Avoid open monetary contracts until their call-offs can be recovered. This is a collection priority within the existing goods scope, not a scope change.
2. Resolve construction PO 32, IT PO 201/24, medicine PO 030/2024 and the uniform measurement-request acknowledgment first. Obtain the applicable PBC version, receipt of/dispatch of order, earlier amendments and explicit cancellation state. If these cannot be recovered publicly, record the blocker and seek an official targeted source rather than inventing dates.
3. Discover contract UUID → document inventory → PO inventory → indicator inventory → actual attachments; separately traverse modification details and their document tabs. Respect published access conditions, use low-rate requests with caching/backoff, content/byte limits and resumable jobs. No national bulk download is required for this stage.
4. Store immutable bytes by content hash and a separate URL manifest. Retain source identifier, organisational agreement/order IDs, document/version/lot IDs, document/event/effective/publication/first-observed times, page and table-cell coordinates. Preserve both original Spanish and normalized values. Re-fetching changed URLs must create a new version rather than silently replace an old snapshot.
5. Extract embedded text first, then local OCR. Detect document genre before extracting tables. Build a requirements table **only from contract/annex/order sources**, an events table from accepted evidence, and an amendment table with explicit scope. Send ambiguous OCR/units/identities for local human review.
6. Deduplicate bytes and near-identical rescans; group acceptance, remittance and invoice documents into one physical event using order/remittance/date/item evidence. Keep provenance for every supporting document. Do not deduplicate genuinely distinct partial deliveries solely because item/quantity matches.
7. Apply the complete-agreement gate and independently review at least one full obligation history per retained agreement. Report conversion rate, missing-field reasons, extraction time and reviewer time. Only then size further targeted batches to reach **100 actually retained agreements**, with a margin for exclusions. No evidence supports a fixed required download count yet.
8. Deliberately search within eligible histories for partial receipts, genuine warnings and item-scoped amendments. If `threatens` or `modifies` remains scarce, report that as an annotation/training blocker; do not fabricate labels or quietly change the five-class study. Keep all versions of an agreement, and conservatively all contracts of a procurement process, in the same evaluation partition.

The pilot's success is discovery of genuine independent source material and a real multi-event quantity history. It has **not** passed the final feasibility/annotation gate. A PASS requires a verified 100-agreement manifest and enough manually adjudicated examples of all five relations, particularly actual warning notices and item-scoped changes.

## Comparison with previous findings

| Measure | Earlier local SECOP II / Colombia OCDS work | DNCP pilot |
|---|---|---|
| Independent original item quantity/unit source | Not established for the SECOP receipt candidates; supplied OCDS 2022 items were category-only and from SECOP I | Actual filled contract schedules inspected, including quantities and units |
| Connection to physical execution evidence | 108 categorical goods/receipt candidates; 15 stronger field-screen candidates, not independently verified agreements | 11 selected contract records investigated; 20 inspected item–quantity correspondences in five, with material limits |
| New OCDS cross-platform overlap | Zero exact overlap with the full available SECOP II execution dataset | Uses each DNCP agreement's own document dossier; no Colombia crosswalk claimed |
| Genuine longitudinal partial example | Original obligation independence remained unresolved | Medicine obligation 50,400, accepted in 22,400 and 28,000 events from separate dated acts |
| Complete agreements under current strict gate | Zero demonstrated | **Zero demonstrated**; trigger/version gaps remain |
| Decision | Supplied Colombia OCDS pairing failed to solve the source gap | **Conditional pass for targeted further validation**, not PASS for 100 agreements or training |

## Reproducibility and remaining limitations

Scripts: `scripts/dncp_pilot_fetch.py`, `scripts/dncp_collect_pilot.py`, `scripts/dncp_pilot_ocr.py`, `scripts/dncp_pilot_extract_batch.py` and `scripts/dncp_pilot_audit.py`. The acquisition and extraction manifests preserve the distinction between listing-selected candidate role, extracted pages, and specifically reviewed content. The candidate flag in discovery is deliberately not a claim that every page or signature was verified.

The collector is a bounded research utility, not a production crawler. Its URL cache preserves this acquisition but does not establish past public availability. OCR page limits, incomplete long bundles, unexamined order pages, unverified receipt cancellation semantics, absent original orders, missing historical versions and ambiguous attachments remain explicit exclusions. No claims of legal noncompliance, complete amendment history, national representativeness, model accuracy or manually verified gold labels follow from this pilot.

<!-- DNCP_AUDIT_APPENDIX -->

## Acquisition audit and actual source documents

Generated from local manifests by `python3 scripts/dncp_pilot_audit.py`. The hashes below are **content** SHA-256 prefixes; URL-keyed filenames use a different hash. An extraction count means machine-readable/OCR text was produced, not that every field was manually validated.

| Audit measure | Observed value |
|---|---:|
| Selected contract records / distinct procurement IDs | 11 |
| PDF URLs in main 11-case discovery | 32 |
| All downloaded PDF URLs, including amendment/support files | 39 |
| Distinct PDF content hashes | 38 |
| Downloaded PDF bytes | 72,834,633 |
| Recorded public request URLs | 116 |
| PDFs with extraction metadata | 39 |
| PDFs with all pages extracted | 37 |
| Pages in those acquired PDFs | 198 |
| Pages extracted | 172 |
| Unexamined order indicator links | 119 |
| Complete agreements under the strict gate | 0 |
| Manually adjudicated gold labels | 0 |

HTTP status counts: {"200": 116}. Counts cover saved acquisition manifests, not an exhaustive server request log. Interrupted executions and cached reruns are not throughput measurements.

Page extraction methods: {"tesseract_spa_eng": 8, "cached_local_ocr": 50, "embedded_text": 17, "tesseract_spa": 97}.

### 446434 — construction materials

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef880d3-81e5-6550-8b21-d3abd05a45b4.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 446434-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef880d3-81e5-6550-8b21-d3abd05a45b4/files/ee6ffa7c-b233-483b-bfbb-7ce6b15d35af/download) | 4 / 4 | `cd48a766f4a8ae00` |
| 446434-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/YCLaRv7oeyg%253D) | 1 / 1 | `22014026b7565e80` |

### 444322 — IT equipment

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efa11ae-69c6-609c-afed-497f81377ab4.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 444322-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa11ae-69c6-609c-afed-497f81377ab4/files/79ab9763-11e4-458b-9c81-72bd7cc34ca7/download) | 17 / 17 | `35f48cf5fb953a0d` |
| 444322-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/Ze6mV0EIZPs%253D) | 2 / 2 | `197a4ca181b2cfad` |

### 443814 — furniture

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef63a10-35f8-6a4a-8d3c-897f57cf29fd.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 443814-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef63a10-35f8-6a4a-8d3c-897f57cf29fd/files/f5a734fd-bed9-4090-b89c-6a9f2e99742b/download) | 5 / 5 | `f4f37839eb7e353a` |

### 440896 — paper and office supplies

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efa7451-f9be-6d1a-bb87-9551624e98ca.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 440896-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa7451-f9be-6d1a-bb87-9551624e98ca/files/3ddaee3e-e8f6-4d8c-9f9a-7d103c299bc7/download) | 30 / 30 | `3288fe3d62e90ac2` |
| 440896-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/OfarnszV7Po%253D) | 1 / 1 | `982944a40ab829a9` |
| 440896-E2 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/hreA0QoMX64%253D) | 1 / 1 | `e283d0354c5b9e66` |
| 440896-E3 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/bW6FW8Kf%252BE8%253D) | 1 / 1 | `9d8a19e66891158b` |
| 440896-E4 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/WXx2PaWQj4s%253D) | 6 / 6 | `3d3ec56cfd2282ed` |

### 438570 — cleaning supplies

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 438570-C1 | [Contract candidate](https://www.contrataciones.gov.py/documentos/download/contrato/cy12Ci0QpLY%25253D) | 5 / 5 | `e7a4a81e7b0a85a6` |
| 438570-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/WrY7Y2Gs%252B8k%253D) | 13 / 13 | `42d5ba29f80f6ec4` |

### 448478 — uniforms

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef63b94-b331-65a4-9079-21810733299d.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 448478-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef63b94-b331-65a4-9079-21810733299d/files/17f1bef7-8729-4169-9311-a88e3b9153a8/download) | 13 / 13 | `bb8cfd81c4fda15f` |
| 448478-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/SEekxJ6j7Y8%253D) | 2 / 2 | `d4edf22e1b83385d` |
| 448478-E2 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/i%252FaxCCxvxT0%253D) | 2 / 2 | `d4edf22e1b83385d` |

### 451197 — tyres

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef4dbeb-d317-62d8-9d15-3345d4804c2a.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 451197-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef4dbeb-d317-62d8-9d15-3345d4804c2a/files/e13c8a7d-1eb7-4466-8e94-6bd0c67805bb/download) | 6 / 6 | `94f35d52f6d4736b` |
| 451197-C2 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef4dbeb-d317-62d8-9d15-3345d4804c2a/files/33154017-128a-4ade-9c76-12ced7933240/download) | 6 / 6 | `2872882027080530` |

### 442150 — fuel and lubricants

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef2d86d-589f-6100-8752-dbf125057349.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 442150-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef2d86d-589f-6100-8752-dbf125057349/files/9ef4fe39-3c04-4e7d-b876-03f08f0f5448/download) | 4 / 4 | `dcab31ab0f507ac3` |
| 442150-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/OqwlQYkcH3A%253D) | 6 / 6 | `d57397ce13fc1782` |
| 442150-E2 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/FIF5CptQUZs%253D) | 2 / 10 | `641602240b49ab75` |
| 442150-E3 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/tTYIxa5bJ3Y%253D) | 6 / 6 | `adfe97edf9f64d61` |
| 442150-E4 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/4g0UcUMQKcA%253D) | 2 / 20 | `07a695c793957b10` |

### 449159 — food

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efa35bd-493c-62da-9908-25bb04a940d4.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 449159-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa35bd-493c-62da-9908-25bb04a940d4/files/90a6333f-9c3b-4480-baa0-a2ab8f7d1987/download) | 3 / 3 | `d6904922199c8c51` |
| 449159-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/6qPlARjOPJg%253D) | 1 / 1 | `3706a8a4d8039e1f` |

### 441376 — medicines

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef7c6dd-ffdc-65c2-8244-9b8ba77cd7b3.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 441376-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef7c6dd-ffdc-65c2-8244-9b8ba77cd7b3/files/a60be2e7-5ded-451f-87a5-c7795fa8a394/download) | 3 / 3 | `deb6e7b244bb35e3` |
| 441376-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/rayaZ1UvKmk%253D) | 1 / 1 | `89e5c8d199b67d59` |
| 441376-E2 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/QLr4pKH4SRo%253D) | 1 / 1 | `76e9f07f2bea4d6d` |

### 446987 — fertiliser and agricultural lime

[Official contract record](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef80e62-9402-68de-a93f-47f85336f290.html).

| Source code | Actual file link | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| 446987-C1 | [Contract candidate](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef80e62-9402-68de-a93f-47f85336f290/files/0c8f9e36-c01a-4536-a7c0-be8c30c25a71/download) | 7 / 7 | `d8f10a79f9cee777` |
| 446987-E1 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/vB5D5PUIeSs%253D) | 1 / 1 | `f47379b5c0e75933` |
| 446987-E2 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/YpGGp3R4wos%253D) | 1 / 1 | `fa501db4a4304d8f` |
| 446987-E3 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/rrNtFLdAxr4%253D) | 3 / 3 | `c43d3fdbaba5f822` |
| 446987-E4 | [Evidence bundle candidate](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/bYDaGAl%252B5I8%253D) | 1 / 1 | `f6679a1dc9047a14` |

### Supplementary amendment and supporting documents

A1/A2 denote documents whose amendment contents were inspected; S denotes supporting material, not an additional executed amendment. Working date assumptions are explained above.

| Source code | Actual document URL | Extracted pages / total | Content SHA-256 prefix |
|---|---|---:|---|
| S1 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1efeef28-c7cc-6d60-98d3-af4da3d006df/files/177bb90c-cf26-4c27-a6ff-e493f05d984c/download) | 1 / 1 | `a31700ac92af0cf2` |
| S2 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1efeef28-c7cc-6d60-98d3-af4da3d006df/files/ac18492d-c411-420d-a2e9-7fc8fcfca1ab/download) | 1 / 1 | `da584af912f66ba3` |
| S3 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1f0adc67-dc29-6460-937b-f1909cbcdf46/files/9284aae7-588b-4d43-b828-36d2cfec13e6/download) | 3 / 3 | `a2e37b46d3ffa211` |
| 442150-A1 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1efeef28-c7cc-6d60-98d3-af4da3d006df/files/17b2f63e-9b20-47de-ac5e-a834253d3d35/download) | 2 / 2 | `5b8c240fc411060a` |
| 446987-A1 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1f0adc67-dc29-6460-937b-f1909cbcdf46/files/36f75187-e035-47f7-9227-d2c8636eff37/download) | 2 / 2 | `298e6c83eff0aaa3` |
| S6 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1efa1ecd-e658-6c96-a092-bd39ffa30c5f/files/a83c88a2-7b45-45ad-a981-f087f6f3292c/download) | 3 / 3 | `041471e7f6177ce0` |
| 446987-A2 | [Official PDF](https://www.contrataciones.gov.py/api/ampliaciones/1efa1ecd-e658-6c96-a092-bd39ffa30c5f/files/e12b18f1-8873-493f-baf2-99cde48e3378/download) | 3 / 3 | `3a9887dd48c85303` |
