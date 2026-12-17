# Paraguay DNCP: order recovery and 20 additional goods agreements

Date: 17 December 2026. Project: DealProof AI. This continues [the first DNCP pilot](PARAGUAY_DNCP_FEASIBILITY_REPORT.md). It investigates existing goods delivery obligations and their own evidence; it does not predict the feasibility of future agreements.

## Decision

**CONDITIONAL PASS for DNCP as a research source. NOT PASS for the 100-agreement target or five-class model-training gate.**

The new investigation establishes one agreement with independently documented quantities, a contractual deadline rule, its triggering date and a dated acceptance act. Three other new agreements have inspected quantity correspondences but incomplete deadline information. The original 11 agreements still have no newly recovered original purchase order or acknowledgment.

There are now **31 distinct procurement IDs / selected contract records investigated**, with these field-verification results:

| Category | Previous 11 | Additional 20 | Combined 31 |
|---|---:|---:|---:|
| **A: verified quantity and contractual deadline fields** | 0 | **1** | **1** |
| **B: verified quantity correspondences, incomplete deadline information** | 5 | **3** | **8** |
| **C: insufficient evidence for an independent obligation–acceptance pair** | 6 | **16** | **22** |

These are **assistant document-review results, not independently human-adjudicated gold labels**. Category A means the relevant original quantity, unit, deadline rule, trigger and acceptance fields were checked in the inspected public sources. It is not certification of legal compliance, complete physical-delivery history, historical public availability of every byte, or the absence of an unpublished amendment. Category B confirms the described numeric correspondences; missing receipt unit columns, brands and scope qualifications remain recorded. Neither B nor a document listing automatically counts toward 100 fully usable agreements.

The current demonstrated count is **one agreement with complete original quantity/deadline fields**, covering four goods rows. There are **zero manually adjudicated gold relation labels**, **zero verified actual delay notices**, and no demonstrated 100-agreement cohort. The previous report's 20 inspected quantity correspondences are joined by **11 new correspondences across four agreements**, giving 31 numeric correspondences across nine agreements. That is not 31 fully validated obligations or agreements.

## Method and boundaries

AGENTS.md, the six project context documents and the previous feasibility report were read. The 20 additional records are distinct from the first 11 and from one another, verified against their actual contract-page headings. Selection was purposive and based on public search/discovery: seven electronics records, four food/animal-food records, two medicines records, one construction record and six furniture/office-equipment records. The sample is neither random nor representative, and is relatively heavy in electronics.

Collection followed actual contract, document, order, indicator and verification links. Legacy and newer portal routes both occur. Purchase-order and receipt candidates were inspected as documents, not accepted on their listing names alone. Direct public DNCP downloads were used; PDFs were extracted with Poppler and local Spanish Tesseract. Critical example tables and dates were checked visually. No existing SECOP/OCDS raw file was changed, no raw procurement files were uploaded to cloud OCR or an external AI service, and no model was trained.

The second collection registered **39 document URLs, 21,887,322 bytes**. Of these, **38 PDFs parse**, containing 103 pages; selected extraction covers **89 pages**. Thirty-five PDFs have all pages extracted. One acquired PDF is unparseable and excluded. Interrupted direct-download staging files are excluded from those counts, even if HTTP status was 200. This matters: a PDF header and a successful HTTP response did not establish document integrity.

The collector inspected a bounded selection of order indicator pages. It observed 100 order links in the new cohort and left 81 uninspected. Together with the previous pilot's 119, there are **200 known uninspected order links** across the two cohorts. Orders are not agreements: the food record alone has 74 order links but still counts as one agreement.

An early acquisition run collected 11 school-food order PDFs and three construction order PDFs before the order-download limit was corrected to two for subsequent collection. Those extra files were retained without alteration and are included in the inventory; they were not converted into additional delivery events. The source appendix states actual extraction coverage. Long bundles were sampled at their first three and last two pages; that is explicitly incomplete inspection.

There were significant HTTPS timeouts, resets and interrupted transfers. Retrying the bounded collector with approved network execution and direct curl recovered some documents. A failed retrieval is classified as **unresolved access**, not proof that a contract or receipt does not exist. The saved manifests cover recorded URLs, not every repeated transport attempt; they cannot support a reliable download-throughput estimate.

## Recovery of the original 11 agreements

All 11 original dossiers were rechecked for order-download links and order/acknowledgment filenames. Their public verification pages were also retrieved. The recovery pass found **zero publicly linked order downloads, zero matching order/acknowledgment filename candidates and zero additional documents** in these inspected locations. Search queries for the four strongest IDs did not recover the missing original orders.

This is a bounded negative recovery result. It is not evidence that the buyers or suppliers never created these documents, that no private system contains them, or that every possible public location was exhausted.

