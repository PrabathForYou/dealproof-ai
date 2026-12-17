# Interim Progress Demonstration scope

This is the recommended technical scope based on the research proposal and conversation, **not a verified official IPD rubric**. Obtain the actual brief and confirm supervisor expectations, ethics acceptance and dates before committing milestones.

## Minimum viable prototype
- Colombia SECOP II only; measurable goods delivery obligations only. Data gate: verified matching agreement, authoritative obligation, usable item identity, quantities/units, dates, evidence provenance, and valid execution events.
- One functioning adapter and normalized data schema. Report actual pilot counts, completeness, rejected cases and duplicate policy. Use a subset of real cases; no requirement to ingest all 13 GB into the app.
- Documented manual extraction/annotation process and first gold pairs; initial classifier only if class coverage and grouped split support it. Show baseline and transparent preliminary results, or clearly report inability to train and demonstrate a rule baseline. Do not fake a trained model.
- Candidate retrieval, six feature groups (mark unavailable ones), initial relation classification, NetworkX graph and deterministic status engine with source links and uncertainty.
- Simple UI: select a real agreement/obligation and time T, display accepted/rejected candidate links and provenance, quantities, deadline, state and warnings. Streamlit suggested; FastAPI if feasible.
- Automated tests for normalization, join integrity, feature extraction, duplicate/cancelled evidence, amendment scope, temporal exclusion, state calculation, and end-to-end case. Include evaluation reproducibility.

## Definition of done
1. Show at least one fully verified real contract-item-evidence case end to end with source trace, and more diverse real cases if obtainable. A synthetic example may separately demonstrate controlled edge cases, never substitute for real feasibility evidence.
2. Report independent obligation source, raw source keys, event semantics and data-quality counts; uncertainty is visible.
3. Demonstrate one correct positive and hard negative link, a partial/satisfied state, and a valid amendment if available. If a real case lacks a relevant approved amendment or delay notice, use an explicitly synthetic fixture and disclose class scarcity.
4. Run an initial grouped evaluation if enough independent cases exist; report class counts, baseline metrics, split policy and limitations. No invented scores or arbitrary accuracy target.
5. Provide runnable commands, small Git commits, config/version manifest and test results. Demonstrate what works, explain incomplete parts and plan next iteration.

## Deferred until final project
Multiple-country support, broad contract categories, production authentication/notifications, React redesign, cloud infrastructure, huge-scale graph store, autonomous legal analysis, LLM fine-tuning and full production deployment. No feasibility forecasting. Full benchmark expansion, model tuning and comprehensive ablations may follow IPD depending on the official assessment expectations.

## Demo order
Explain problem and research question; show real data gate report; select contract and independent obligation source; show candidate records, relation and uncertainty; show graph and current/as-of state with exact references; show preliminary baseline/evaluation and limitations; explain next steps. Be ready to explain why a contract join is not enough for obligation alignment, why payments aren't receipts, how duplication and amendments are controlled, and why splitting by agreement prevents leakage.
