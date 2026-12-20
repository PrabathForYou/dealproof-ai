# DealProof AI quantity-focused dataset feasibility

18 December 2026. Proposed research scope, pending supervisor approval.

## 1. Executive summary

The source review supports a quantity monitoring prototype. It provides **35 item obligations and 36 obligation-to-acceptance links across 14 supplier agreements or call-offs under 13 distinct Paraguayan procurement IDs**. Each retained link pairs an independently recorded signed item schedule or operative order with a buyer acceptance record. Thirteen links have a unit printed on both sides. Nineteen depend on identifiable countable items and four depend on a matching package or equipment set. The latter 23 links should be reported separately in a sensitivity analysis. These are assistant-reviewed feasibility findings. There are **zero independently adjudicated human gold labels**.

The available evidence is strong for matching accepted quantity to an item. All 35 retained obligations reach the reviewed quantity through the inspected evidence. Only one has a verified history of multiple incremental acceptance events. This limits any general claim about partial fulfilment and longitudinal monitoring. One Colombian shelving case independently supports quantity and is recorded separately from the Paraguay counts.

| Decision | Verdict | Evidence and limit |
|---|---|---|
| Dataset collection | **CONDITIONAL PASS** | Source files support 13 procurement groups with quantity links. The receipt-first follow-up found five usable groups out of ten reviewed. Selection favoured audit bundles already located, so that yield cannot be projected nationally. |
| Prototype implementation | **PASS** | A small prototype can show independent obligations, verified acceptance events, cumulative totals, an ambiguous mapping and auditable source pages. The approved research scope and implementation remain separate decisions. |
| Research evaluation | **CONDITIONAL PASS** | A comparative evaluation of candidate retrieval and quantity alignment is feasible if enough new diverse agreements and human labels are collected. The current sample cannot support a reliable supervised XGBoost comparison or broad claims about changes, missed deliveries or deadline accuracy. |

## 2. Original scope and proposed fallback

The original evaluation proposed aligning measurable obligations with longitudinal evidence across quantities, timelines, amendments and delivery risk. The fallback makes **quantity alignment** the primary evaluation. A measurable requirement still needs a verified item, quantity and unit. Execution still needs an attributable buyer acceptance event, a quantity and a record date. Timeline monitoring can use independently verified deadlines, triggers and suitable dated evidence where available. The original late-warning class stays outside the primary evaluation until genuine examples are found.

The research question remains whether explicit item, unit, quantity, party, event and amendment evidence improves alignment and auditability over text similarity. Keeping a separate link for each acceptance event and a deterministic cumulative status preserves the contribution. The recommendation follows the supplied fallback plan, pp. 1–3, and does not approve a scope or architecture change. [Research context](RESEARCH_CONTEXT.md) · [Current architecture](SYSTEM_ARCHITECTURE.md)

## 3. Verified coverage and screening yield

| Stage | Distinct procurement IDs | Accepted procurement IDs | Review outcome |
|---|---:|---:|---|
| Previously flagged quantity cases | 9 | 8 | 25 of the original 31 item correspondences establish a usable quantity link with the stated unit treatment. Six remain unresolved. |
| Expansion within those nine | Included above | Included above | Two brick lines and a second acceptance link for the same medicine obligation add three reviewed links. The latter adds an event, not an obligation. |
| Receipt-first recheck of additional cases | 10 | 5 | Six retained supplier agreements or call-offs. Two vehicle contracts share one process. One furniture framework contains multiple call-off leads. |
| Combined Paraguay | **19** | **13** | **14 retained agreements or call-offs**, **35 obligations**, **36 links**, and **15 distinct buyer acceptance acts** in the retained evidence. |