| Original procurement | Category after recovery | Specific result / remaining gap |
|---|---|---|
| 446434 — construction | B | Six quantity matches remain. PO **32** is listed; its document and supplier-receipt time remain missing. Deadline is 72 hours after supplier receipt. Two bar-brand conflicts remain unresolved. |
| 444322 — computers | B | Quantities 10, 40, 10 remain matched to acceptance. PO **201/24**, dated 4 Dec 2024, is referenced, but the original order/acknowledgment is missing. A later 2025 attachment must not become a 2024 event. |
| 443814 — equipment/furniture | C | Original item schedule exists; no inspected acceptance content was recovered. |
| 440896 — stationery | C | Open monetary contract and actual receipt content exist, but original call-off quantities/deadlines are not established. Repeated paperwork is not repeated delivery. |
| 438570 — cleaning | B | Original and accepted quantities include 1,000 toilet-paper packs, 50 paper towels and 50 serviettes. Reported PO date 8 Feb and delivery 13 Feb 2024 are not original order contents or acknowledgment. Receipt unit/presentation needs review. |
| 448478 — uniforms | B | Quantity matches remain. The 45-calendar-day trigger is receipt of a measurement-request note, not automatically the signing or PO date. That note/acknowledgment was not recovered. Two bundles are byte-identical. |
| 451197 — tyres | C | Contracts exist; no inspected receipt content was recovered. |
| 442150 — fuel | C | Open monetary contract and internal distributions do not establish supplier acceptance against a fixed call-off. |
| 449159 — food | C | A remittance records matching quantities, but issuance/transport dates do not independently establish buyer acceptance. |
| 441376 — medicines | B | Original lacosamide 50,400 Unidad and distinct accepted 22,400 + 28,000 remain a real partial-delivery example. PO **030/2024** and its dispatch date remain missing. Deadline: 10 working days after dispatch. |
| 446987 — agricultural goods | C | Receipts and amendment history are useful, but open-contract call-off quantities and applicable versions remain unresolved. |

