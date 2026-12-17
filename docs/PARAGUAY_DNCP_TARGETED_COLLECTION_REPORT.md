# Paraguay DNCP targeted collection pilot

**Conditional pass for continued source collection. One of the ten required agreements is available. Scaling to 100 is unproven.** The existing reference has four independently matched item lines and a calculable deadline. This run added no agreement meeting that standard. Retain the original research scope.

## What the screen found

The eligibility manifest contains 18 supplier-contract URLs under eight procurement IDs. These include a previously investigated construction agreement (446434). Separate awards under one process can belong to different suppliers. One medicines process alone supplied eight contract URLs. The 18 candidates should therefore neither be added to the old 31 as 18 new processes nor treated as 18 independent random observations. Searches covered furniture, appliances and medicines, supplemented by receipt-first and deadline-first searches. The reference was replayed separately.

| Outcome at this checkpoint | Supplier-contract records |
|---|---:|
| No receipt attachment identified on the bounded indicator pages | 15 |
| Item delivery requires an order trigger | 1 |
| No supported fixed or signing rule identified in the inspected table | 1 |
| Installation contract, goods scope unresolved | 1 |
| Newly verified quantity and deadline pair | 0 |

The observed end-to-end retention was **0/18**. Three records remained open to review. The group of 15 includes school furniture procurement 435194. Its published schedule calls for 20 student chairs and 20 desks within ten calendar days of signing. No acceptance attachment surfaced on the inspected pages. The quantities are tender-plan evidence until incorporated into a signed commitment, and there is no verified receipt. The contract search offers an awarded-supplier filter. The collector therefore treats a returned contract as a lead and requires evidence of actual acceptance. Final acceptance of one lot can coexist with unfinished obligations elsewhere in the agreement. [School furniture delivery plan](https://www.contrataciones.gov.py/licitaciones/convocatoria/435194-mobiliarios-escolares-1/pliego/1/seccion/suministros-requeridos-especificaciones-tecnicas.html)

For furniture and appliances **438764**, both document inventories yielded candidates. A reference to signing applied to a tax certificate. The actual item delivery cells specified five working days from the supplier's receipt of an order. This exposed a false positive and led to restricting deadline screening to deadline cells and duration language. No supplier acknowledgment was established. [Goods delivery plan](https://www.contrataciones.gov.py/licitaciones/convocatoria/438764-adquisicion-muebles-electrodomesticos-ad-referendum-2024-1/pliego/1/seccion/suministros-requeridos-especificaciones-tecnicas.html)

A separate follow-up on **454332** recovered version 2 of its supply plan. The delivery row requires the full order within **90 working days from dispatch of the purchase order**. Earlier reviewed sources C1 p.2 and E1 p.13 match 258 standard PCs, 20 workstations and 34 notebooks. The inspection did not establish the order dispatch date. This case remains quantity-only. Its acceptance establishes the goods accepted on 29 April 2025. [Supply plan](https://www.contrataciones.gov.py/licitaciones/convocatoria/1ef6eec2-7866-6eba-9a8f-5b82552e1982/pliego/2/seccion/suministros-requeridos-especificaciones-t%C3%A9cnicas.html) · [Contract](https://www.contrataciones.gov.py/api/proveedor-adjudicado/1efa782b-ce6f-691a-9ceb-f9bdec2dbd9f/files/3f62eda1-b34f-4a00-a5c3-5a0e380213a3/download) · [Acceptance bundle](https://www.contrataciones.gov.py/documentos/download/contrato_detalle_entregable/xBfYCW9S8rg%253D)

## Extraction, events and effort

On the two existing PDFs for **461580**, local OCR and line matching produced three candidate pairs. Inspection found a title-to-title match, a plausible five-desktop row, and a three-unit line incorrectly linked to the five-desktop receipt row. The manually inspected source documents support four matches. The automatic output alone is inadequate. The imported four lines share one acceptance event. Reimporting the reference left the count at four. The recorded date is formal acceptance, and physical arrival remains uncertain. [Reference evidence and page citations](PARAGUAY_DNCP_EXTENDED_FEASIBILITY_REPORT.md#strongest-new-verified-example-461580)

Medicines case **441376** remains a genuine partial-delivery example: 22,400 and 28,000 units against 50,400. The second receipt completes the cumulative quantity. Case **446987** includes an executed amendment correcting the unit for lot 2 lime to a 50 kg bag. The previous review verified three executed amendments in total. No additional executed amendment or genuine delay notice was verified in this batch. A warning clause or a difference between planned and acceptance dates cannot establish that someone actually issued a warning. [Partial delivery and amendment sources](PARAGUAY_DNCP_FEASIBILITY_REPORT.md)

The timed source recheck for 454332 took **14.7 seconds** to inspect previously located lines and confirm the trigger. This was assistant-operated elapsed time for a narrow repeat check. No student or independent human reviewer was timed. End-to-end human minutes per retained agreement remain unknown. For subsequent cases use the review timer during source retrieval, visual checks and adjudication, stop during breaks, and retain time spent on rejected cases as part of the cost.

## Running a bounded batch

Run from the repository root. Each invocation handles one portal result page and at most five contract records. The default is three. One process at a time writes the collection manifest. Re-running uses cached files, retries interrupted retrievals, and preserves review state. A failed partial transfer restarts at the file level. The fetcher waits at least 0.8 seconds between completed uncached requests, limits the size of HTML to 2 MiB and documents to 8 MiB, and caps a batch at 60 network attempts. A 350 MiB retained-cache ceiling remains in place. The collector inspects the main indicator page and at most the first and last order pages in addition to an explicitly supplied indicator URL. Absence on this subset is a screening result.

```bash
python3 scripts/dncp_targeted.py --term muebles --page 1 --limit 3
python3 scripts/dncp_targeted.py --plan 'https://www.contrataciones.gov.py/licitaciones/convocatoria/435194-mobiliarios-escolares-1/pliego/1/seccion/suministros-requeridos-especificaciones-tecnicas.html' --limit 2
python3 scripts/dncp_targeted_reference.py
python3 scripts/dncp_targeted_review.py summary
```

Use `--indicator` with an official contract indicator URL for receipt-first discovery. The deadline-first entry point currently accepts numbered tender slugs. UUID-based tenders can be reached via contract navigation. Use `--rescreen` to repeat an incomplete inventory check. Accepted signing or fixed-date patterns are only ranking rules. A reviewer must verify the exact incorporated version, whether the rule applies to the item, day-count convention, trigger date, signatories' roles and approved changes as of the event. A simple date in an unrelated table can still pass the automated filter.

When both inventories and a priority rule are present, the collector selects up to two links per role. Contract, receipt, amendment and warning candidates retain source URLs. It follows at most one modification detail for document inventory. Extraction covers up to 12 pages of native PDF text and tries local Spanish OCR on the first five low-text pages when the previously installed runtime is available. Line candidates store the original text, possible quantities, units, dates, page and line. Prices and item codes can look like quantities. OCR can split descriptions across rows. Verify values against the page image, especially on later pages outside the extraction window. Exact byte hashes flag repeated files, while identical events in different scans still require comparison of contract, lot, act number, date, items and quantities. An act, remittance and invoice covering the same shipment must not be summed. The ledger supports individual, cumulative, duplicate and uncertain events and does not automatically add their quantities.

The earlier four verified item records provide the JSON import example. Use `dncp_targeted_review.py start CONTRACT`, `stop CONTRACT` and `import FILE` for subsequent review. Give one act a stable event ID across all its lines. Preserve original and amended requirements separately and record the approval, effective date, affected item and document page before using a change. Agreement eligibility is a review decision. Automatic line proposals are never gold labels.

## Saved evidence and decision

Working files are under `data/processed/paraguay_dncp_targeted/`. The main acquisition manifest retained 102 successful HTML responses (about 1.9 MB) and one unsuccessful URL at the checkpoint. No new PDF was successfully collected from the screened cohort. The separate 454332 probe has its own source cache. The reference run reads the two original PDFs from their existing local location.

- `eligibility.json` contains contract-specific statuses, reasons, inventory URLs and bounded coverage.
- `acquisition.json` and `454332_probe.json` record retrievals and hashes. HTML, extracted pages and any future selected documents stay local.
- `reference_replay.json` contains the machine proposals. `reference_461580.json` and `review.sqlite` preserve the four reviewed pairs and the separate review clock.

**Do not expand to a national download.** The highest-value next batch starts with indexed final goods acceptance acts and crosses them with item-specific signing or fixed-date plans before opening PDFs. Give each procurement process one initial supplier slot so a single multi-supplier award cannot consume most of a batch. Once ten distinct retained agreements have been independently reviewed, report the number screened per retained case, full review minutes per retained case including rejections, product mix and warning/amendment coverage. The present figures cannot support a staffing estimate for 100 or a five-class evaluation.