The nine were drawn from the earlier 31-procurement audit. Eight of nine is a revalidation rate for previously shortlisted cases. Five of ten is the yield of a purposive receipt-first sample. It reuses prior reverse acquisitions and the actual orders and receipt acts reproduced in public buyer audit bundles. Three successful examples depend on MIC audits around the end of 2023. Procurement IDs, suppliers, call-offs, acts and item rows are distinct counting units. For example, the two December vehicle supplier contracts are distinct agreements within one procurement and must stay in one split.

Before loading original commitments, I screened acceptance sources for actual contents, then looked for an order or contract in that same dossier or audit bundle. Some documents had already been downloaded by the targeted and reverse collectors. This audit reused those files and did not fetch a national dataset. One previously cached indicator page with an unconfirmed procurement ID remains outside the ten-ID denominator. One failed receipt retrieval is included among the ten with its procurement ID confirmed. The [previous targeted screen](PARAGUAY_DNCP_TARGETED_COLLECTION_REPORT.md) remains a separate denominator and screened for both a quantity link and a verified deadline. [Original feasibility report](PARAGUAY_DNCP_FEASIBILITY_REPORT.md) · [Extended report](PARAGUAY_DNCP_EXTENDED_FEASIBILITY_REPORT.md)

## 4. Fields, units and evidence boundaries

An obligation passes the quantity check when the item identity and exact agreement or call-off can be matched, the original document is independent of execution, the quantity is finite and stated, and units are either explicit on both sides or supported by a documented interpretation. Countable means the acceptance states a number of the identified individual objects, such as laptops, cars or shirts. For packaging, the receipt or accompanying buyer stock note describes the same bag or equipment-set basis. Preserve the empty printed acceptance unit when the document does not supply a unit. Keep explicitly verified units as the stricter comparison subset. Numeric equality alone does not resolve a brand conflict, a type conflict, or an ambiguous packaging unit.

| Field | Evidence available | Boundary for evaluation |
|---|---|---|
| Agreement and supplier | Contract header, call-off, act, and buyer audit context | IDs can repeat across supplier awards. Capture both process and contract or order identity. For named proprietors the public trade name is sufficient in analysis artefacts. |
| Agreed item and quantity | Signed contract item schedules and operative call-off orders | Preserve original Spanish. Tender estimates, framework ceilings and quantities copied into a receipt cannot establish a specific order obligation. |
| Accepted item, quantity and unit | Buyer acts plus documented count or package interpretation where necessary | Never multiply or divide packaged quantities without an explicit conversion. Preserve the medicine wording `Unidad` and presentation `Blister` separately. |
| Execution event date | Acceptance act date for all retained links | Date of buyer acceptance. In the uniforms case the act separately reports a December remittance. A payment date, a planned date and a physical delivery date have different meanings. |
| Distinct event history | Lacosamide has two acts and separate remittances on the same order | The contract schedule, tax paperwork, invoice, stock entry and final act can all refer to the same accepted quantity. Never add them automatically. |
| Amendments | Executed lot-specific agricultural unit correction, plus two earlier monetary ceiling amendments | No reliable corpus of quantity-changing amendments. The correction is useful to demonstrate explicit scope and unknown effective time. Never apply a contract-wide change by default. |
| Binding delivery deadline | One earlier quantity-and-deadline example established from signature and an incorporated rule | Optional timeline measure. A missing deadline leaves quantity alignment eligible. Compare an acceptance date with a deadline only as acceptance timing unless physical arrival is independently established. |
| Missing or contradictory evidence | Available as actual unresolved dossiers | Unknown or review needed. Missing evidence cannot establish non-fulfilment. |

## 5. Real cases and source evidence

References use the source codes and one-based PDF pages in the source register. A semantically meaningful item may still be a counted unit inferred from the buyer's description. All positive statuses below describe the cited quantities on the reviewed items, with no conclusion about other lines, other orders or overall contract performance.