The [DNCP tracking-system guide](https://www.contrataciones.gov.py/dncp/guia-del-sistema-de-seguimiento-de-contratos/guia-del-sistema-de-seguimiento-de-contratos/) describes order attachments and tentative execution/order dates in the management workflow. It does not establish that an administrator's attachment is downloadable from every public view. Adjudication notification, PO issuance, PO transmission and supplier acknowledgment are different events. A date belonging to one must not substitute for another.

## Twenty additional agreements

Source codes refer to actual acquired files in the appendix. A blank or failed download is not presented as inspected contents. These rows are findings within the stated collection bounds.

| Procurement / category | Tier | Original requirements actually inspected | Execution actually inspected | Deadline / principal limitation |
|---|---|---|---|---|
| **476210 — electronics** | C | Contract listing located; a complete contract file was not recovered in the bounded attempts. | No acceptance content recovered from the inspected indicators. | Unresolved file access and no independent pair; payment metadata is not delivery evidence. |
| **461580 — electronics** | **A** | C1 pp.1–2, contract **08/2025**: desktop computers **5 Unidad**, advanced portable computers **2 Unidad**, tablets **2 Unidad**, Wi-Fi extenders **3 Unidad**. | E1 acceptance act: the same four descriptions, brands, units and quantities, dated **22 Aug 2025**. E2 is fiscal paperwork, not another established delivery. | Actual PBC: **30 calendar days from signing**. Signed date **21 Jul 2025**; elapsed-day calculation gives **20 Aug 2025**. The acceptance date is known; physical arrival and any unrecorded extension are not proved by that date alone. |
| **449122 — electronics** | C | The inspected contract-document inventory did not expose a signed contract schedule. Do not infer it from the receipts. | E1 accepts **17** desktop PCs; E2 accepts **3** desktop PCs and **5** notebooks, with units and 9 Dec 2024 remittance dates. | Original quantities, item obligations and applicable deadline not independently established; do not infer a requirement of 20 desktops by summing receipts. |
| **442808 — electronics / UPS** | C | Contract file located but transfers were incomplete; its contents are excluded. | E1 is an actual **provisional reception certificate**, item 7, **20 UPS systems**, dated **13 Mar 2025**. | Need independent original schedule and deadline; provisional reception is not automatically final acceptance of every technical requirement. |
| **454332 — electronics** | **B** | C1 p.2, lot 1: standard PCs **258 Unidad**, workstations **20 Unidad**, notebooks **34 Unidad**. | E1 p.13 final acceptance gives the same 258, 20, 34 for lot 1, dated **29 Apr 2025**. The bundle also contains earlier remittances and other lots. | Original contract incorporates a PBC delivery plan not recovered in this pass. Dates on components/remittances differ from the final act. Do not sum monitors/accessories as additional computers. |
| **455751 — electronics** | **B** | Actual contract C1 p.2: **14 desktop computers**, contract **15/2024**, signed **11 Nov 2024**. An additional listing-selected file is an award resolution, not this contract. | E1 p.1 accepts **14 computer equipment sets**, CPU/monitor/accessories; p.2 stock receipt is dated **19 Nov 2024**. | Actual PBC says 10 working days after signing **and** mentions effective receipt by the supplier. The wording is incomplete/ambiguous; the receipt condition cannot be silently discarded. CPU 14 + monitor 14 does not mean 28 computers. |
| **470966 — electronics** | C | Contract listing located, complete file not recovered. | No acceptance content recovered in inspected indicators. | Retrieval and evidence coverage insufficient. |
| **478758 — food** | C | Contract listing located, complete file not recovered. | No acceptance content recovered in inspected indicators. | An ongoing contract and payment record cannot establish original goods quantities or physical delivery. |
| **435129 — school food** | C | C1 is an open/range contract for banana rations; P1–P11 are actual orders. For example P1 specifies **19,677 rations of two bananas**. | E1/E2 are **distribution schedules**, including planned delivery 27 Feb / consumption 28 Feb 2024 for order 24. They are not established signed receipt events. | An order and a dated distribution plan exist, but no inspected buyer-accepted quantity/date supports a full pair. The referenced institution-level schedules/acceptances require further recovery. |
| **441142 — animal food** | C | C1 pp.2–3 uses unit-price quantities of **1** and 25 kg bag presentations; a fixed call-off quantity is not established. | E1/E2 show real acceptance/remittance quantities, including **65 bags** of poultry growth feed and **130 bags** of finishing feed. | Do not treat unit-price quantity 1 as the required total, or derive the original requirement from the received bags. Original call-off and deadline missing. |
| **465695 — food** | C | Listing located; no complete contract recovered. | No acceptance content recovered. | Access/coverage insufficient; no independently verified pair. |
| **437972 — medicines** | C | Legacy open-contract PDF link located; its contents were not recovered and verified. | No accepted-delivery content recovered in the inspected sources. | Not a negative finding about the entire national medicines programme; this selected contract's history remains unresolved. |
| **479731 — medicines** | C | Contract listing located; complete signed contents not recovered. | No accepted-delivery content recovered. | The procurement's protest/suspension badge concerns a different procedural event; it is not an execution delay notice. |
| **438811 — construction** | **B** | C1 open contract + actual P1 dated **8 Feb 2024**: first cement **150 Unidad**, second cement **100 Unidad**, hydrated lime **350 Unidad**. P2/P3 dated **10 Jun / 16 Sep 2024** contain different quantities. | E1 p.3 buyer acceptance: **150**, **100**, **350**, with 50 kg cement / 20 kg lime bag specifications, dated **15 Feb 2024**. E2 is unparseable and excluded. | Actual PBC: **five working days from supplier receipt of the order**. P1 issuance is known, supplier receipt is not. Later orders do not prove later accepted delivery events. |
| **445025 — furniture/equipment** | C | C1 p.2: ice-making machine **1 Unidad**, air conditioners 12,000 BTU **3**, 18,000 BTU **10**, 24,000 BTU **8**. | No accepted-delivery contents recovered in this collection. | Contract requirements exist, but no verified obligation–acceptance pair. |
| **468999 — furniture** | C | C1 contains unit-price rows in a larger contract; selected coverage is 5 of 8 pages. | E1 is a **warranty statement** concerning supplied furniture/ an execution order, not itself an inspected buyer acceptance act. | Need actual call-off quantities, referenced order and acceptance; a supplier warranty is insufficient. |
| **464539 — furniture/equipment** | C | C1 contains actual goods quantities and unit descriptions. | No accepted-delivery content recovered. | Independent original goods information alone does not meet the evidence-pair gate. |
| **459833 — office equipment** | C | Complete original contract download was not achieved; interrupted files excluded. | E1 is an actual acceptance act containing desks/chairs, including **28 desks** and **24 chairs**. | Without independently verified original quantities/deadline, the acceptance cannot prove its own requirement. A listed amount modification is not an inspected executed amendment. |
| **455130 — furniture** | C | Listing located; complete signed contract not recovered. | No accepted-delivery content recovered. | Access/coverage insufficient. |
| **456404 — furniture** | C | Contract identified by following the actual award → awarded supplier → contract links. Complete contract transfer not recovered. | No accepted-delivery content recovered. | Failed retrieval, rather than proof of missing public contractual requirements. |

The investigation therefore covers 20 additional agreements, but **does not produce 20 successful obligation–evidence cases**. The C category deliberately distinguishes absent inspected pairs from claims that the procurement itself failed or the source never contains documents.

## Strongest new verified example: 461580

The actual signed contract, accepted goods table and incorporated delivery plan independently support the following reconstruction:

| Field | Extracted value / source |
|---|---|
| Agreement | Procurement **461580**, contract **08/2025**, contract UUID `1f052902-cacf-6f5c-99bd-a7f9ac81406e` |
| Original items | Item 8: five intermediate desktops; item 9: two advanced portable computers; item 10: two tablets; item 12: three Wi-Fi extenders |
| Units | **Unidad**, independently printed in contract and acceptance tables |
| Original requirement | C1 pp.1–2, not inferred from execution quantities |
| Deadline rule | [Actual PBC version 1 supply section](https://www.contrataciones.gov.py/licitaciones/convocatoria/1f008e0c-0e4f-61ec-a474-25bb848720c8/pliego/1/seccion/suministros-requeridos-especificaciones-t%C3%A9cnicas.html): within **30 calendar days from signing** for these four items |
| Trigger | **21 July 2025**, signed contract C1 p.3; contract file publication is listed as **22 July 2025** |
| Calculated deadline | **20 August 2025**, using signing date + 30 elapsed calendar days; the arithmetic convention is explicit, not a legal opinion on inclusive-day counting |
| Accepted goods | E1: five desktops, two portable computers, two tablets, three extenders; descriptions/brands/units correspond |
| Acceptance date | **22 August 2025**, written in the actual acceptance act |
| Portal planned date | **25 August 2025**, indicator metadata; this conflicts with the original-clause calculation and is not substituted for it |
| Amendments | No modification link/approved change was found in the inspected contract register; this is bounded to the public record inspected |
| Candidate monitoring result | Quantity accepted in full in the inspected act; **acceptance occurred after the calculated original deadline**. Physical arrival may precede formal acceptance; do not claim a proven physical-delivery delay or legal breach |

The receipt refers to remittance documents, while another attached bundle is fiscal paperwork. These are not automatically separate accepted deliveries. A later invoice date must not become an earlier physical receipt. The original deadline being anchored to signing is what makes this case materially stronger than the original 11 examples; an original PO acknowledgment is not necessary for this particular deadline rule.

This example also demonstrates why the portal's planned date is not reliable independent proof of an original contractual deadline. It supplies an actual temporal signal with a provenance trail, while retaining uncertainty about arrival versus acceptance and any unavailable historical change.

## Quantities, partial deliveries and repeated paperwork

The new inspected numeric correspondences are construction **3**, electronics 454332 **3**, electronics 455751 **1**, and electronics 461580 **4**: **11 rows across four agreements**. Critical quantities were checked visually. There was no automatic acceptance of OCR numbers, and no invented obligations for receipt-only cases.

The strongest validated longitudinal quantity example remains medicine procurement 441376 from the first report: original lacosamide **50,400 Unidad**, accepted **22,400 on 31 October 2024** and **28,000 on 25 November 2024** against the same referenced order. Both records are partial contributions to the original total; cumulative quantity reaches 50,400 after the second. The dispatch-triggered deadline remains unknown. These are **two event-relation candidates for one obligation**, not two agreements.

New construction orders have different quantities/dates, and the large electronics bundle has different remittance dates and a later final acceptance. They demonstrate that multi-document/multi-date histories exist, but do not yet establish deduplicated incremental deliveries for every item. Do not sum a PO, an invoice, a remittance and the final act as four receipts. Likewise, a final acceptance table may summarize earlier physical deliveries rather than add another quantity.

Receipt cancellation semantics remain unresolved. No explicitly cancelled receipt was verified in the inspected contents. Missing or uninspected evidence is not zero delivery; a “closed/finalised” portal state is not a substitute for item-level acceptance.

## Amendments, actual warnings and historical states

The three executed amendment documents from the first investigation remain available: two monetary-ceiling changes and the agricultural lot 2 unit correction **Kilogramos → Unidad / 50 kg bag**. Their scope and effective-time qualifications remain as documented there. That correction is a real item-attribute modification candidate, not permission to revise every obligation under the agreement.

The second cohort exposed **two modification listings**: one for 435129 and one monetary modification for 459833. **Zero additional executed amendments were content-verified in this pass.** A published row or amount is not the approved amendment's actual wording, effective date or obligation scope. No new item-quantity/deadline change, suspension or restart was verified.

Searches for the original strongest IDs and additional IDs 461580, 454332, 438811 and 455751 did not establish an actual delay warning notice. The [payment page returned for 455751](https://www.contrataciones.gov.py/pagos-a-proveedores/kbl3tijAno5OPLhAXlIShk4ZzLvqy%252B7J8xEMKcDB%252BkO42KjfXYiI6hg6hL8%252BNzsX.html) is not such a notice. A financial fine field, generic penalty clause, procurement protest badge or post-deadline acceptance must not be labelled `threatens` automatically.

Preserve document date, acceptance/arrival date, order transmission/acknowledgment, amendment approval/effect, publication and first observation separately. Current downloads establish current document contents; they do not certify historical availability of exactly the same bytes. For later experiments, use a supported availability time and flag uncertain historical versions. Do not feed a later invoice, final cumulative table or amendment outcome into an earlier decision.

## Required-field availability

| Field | What is established | What remains missing or inconsistent |
|---|---|---|
| Original item/quantity | Actual contracts/call-offs in nine new records; four have the reviewed numeric pairs | Unit-price quantity 1 is not a fixed total; open contracts need actual call-offs |
| Independent unit | Explicit on both sides in 461580; contract/order unit and packaging information in construction | Some acceptance tables only print counts; package, set and component interpretations need explicit review |
| Deadline rule | Newly inspected PBC plans for construction, 455751 and 461580 | Other incorporated plans were not all recovered; one has ambiguous combined conditions |
| Trigger date | Signing date independently establishes the trigger in 461580 | Original 11 acknowledgments still missing; PO issuance is not supplier receipt |
| Actual quantity/date | Dated acceptance documents and remittances occur across categories | Arrival, dispatch, invoice and acceptance are different; some listings contain plans, guarantees or fiscal documents |
| Supplier/buyer and IDs | Agreement UUID, contract number, process ID and document item references support local consistency checks | One process can have many suppliers; do not join all its documents to every contract |
| Amendments | Three earlier executed documents, two new listings | No new executed amendment or complete applicable history for all pairs |
| Source provenance | Official URLs, immutable acquired bytes, SHA-256, source page and extraction coverage | One unparseable PDF and interrupted downloads are excluded; source/version completeness remains qualified |

## Six alignment signals

| Signal | Feasibility after the extension | Main limitation / solution |
|---|---|---|
| Semantic similarity | **Supported** by real Spanish item descriptions on both sides | Review dimensions, brands, model/type and packaging. Text similarity alone cannot resolve substitutions or generic rows |
| Temporal alignment | **Demonstrated for original deadline fields in one new agreement**; partial in others | Preserve rule and trigger type. Prioritise signature/fixed-date deadlines; leave unknown triggers null, rather than replacing them with portal planned dates |
| Supplier/party alignment | **Supported** by agreement-scoped records and local organisational checks | If inherited from the dossier it may be constant, not informative ML evidence. Avoid process-level cross-supplier joins |
| Event type | **Strongly supported as a necessary distinction** | Actual contents separate acceptance, dispatch, order, plan, warranty, invoice and award resolution. Listing types are insufficient |
| Quantity alignment | **Supported on a restricted reviewed subset** | Verify compatible units/sets; deduplicate paperwork, separate cumulative summaries from incremental events, and require call-offs for open monetary contracts |
| Amendment context | **Partially supported** by earlier actual adendas | Must verify scope and effective time. Do not turn the two new listing rows into item-level changes |

## Five proposed relations

| Relation | Real evidence available | Assessment |
|---|---|---|
| `satisfies` | Same-quantity acceptance candidates, including four new goods rows in 461580 | Candidate relations exist; full contractual satisfaction versus quantity contribution must be defined consistently. Late acceptance does not automatically become a warning relation |
| `partially_satisfies` | Earlier medicine obligation with **two distinct partial accepted quantities** | Genuine candidates, but concentrated in one agreement. Do not distribute its events across train/test or count its final cumulative state as an independent example |
| `modifies` | Earlier **three executed amendment documents**, including one inspected item-unit correction | Useful context/candidates; budget changes are not automatically changes to every delivery obligation. New content-verified amendment examples: zero |
| `threatens` | **Zero actual warning notices verified** | The proposed class remains empirically unsupported in this sample; post-hoc lateness and generic penalties are not replacements |
| `unrelated` | Real plans, fiscal documents, warranty letters and an award resolution among evidence/contract candidates | Potential hard negatives/exclusions. A reviewer must still judge each obligation–document pair; random different-agreement pairs would make the problem artificially easy |

Gold labels remain zero. The current data does not support an honest five-class XGBoost training/evaluation claim. A small real set may support baseline and annotation development after the gate, but class balance, agreement diversity and human review must come first. No model training, annotation fabrication or classifier implementation occurred here.

## Automation and reaching 100 agreements

**Discovery and bounded collection are automatable. Accurate extraction, event identity and 100 usable retained agreements are not yet demonstrated.** The scripts executed real link traversal, downloaded documents, extracted local text/OCR, retained page coverage and audited source bytes. This is evidence of collection mechanics, not an evaluated extraction-accuracy score.

Important engineering findings:

- Legacy orders can expose actual PO downloads that newer public views do not show. Public guide functionality does not guarantee identical access on every route.
- Type “Contrato” can contain an award resolution. A nominal receipt can contain a plan or warranty. Inspect content before extracting requirements/events.
- A PDF can arrive with status 200 yet fail Poppler parsing. Preserve the bytes and mark it unusable; do not produce obligations from a damaged file.
- Long files and HTTPS failures require resumable job state, bounded retries, transfer-completion checks and a separate failed-acquisition queue. This pilot's interrupted partial staging files were excluded.
- OCR/table review remains necessary. The first pilot's 75→15 and contract-number 30→20 errors show why automatic table output is not a gold source.

The **observed new yield is 1/20 at tier A and 4/20 at A+B**. These are descriptive counts for this convenience sample, not estimates of national availability or future retention: the sample is category-biased, many fields are uninspected, and some exclusions are transport failures. Do not extrapolate “five per cent” into a claim that 2,000 contracts will necessarily yield 100. Nor should 100 orders under one contract count as 100 agreements.

Recommended next collection strategy:

1. **Keep the existing research scope initially.** Prescreen PBC delivery rules before downloading long bundles. Prioritise fixed-date or signature-triggered goods obligations with accepted item evidence, following the successful 461580 pattern. This is selection within the current scope.
2. Retain open contracts only where an original call-off specifies its own quantities and deadline/trigger. Construction 438811 is a useful quantity case but still needs supplier receipt evidence. Resolve the original four missing orders/request acknowledgments through a targeted official public-source route if one exists; repeated broad downloads are unlikely to fix that gap.
3. Clear acquisition failures separately from data absence. Retry only known official files, validate completed transfer/PDF structure and preserve separate versions/hashes. Check access conditions before increasing request volume.
4. Establish a **10-agreement tier-A checkpoint**, with a second person checking original clauses, units, dates, event identity and amendments. Measure screening yield and reviewer minutes on that cohort. Only then size successive bounded batches toward 100 retained contracts.
5. Collect whole relevant histories of retained agreements, including partial deliveries and item-scoped changes. Maintain separate requirement revisions, evidence events and cumulative state. Count unique contracts/process groups, not document files.
6. Build an eligibility manifest showing why each of the eventual 100 agreements qualifies, which obligations are supported and which historical fields remain unknown. Freeze grouping and time-aware rules before annotation/model work.

One field-complete case demonstrates that missing PO acknowledgment is **not universal**, so it would be premature to discard temporal alignment across the whole project. It does not establish that 100 such cases can realistically be obtained without a larger targeted checkpoint. Budget/time estimates require measured extraction and reviewer effort; none is fabricated here.

## Scope adjustments only if the targeted checkpoint still fails

These are recommendations, not changes applied to the research documents or architecture:

1. **Use explicit evidence-quality tiers.** Keep the core task—linking independent measurable goods requirements to their own execution evidence. Evaluate quantity/identity alignment on a sufficiently verified quantity subset; evaluate deadline-sensitive monitoring only on agreements with supported deadlines and triggers. Return “timing unknown” elsewhere. Never report quantity completeness as full contractual compliance.
2. **Treat temporal missingness explicitly.** Retain the temporal signal for known dates and missing indicators for absent triggers. Compare models/rules on both the full eligible quantity set and the deadline-complete subset. This preserves the alignment novelty while narrowing claims about timeliness; it requires a documented protocol clarification.
3. **Do not promise an unsupported five-class experiment.** If actual warnings remain absent, either obtain a separate genuine warning-bearing goods cohort or propose a staged benchmark: receipt relations first, with amendment/warning relations evaluated only when real adjudicated examples exist. Reducing the evaluated label set changes the experiment and must be made explicit in the proposal and supervisor review; it has not been implemented here.
4. Keep goods delivery, longitudinal evidence, traceable original requirements and agreement-level evaluation. Do not replace the study with supplier-risk forecasting, generic document classification, payment prediction or synthetic warnings.

The minimal first move is **better source selection**, not a new research topic. If the strict target remains 100 agreements with verified effective deadlines and all five real relation classes, the evidence presently collected is insufficient.

## Reproducibility and unresolved problems

Research utilities: `dncp_round2_collect.py`, `dncp_round2_recover.py`, `dncp_round2_extract.py`, `dncp_round2_plans.py`, `dncp_register_direct.py`, `dncp_round2_audit.py`, plus the earlier fetch/extraction utilities. Working artifacts are under ignored `data/processed/paraguay_dncp_round2/`. The original pilot's raw working files and report remain intact.

`python3 scripts/dncp_round2_audit.py` verifies source-page procurement IDs, distinct cohorts, registered byte sizes/content hashes, PDF parseability, extraction-file existence, 11 recovery records and the explicitly reviewed tier counts. Tier assignments and quantity correspondences are documented review findings, not automated gold labels. Syntax checks were run with `python3 -m py_compile` on the research utilities. The directory lacks `.git`, so no commit is claimed.

Remaining limits: 200 known uninspected order links across cohorts; incomplete long-bundle extraction; failed and damaged file transfers; missing original acknowledgments; uneven unit columns; original-versus-amended deadlines; arrival-versus-acceptance semantics; uncertain historical availability; unverified receipt cancellations; no verified warnings; and no human-adjudicated benchmark. No negative inference about supplier performance follows from these gaps.

<!-- ROUND2_AUDIT -->

## Source and acquisition audit

Generated from saved manifests by `python3 scripts/dncp_round2_audit.py`. The 39 registered document URLs are separate from the previous pilot. Interrupted staging downloads are excluded. Extraction coverage is not a claim of reviewed accuracy.

| Measure | Observed count |
|---|---:|
| Registered PDF URLs | 39 |
| Distinct registered content hashes | 39 |
| Registered bytes | 21,887,322 |
| Parseable PDFs | 38 |
| Pages in parseable PDFs | 103 |
| Selected pages extracted | 89 |
| PDFs with all pages extracted | 35 |
| Unique recorded request URLs | 195 |
| Saved case HTML fragments | 111 |
| New order links seen | 100 |
| New order links not inspected | 81 |

Unparseable, excluded source: 438811-E2. A successful HTTP response and PDF prefix alone did not establish parse integrity.

### 435129 — food

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/435129-grupo-altair-14.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 435129-C1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato/e9DkZU5R6YI%25253D) | 4 / 4 | `0ed7885d0c2d135b` |
| 435129-P1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/eIwoFWRd9lk%253D) | 1 / 1 | `3bb25ef8e6e8c79a` |
| 435129-P2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/QCPEP7J1OIU%253D) | 1 / 1 | `1eef4788c92530c4` |
| 435129-P3 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/DsDmk%252FibWNE%253D) | 1 / 1 | `ad00c99b870d9c2b` |
| 435129-P4 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/pBReo0hpcM8%253D) | 1 / 1 | `2bebd9aa24e89959` |
| 435129-P5 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/QS644c6qxW4%253D) | 1 / 1 | `9a244bac6f7a684c` |
| 435129-P6 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/L%252BM3Esr1cBs%253D) | 1 / 1 | `de7a45a103fcc7f0` |
| 435129-P7 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/WGasTZTdNdQ%253D) | 1 / 1 | `2f19eb8add768845` |
| 435129-P8 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/aFD2JlXzUTA%253D) | 1 / 1 | `570576be424e853f` |
| 435129-P9 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/I9qQIQ5VF24%253D) | 1 / 1 | `463f08f6ef8e53e8` |
| 435129-P10 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/o6xIPm2SfzU%253D) | 1 / 1 | `3797f11a46ab93bc` |
| 435129-P11 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/wYFen2wQNSI%253D) | 1 / 1 | `aa2ee407c21f8eaa` |
| 435129-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/Mi9%252FDmS49wk%253D) | 5 / 7 | `90ad94decefc9ec9` |
| 435129-E2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/zkNRtMFIrUs%253D) | 6 / 6 | `210f0933943e087f` |

