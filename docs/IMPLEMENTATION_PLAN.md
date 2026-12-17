# Step-by-step development plan

Use this as a sequence of small, verifiable work packages. Before every phase, Codex should inspect existing files, state a short plan, explain concepts in simple English, make the smallest reasonable changes, run tests, and summarize results with commands. Stop at blockers rather than creating fake data/results. The student should understand each component for the viva.

## 0 — Environment and safety
Check Python, Git, disk and RAM; review existing repo; use a virtual environment. Do not overwrite code/config. Record the dataset path in a local environment variable `DEALPROOF_DATA_DIR` (not secret) and ignore raw data, derived restricted data, venv, model artifacts and credentials. Create a minimal test runner and README. Do not install dependencies without reviewing the existing environment.

Example local setup (adapt to repo):
```bash
cd ~/personal/projects/dealproof-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install duckdb pytest
export DEALPROOF_DATA_DIR='/media/prabath/E67819907819609B/uni/5th year/FYP/datasets'
```
Verify ethics acceptance and actual IPD requirements before data work that requires it.

**Prompt:** Read AGENTS.md and all docs. Inspect current repo, Python and disk capacity. Set up only the minimum environment needed for a read-only dataset audit; do not change raw files. Explain how to reproduce.

## 1 — Data audit (first priority)
Follow DATASET_SPECIFICATION. Confirm five file identities and row counts, parse failures, source counts if available, missing keys, actual match overlap, contract types, receipt types, event/quantity/date/description coverage, duplicates and amendments. Do not silently use `ignore_errors=true`. If source count unavailable, mark completeness unconfirmed. Count unique IDs and use semi-joins before joining large tables. DuckDB example to adapt after headers and dialect validated:
```sql
-- Example only; replace path with verified name, keep raw CSV read-only.
SELECT "Tipo de Ejecucion", count(*) AS n
FROM read_csv('/path/execution.csv', header=true, all_varchar=true)
GROUP BY 1 ORDER BY 2 DESC;
```
Use parameterized Python APIs where possible; quote path with spaces, use a user-approved temp directory with enough space, and never log sensitive columns. Do not ingest unnecessary data. Report item/contract eligibility and reasons for failure. Verify original obligation sources separately from receipt records; retrieve targeted documents if required. If 150 MB contracts export is incomplete, use official targeted retrieval for receipt IDs or redownload only if justified.

**Prompt:** Perform the read-only audit described in DATASET_SPECIFICATION, with exact counts and a redacted sample of matched goods delivery cases. Show command/results and whether a true obligation-to-evidence pilot is feasible. Do not train or label yet; separate confirmed fields from semantics requiring verification.

**Gate:** Verified joinability, enough independent obligations/receipt records and defensible event semantics. Otherwise narrow scope or explore fallback with supervisor.

## 2 — Adapter and common schema
Create typed Agreement, Obligation, Evidence, Amendment and SourceRef schemas. Map verified header strings exactly. Preserve raw record reference and original Spanish; normalize dates/units with documented choices. Store nullable facts and quality flags. Use small redacted Parquet/DuckDB tables; write to processed path, never raw files. Test header changes, bad IDs, invalid dates, missing quantity, unknown units.

**Prompt:** Implement one SECOP adapter using the audit findings. Define typed models and safe transformations. Add unit tests with synthetic fixtures; do not infer missing obligations or sum receipt snapshots. Explain mapping and expected outputs.

## 3 — Pilot and annotation
Build agreement-level pilot sampling and an exclusion report. Establish independent contractual obligation source and candidate evidence from same agreement; keep real references. Document relation definitions and time T. Manually annotate gold pairs, keep rationale, review status and guideline version. Include hard negatives; avoid using matching ID as sole ground truth. Do not publish raw sensitive data. Review ambiguous cases and class counts; only proceed if labels are reliable.

**Prompt:** Create a small candidate-pair export and annotation template with redacted source locators and fields. Keep gold label blank until reviewed. Produce class/case counts once the student supplies annotations. Identify ambiguous events and duplicate risks.