| Procurement and agreement | Supplier | Independent requirement and reviewed acceptance | Date and evidence notes |
|---|---|---|---|
| **446434 · 03/2024** | Obras y Servicios de Ingeniería SRL | C1 p.2 and E1 p.1 match **140 and 80 TUBOTEC tubes**, **75 t crushed stone** and **75 t washed sand**. | 5 Dec 2024. Two additional 150-unit rebar lines have a HIERROPAR/TUBOTEC conflict and are unresolved. Order 32 is a listing. |
| **444322 · 32/2024** | ITCS SA | C1 p.2 and E1 p.1 match **10 advanced desktops** and **10 advanced notebooks**. | Act 55/2024, 5 Dec 2024. The **40 intermediate PCs** are unresolved because contract and act print different type numbers. A September 2025 remittance in the same bundle is excluded. |
| **438570 · 08/24** | Todo Tech | C1 p.2 specifies **1,000 toilet-paper packs**, **50 paper-towel bales**, **50 packs of serviettes**. E1 p.11 reports the same counts. | 13 Feb 2024. Original package/bale presentation cannot be confirmed in the acceptance table. Three unresolved rows. Invoice in E1 p.5 is supporting paperwork. |
| **448478 · 38/2024** | Indutex SRL | C1 p.2 → E1 p.2 matches **208 women's shirts, 208 women's trousers, 36 reflective men's shirts and 36 reflective men's cargo trousers** for the reviewed group. | Act **20 Feb 2025**, written delivery/remittance date **11 Dec 2024** for these lines. No printed receipt unit, discrete garment count only. E1 and E2 have the same SHA-256 and represent one act. |
| **441376 · 08/2024, PO 030/2024** | Farmacéutica Paraguaya SA | C1 p.2 ↔ E1/E2 p.1 gives **6,000 amlodipine, 3,000 gabapentin, 1,000 methotrexate and 50,400 lacosamide** in the recorded units. | **22,400 lacosamide** on **31 Oct 2024** and **28,000** on **25 Nov 2024**. Distinct remittances support two accepted contributions. The other three products match their required line quantities on the first act. |
| **438811 · 04/2024, 8 Feb call-off** | FM Ferretería | Actual P1 p.1 → E1 p.3 gives **150 and 100 cement bags, 350 hydrated lime bags, 500 common bricks and 1,200 hollow bricks**. | 15 Feb 2024. Bag size is a minimum, so no exact kg conversion. The four bulk material rows need volume-versus-load checks. Later orders are outside this match. |
| **454332 · 49/2024, lot 1** | RYF SA Comercial Industria | C1 p.2 and E1 p.13 match **258 standard desktops, 20 workstations and 34 notebooks** against PO 98. | Final act 29 Apr 2025. Separate dated remittance rows and peripherals do not add new accepted computers. Order date appears in the act. Dispatch trigger remains unknown. |
| **455751 · 15/2024** | Cuttier Technology | C1 p.2 specifies **14 desktops**. Buyer paperwork and stock entry E1 pp.1–2 show **14 systems**, with 14 CPUs and 14 monitors. | 19 Nov 2024. Corroborated set count from one bundle. The component counts are not additive. |
| **461580 · 08/2025** | Inovatio SRL | C1 pp.1–2 ↔ E1 p.1 explicitly match **5 desktops, 2 laptops, 2 tablets and 3 extenders** in Unidad. | 22 Aug 2025. One act. Prior review independently established a signing-based deadline, subject to the reported day-count convention. Acceptance timing is distinguishable from arrival. |
| **437997 · 04/2024, order 238/2024** | ASUCOM SA | MIC-radio pp.9,12–13 ↔ p.6 has **7 portable radios and 7 PTT headsets**. | Signed buyer act **11 Apr 2024**. Later digital record references the same remittance. Order says 60 calendar days from supplier receipt. Issue date alone does not establish that trigger. [MIC audit](https://www.mic.gov.py/wp-content/uploads/2024/07/Informe-D.G.A.I.-N%C2%B0-04.2024.Incorporac-Bienes-Radio.pdf#page=6) |
| **431969 · 16/2023, order 1514/2023** | Technoma SAECA | MIC-server pp.6,13,17 ↔ p.8 matches **1 Nutanix server**. | 29 Dec 2023. Retained the physical server. Other lines concern software licences. |
| **432261 · 10/2023, order 1505/2023** | ITCS SA | MIC-pc pp.8,10 ↔ p.12 gives **10 type 2 intermediate desktops**. | 19 Dec 2023. Order dated 18 Dec, explicit `UN` in source. Acceptance counts discrete desktops. |
| **435541 · 18/2023, order 1513/2023** | Cathay SAE | MIC-electric pp.8,10,15 ↔ p.11 matches **2 electric sedans**. | 22 Dec 2023. Distinct supplier, separate from contract 17/2023. |
| **435541 · 17/2023, order 1512/2023** | DIESA SA | MIC-hybrid pp.12,14 ↔ p.15 show **4 and 1 hybrid SUVs** on two lines. | 22 Dec 2023. Row counts, supplier and order support alignment. Model-level distinction needs confirmation before using this example as a model-identity benchmark. |
| **387663 · framework order 19097** | Mega-Service SRL | MIC-furniture pp.17,19 ↔ p.9 matches **16 mesh-back swivel chairs**. | 5 May 2023. Ordered count checked visually because OCR misread it. Group by framework and report the particular order. |

The **Colombian 104-shelf example** provides a second independent data source for an optional external demonstration. The buyer's certificate is dated 24 September 2019 and the execution CSV records 3 October. This difference remains visible in the data. It neither invalidates the quantity match nor establishes the physical delivery date. [SECOP validation and page references](SECOP2_DOCUMENT_VALIDATION_SPOT_CHECK.md#follow-up-with-the-buyers-payment-bundle)

## 6. Unsuccessful mappings and amendment evidence

- **425331 food.** The inspected acceptance dated 13 May 2024 names PO 9 and lists rice and other goods. The original call-off quantity could not be verified. **383350 food** has a signed food contract and receipt 052/2021 dated 30 March 2021, but the inspected documents did not establish the exact call-off quantities against which that receipt should be compared. Both are execution leads.
- **387663 Amacor.** The buyer act (MIC-amacor p.9) records five chairs. The invoice repeats five on p.27. The operative order was not verified, so neither source supplies an independent original requirement.
- **445485 tracking** uses a goods receipt template for vehicle tracking service. **422763** is a software subscription. Both are outside the physical-goods scope. **432244** remained unresolved after receipt retrieval failed.
- **446987 amendment.** Executed addendum 01/2024 for MAG contract 30/2024 (A2 pp.1–3, correction on p.2) changes the lot 2 agricultural lime unit from kilograms to units presented as a 50 kg bag. The report preserves this as a scoped unit amendment, with no conversion of historical receipts or proof of an applicable call-off total. Two other executed amendments change money ceilings. They do not show a change to an item quantity. No verified actual delay notice was found in the inspected evidence. [Prior amendment investigation](PARAGUAY_DNCP_FEASIBILITY_REPORT.md#amendments-and-relation-class-evidence)

## 7. Relationship availability and annotation

| Relationship or state | Evidence in this review | Use |
|---|---|---|
| Reaches required quantity | 35 reviewed obligations by the end of the inspected evidence | Use item scope. Avoid inferring the rest of the agreement is complete. |
| Partial accepted contribution | Two verified lacosamide events for one obligation | Label each event against the requirement at its time. The second contributes a partial quantity while completing cumulative state. |
| Multiple events | One independently verified obligation history with two increments | Demonstration and case analysis. Additional multi-event procurement groups are needed for quantitative claims. |
| Modifies quantity or unit | One sourced unit correction. No verified item quantity amendment in this cohort | Case analysis. Keep it outside supervised training until exact scope and coverage are sufficient. |
| Unrelated | Real within-agreement different-item pairs can be selected. For example, a radio receipt line can be checked against the same agreement's headset obligation. | Annotate independently. Keep negatives plausible and within the candidate pool. Shared acceptance acts and similar items create useful hard negatives. |
| Uncertain or insufficient | Six unresolved historical item rows, one unresolved old agreement, and unresolved additional dossiers | Annotate independently as abstain or exclude with reason. Avoid recoding uncertain links as unrelated. |
| Threatens | No genuine warning event verified | Defer quantitative claims and training for this relation. |

A human reviewer should annotate the exact obligation and the precise acceptance line, validate original and evidence units, classify the event relation, and justify it with page references. Agree on what counts as a receipt increment, a cumulative total, and a new event. Record accepted-to-date status separately from event relation. Have a second reviewer check a prespecified subset of positives, plausible negatives and all borderline unit cases where permitted. Record initial disagreement and adjudication. These worksheets are research review inputs and contain **zero gold labels**.

## 8. XGBoost feasibility and a comparison without training

**XGBoost is currently a fail for this evidence.** Thirty-six verified links are concentrated in 13 procurement groups and 15 acts. Some rows share the same template, buyer or supplier. Almost all retained events correspond to full item coverage, and two partial contributions come from one obligation. The unit change is one case and actual warning coverage is zero. Randomly splitting pairs would leak agreement, relatives of duplicate receipts and document style. Even a binary classifier would need fresh annotated evidence across independent procurement groups to justify a held-out comparison. A useful supervised gate is coverage in multiple groups for every target class, with a dedicated held-out procurement set. As a planning figure, consider **60–100 or more procurement groups and 400–800 adjudicated pairs** only if learning curves and class-group coverage support the chosen target. A large pile of easy negatives from a few contracts does not satisfy that gate.

**Run a comparison without training as the primary FYP plan.** Use the same verified obligations, dated candidate evidence and held-out procurement groups for each method:

1. BM25 over Spanish item and event text.
2. A fixed multilingual Sentence Transformer over the same text with cosine similarity.
3. The same embeddings with explicit party, item, quantity, unit, event type and amendment checks. Tune thresholds or scoring weights on a development set only. Abstain on incompatible units and unresolved scope. Do not require exact quantity equality for a partial receipt.
4. Include an exact item-reference or simple structured rule baseline where IDs exist. Report results for records with and without reliable item references. This tests whether the improvement comes from verified identifiers alone.

Evaluate **Recall@k** and **MRR** for candidate retrieval, then **precision, recall, F1 and coverage** for accepted links. Use agreement-level macro averages or paired group resampling intervals in addition to pooled figures. Report abstention explicitly. For deterministic state, compare accepted totals and statuses only where independently reviewed state is available. Record absolute quantity error in compatible units, unknown cases, and source-trace coverage. Audit whether a reviewer can resolve the agreement, item, acceptance page and calculation. Report the one longitudinal case separately until more histories exist. Avoid using date after the assessment time, later amendment versions, receipt quantities from the answer key, or mirrored scans to create leakage. [Sentence Transformers multilingual models](https://sbert.net/docs/sentence_transformer/pretrained_models.html) · [Retrieval evaluation reference](https://www.sbert.net/docs/package_reference/sentence_transformer/evaluation.html)

## 9. Recommended scope and collection effort

**IPD.** Use **four to six procurement groups** across medicine, construction, equipment and furniture. Demonstrate at least one full item match, lacosamide as a partial then complete history, repeated uniform evidence excluded, one unresolved item conflict and an unrelated candidate. Show source IDs and pages. The optional deadline and amendment demonstrations can each use one controlled real case. Build the local OCR/adapters, normalized schema, candidate retrieval, deterministic rule alignment and trace view in small steps. Keep classification training out of the IPD.

**FYP evaluation.** Propose **25–40 independent procurement groups with roughly 60–120 verified positive links and 120–240 total reviewed pairs** for a modest comparative linkage study. These are planning ranges. At least **15–25 groups should be held out** with the others for guideline and threshold development. Increase the hold-out or report broad uncertainty if results vary by buyer or product type. Keep all records from a procurement or shared framework together and check common suppliers/templates as a secondary leakage analysis. Purposefully collect multi-event cases in at least **five distinct groups** before making even limited comparative longitudinal claims. If that collection fails, assess retrieval and alignment across groups and present longitudinal monitoring as an auditable case study. If even 25 groups are inaccessible, a smaller explicitly exploratory evaluation with intervals and case-level errors is defensible with supervisor agreement. No arbitrary 100-agreement requirement is imposed.

**Effort.** The 42 newly rendered/OCR page extracts appeared over about **91 seconds** from the first saved OCR text to the last on this machine. The reproducibility check of the frozen review manifest took **about 1.5 seconds**. These are processing times. Independent human review was not timed. For planning, allow **5–10 minutes** to locate and reject a dossier, **15–25 minutes** to review and register a retained agreement with a short document chain, plus **2–5 minutes per annotation**. For 15–25 additional retained groups at an assumed 25–50% screening yield, plan roughly **30–100 procurement screens**, **5–23 hours of collection and first review**, and a further **4–20 hours for 120–240 annotations**, before independent checking. These are scenario estimates, not observed reviewer productivity. The observed five successes in ten receipt-first leads came from a purposive cached sample and should not be used as a national probability. Time the next five candidates from discovery to adjudication and update the schedule. Prioritize buyers publishing both signed orders and acceptance acts together. [Previous measured narrow recheck](PARAGUAY_DNCP_TARGETED_COLLECTION_REPORT.md)

## 10. Limitations and reproducibility

The selected excerpts do not reconstruct complete contract histories. Presence of a linked unit amendment does not settle applicability to every receipt version. The source set overrepresents accessible buyer audit bundles, modern equipment and documents with extractable counts. Procurement IDs and agreement instances are intentionally reported separately. Retain ambiguous brand, pack sizes and generic model distinctions for review rather than converting them into gold. The number of usable human-reviewed gold pairs is currently zero.

The local evidence manifest stores the original file URL where available, local filename, SHA-256, page references and reviewed mapping. Some downloads were cached under hash-based filenames. The registry preserves those filenames and the public container names for MIC audit PDFs. No original document was overwritten. Work products are in the ignored `data/processed/quantity_fallback/` directory. `agreements.tsv` and `pairs.tsv` are the manually authored review worksheets. `sources.json` identifies the local source files. Run `python3 scripts/validate_quantity_feasibility.py` from the project root to recheck hashes, page bounds, source independence, unique item-event keys and totals and regenerate `summary.json` and `evidence_manifest.json`. The script verifies the provenance and arithmetic of recorded review decisions. It does not verify OCR meaning or generate labels. No model was trained.

## Source register

| Code | Reviewed PDF pages | Public source |
|---|---|---|
| 383350-original | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato/6lXD4mpir%25252Fw%25253D) |
| 383350-receipt | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/eZ2Hup2kfh4%253D) |
| 425331-receipt | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/iGXXOPb5NYY%253D) |
| 438570-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato/cy12Ci0QpLY%25253D) |
| 438570-E1 | 1, 10, 11, 12 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/WrY7Y2Gs%252B8k%253D) |
| 438811-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato/JmITGT2yS6o%25253D) |
| 438811-E1 | 1, 3 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/tAszrEu1I%252BQ%253D) |
| 438811-P1 | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/wA7NqSiSZK8%253D) |
| 441376-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef7c6dd-ffdc-65c2-8244-9b8ba77cd7b3/files/a60be2e7-5ded-451f-87a5-c7795fa8a394/download) |
| 441376-E1 | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/rayaZ1UvKmk%253D) |
| 441376-E2 | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/QLr4pKH4SRo%253D) |
| 444322-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa11ae-69c6-609c-afed-497f81377ab4/files/79ab9763-11e4-458b-9c81-72bd7cc34ca7/download) |
| 444322-E1 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/Ze6mV0EIZPs%253D) |
| 445485-receipt | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/JSH0334KbQc%253D) |
| 446434-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef880d3-81e5-6550-8b21-d3abd05a45b4/files/ee6ffa7c-b233-483b-bfbb-7ce6b15d35af/download) |
| 446434-E1 | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/YCLaRv7oeyg%253D) |
| 446987-A2 | 1, 2, 3 | [Source](https://www.contrataciones.gov.py/api/ampliaciones/1efa1ecd-e658-6c96-a092-bd39ffa30c5f/files/e12b18f1-8873-493f-baf2-99cde48e3378/download) |
| 448478-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef63b94-b331-65a4-9079-21810733299d/files/17f1bef7-8729-4169-9311-a88e3b9153a8/download) |
| 448478-E1 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/SEekxJ6j7Y8%253D) |
| 448478-E2 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/i%252FaxCCxvxT0%253D) |
| 454332-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa782b-ce6f-691a-9ceb-f9bdec2dbd9f/files/3f62eda1-b34f-4a00-a5c3-5a0e380213a3/download) |
| 454332-E1 | 1, 13, 14 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/xBfYCW9S8rg%253D) |
| 455751-C1 | 1, 2 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef96eeb-bd78-6d86-8b79-e91647f25c8d/files/5afaa640-ab44-4027-8731-9964f00917c6/download) |
| 455751-E1 | 1, 2 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/MF0K4dYbD5g%253D) |
| 461580-C1 | 1, 2, 3 | [Source](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1f052902-cacf-6f5c-99bd-a7f9ac81406e/files/cfeb92db-309e-4635-86c9-6b924965e9a0/download) |
| 461580-E1 | 1 | [Source](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/wJFwleMgiNE%253D) |
| MIC-amacor | 9, 13, 15, 27 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/01/Informe-de-Auditoria-DGAI-N%C2%B0-18_2023-Incorporacion-de-Bienes.pdf) |
| MIC-electric | 8, 10, 11, 15 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/01/Informe-de-Auditoria-DAGI-N%C2%B0-27_2023-Incorporacion-de-bienes.pdf) |
| MIC-furniture | 9, 17, 19 | [Source](https://www.mic.gov.py/wp-content/uploads/2023/11/Informe-de-Auditoria-D.G.A.I-No-09.2023-Incorporacion-de-Bines-y-Servicios.pdf) |
| MIC-hybrid | 12, 14, 15 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/01/Informe-de-Auditoria-DAGI-N%C2%B0-28_2023-Incorporacion-de-bienes.pdf) |
| MIC-licenses | 5, 6 | [Source](https://www.mic.gov.py/wp-content/uploads/2023/11/Informe-de-Auditoria-D.G.A.I-No-14.2023-Incorporacion-de-Bines-y-Servicios.pdf) |
| MIC-pc | 8, 10, 12 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/01/Informe-de-Auditoria-DAGI-N%C2%B0-25_2023-Incorporacion-de-bienes.pdf) |
| MIC-radio | 3, 6, 9, 12, 13 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/07/Informe-D.G.A.I.-N%C2%B0-04.2024.Incorporac-Bienes-Radio.pdf) |
| MIC-server | 4, 6, 8, 13, 14, 17 | [Source](https://www.mic.gov.py/wp-content/uploads/2024/07/Informe-D.G.A.I.-N%C2%B0-01.2024.-Sobre-Incorporacion-de-Bienes-y-servicios-Servidor-Hiperconvergente-y-Licencias-para-Datacenter.pdf) |
| SECOP-shelves | 4, 8, 16 | [Source](https://community.secop.gov.co/Public/Tendering/ContractDetailView/Index?UniqueIdentifier=CO1.PCCNTR.1055627) |