### 437972 — medicines

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/437972-index-s-a-c-i-36.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 438811 — construction materials

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 438811-C1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato/JmITGT2yS6o%25253D) | 4 / 4 | `105efb18a237a6aa` |
| 438811-P1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/wA7NqSiSZK8%253D) | 1 / 1 | `475d9c2ed390b12b` |
| 438811-P2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/IWYp19OXRMw%253D) | 1 / 1 | `a4d3ad6fc456829b` |
| 438811-P3 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_orden/D6bmoBZOJ%252F4%253D) | 1 / 1 | `19517f2120c8eeef` |
| 438811-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/tAszrEu1I%252BQ%253D) | 6 / 6 | `b53380b39ca69d5e` |
| 438811-E2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/7XxHREb9hSo%253D) | unparseable; excluded | `281d7594acd0b6aa` |

### 441142 — animal food

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef32edd-f240-605e-8d05-599cc6878650.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 441142-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/9pfmeDy2beE%253D) | 1 / 1 | `dbdd3e912bbdeb20` |
| 441142-E2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/55Q7W0hVIcg%253D) | 1 / 1 | `db69b8656e7fc079` |
| 441142-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef32edd-f240-605e-8d05-599cc6878650/files/cb83b4e3-08a1-406d-8e76-b4e449c36ce0/download) | 6 / 6 | `848b595a4cac6848` |