## 4 — Splits and baselines
Group by agreement, e.g. 70/15/15 if enough groups/classes; otherwise grouped cross-validation with caveats. Assign before fitting any corpus-dependent transformer/threshold, dedup across splits, freeze test set. Implement BM25, embedding similarity and structured rules, including exact item-key baseline where possible. A retrieval/ranking baseline is not directly a five-class classifier: define comparable link precision/recall/F1 or common relation assignment strategy transparently. Measure candidate retrieval recall independently so missing candidates count as missed links. Fit/tune only on train/validation.

**Prompt:** Implement agreement-grouped reproducible splits and simple baselines with a common evaluation interface. Test that IDs and duplicate records cannot leak. Produce validation metrics only; leave test untouched.

## 5 — Feature engineering and classifier
Compute six feature groups using only pre-label available inputs. Use frozen multilingual encoder initially, cosine similarity and structured feature vector. Encode categorical fields and missingness consistently. Train XGBClassifier only if class distribution and independent agreement count permit; compare simpler supervised baseline and rule system. Tune modest parameters (tree depth, rounds, learning rate, regularisation) on validation; use grouped split. Avoid training a large model; record version, seed and features. Class imbalance and small dataset may require more annotations, class weighting or narrower task. Do not claim 100–200 pilot pairs sufficient. Assess uncertainty/abstention and calibration where data supports it.

**Prompt:** Build testable feature extraction and candidate model training from reviewed labels and fixed group splits. Check data leakage, class coverage and training size; if insufficient, report and recommend fallback. Save model and manifest only after valid training.

## 6 — Graph and deterministic rules
Represent typed links, source provenance, status revisions and approvals. Apply only validated events available by T. Handle incremental/cumulative semantics, cancellation, duplicates, compatible units, missing records, amendments and conflicting evidence. Separate relation output from cumulative state; use rule-based state, not ML guessing. Test synthetic 500-laptop scenario with partial receipt, delay, approved amendment, final receipt, unrelated record, duplicate and missing evidence. Demonstrate a real verified case separately.

**Prompt:** Implement graph and pure state functions with source references and temporal cutoff. Include edge-case tests; mark unknown evidence instead of inventing a state. Explain why each state follows from the evidence.

## 7 — Integration and UI
Expose normalized case selection, candidate labels/scores, evidence trace and as-of status through a local interface. Start with minimal Streamlit, FastAPI if appropriate; display uncertain/review-needed states. Do not expose bank or personal IDs. Add integration tests, error handling and reproducible launch instructions.

**Prompt:** Integrate the verified pipeline into the minimal IPD UI/API. Use real approved redacted case examples, clearly label synthetic examples, and show provenance. Run the end-to-end tests and document setup.

## 8 — Research evaluation
- RQ1: report link precision, recall, F1 and candidate recall; relation macro-F1 plus per-class precision/recall, support and confusion matrix. Specify thresholds and matching protocol. Evaluate each baseline on the same candidate/test cases.
- RQ2: independently annotate reference status at specified time T, compare same state logic with/without explicit links (define baseline and avoid unfair advantage); report status accuracy, evidence-link correctness and trace completeness. Missing evidence/unknown cases need predefined handling and denominators.
- Ablations: remove semantic, temporal, party, quantity, event type or amendment signal as justified. Compare full and ablated on identical splits, retrain/tune consistently. Ablation isn't proof of causality. Record error types and limitations.
- Report uncertainty, ideally agreement-cluster bootstrap confidence intervals when enough groups; avoid misleading precision from tiny samples. Freeze model/test before final metrics. Record data hash, annotation version, split seed, code commit, config and encoder/model versions.
- If no robust result, state it plainly and explain fallback. Results need not beat baselines for research to be valid.

**Prompt:** Evaluate the frozen system fairly against baselines using held-out agreements, as-of times and independent gold references. Provide reproducible metric tables, error analysis, limitations and no fabricated performance.

## 9 — IPD rehearsal and progress
Follow IPD_SCOPE. Keep a short demonstration backed by sources and tests. Update DEVELOPMENT_PROGRESS with actual dates, decisions, commands/results, what failed and next work. Confirm official rubric and ethics status. Protect the core alignment research if time is limited.