### 442808 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efae511-f4d3-637e-b58b-f901f0a80ec7.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 442808-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/tR8tpP7tjUo%253D) | 1 / 1 | `738714175980f475` |

### 445025 — furniture

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef8ff3c-ef75-697a-9344-5772b0420e65.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 445025-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef8ff3c-ef75-697a-9344-5772b0420e65/files/fd8e0e8e-46c9-4e54-8977-18bb0343a9b7/download) | 4 / 4 | `bc912d51bf82a0c9` |

### 449122 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efa66a2-69c2-6872-8051-d5cdac2b57a2.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 449122-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/G6%252FKnxiKkNo%253D) | 2 / 2 | `ea7e86c908a9a71b` |
| 449122-E2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/l%252F21YfP0LY0%253D) | 2 / 2 | `6778a3d9de9212e8` |

### 454332 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efa782b-ce6f-691a-9ceb-f9bdec2dbd9f.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 454332-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa782b-ce6f-691a-9ceb-f9bdec2dbd9f/files/3f62eda1-b34f-4a00-a5c3-5a0e380213a3/download) | 5 / 5 | `d59a5ab9d2a915a3` |
| 454332-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/xBfYCW9S8rg%253D) | 5 / 14 | `a1a022471ed969f7` |

### 455130 — furniture

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/0cea3dd0-30ce-40d2-86f2-a8a0c81d5fad.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 455751 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef96eeb-bd78-6d86-8b79-e91647f25c8d.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 455751-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/MF0K4dYbD5g%253D) | 2 / 2 | `fa533720236ca35a` |
| 455751-R1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef96eeb-bd78-6d86-8b79-e91647f25c8d/files/d7697fab-6193-47fb-a505-74d6282bb6cf/download) | 1 / 1 | `cd7597d12081e188` |
| 455751-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1ef96eeb-bd78-6d86-8b79-e91647f25c8d/files/5afaa640-ab44-4027-8731-9964f00917c6/download) | 4 / 4 | `7ca59c943e928279` |

### 456404 — furniture

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1ef9c6f7-01b9-6a50-af45-f92baac0c674.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 459833 — office equipment

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1efff4a9-22fa-67ba-979e-c5619d24da7b.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 459833-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/%252BI3J5SgZbC4%253D) | 1 / 1 | `e93a8782af329823` |

### 461580 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f052902-cacf-6f5c-99bd-a7f9ac81406e.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 461580-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/wJFwleMgiNE%253D) | 1 / 1 | `3b8b3ddc395293e1` |
| 461580-E2 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/AFXwnzBqHnk%253D) | 2 / 2 | `f0134014a4ef7227` |
| 461580-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1f052902-cacf-6f5c-99bd-a7f9ac81406e/files/cfeb92db-309e-4635-86c9-6b924965e9a0/download) | 3 / 3 | `dd3b23440f991628` |

### 464539 — furniture/equipment

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f0a0775-c212-635a-ba97-0f6d77a71c8e.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 464539-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1f0a0775-c212-635a-ba97-0f6d77a71c8e/files/77598074-fdd8-41b7-9aba-94a45b009083/download) | 3 / 3 | `90e8898a052e8b10` |

### 465695 — food

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f0b6728-65f4-6b22-8e1d-d51ab8b780cd.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 468999 — furniture

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f0c61db-120e-63f6-974f-e18fb85a744c.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| 468999-C1 | [Official file](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1f0c61db-120e-63f6-974f-e18fb85a744c/files/03a26e88-070d-42bd-b741-082e0195da77/download) | 5 / 8 | `e1a9f7efebdce503` |
| 468999-E1 | [Official file](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/51J9UTFrqaw%253D) | 1 / 1 | `1a1cbced1fef162d` |

### 470966 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f04dddd-ddca-61a4-9f62-df1e9b3d811c.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 476210 — electronics

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f0b8ae4-d169-608a-b524-194a4a4955ff.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 478758 — food

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f126be5-5309-6f6c-b6b3-e9b0c13d6f7c.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

### 479731 — medicines

[Official contract page](https://www.contrataciones.gov.py/licitaciones/adjudicacion/contrato/1f19ffad-0b4e-6a84-b736-4d6fd33aeb34.html).

| Source | Actual document URL | Selected extraction coverage | Content SHA-256 prefix |
|---|---|---|---|
| — | No complete document retrieved and registered in this bounded collection | — | — |

