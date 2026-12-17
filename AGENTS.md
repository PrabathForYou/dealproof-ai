# DealProof AI — Codex project instructions

## Purpose
This repository implements Prabath Abeysinghe's BEng (Hons) Software Engineering final-year project (6SENG010C, University of Westminster / IIT). The research is **alignment and monitoring, not future feasibility prediction**. Help the student understand, implement and defend each decision; do not claim work or research results that have not been produced.

## Read these documents before changing code
- `docs/RESEARCH_CONTEXT.md` — research scope, gap, aim, questions, hypotheses and contributions.
- `docs/SYSTEM_ARCHITECTURE.md` — modular design, training and inference, state engine and API.
- `docs/DATASET_SPECIFICATION.md` — data locations, field mappings, evidence and annotation protocol.
- `docs/IPD_SCOPE.md` — recommended minimum prototype and demonstration criteria.
- `docs/IMPLEMENTATION_PLAN.md` — ordered work packages, checks and prompts.
- `docs/DEVELOPMENT_PROGRESS.md` — verified findings, pending validation and decision log.

## Non-negotiable rules
1. Keep the research focused on public procurement **measurable goods delivery obligations** and their own longitudinal execution evidence. Do not turn it into supplier-risk prediction, generic contract analysis or legal judgement.
2. Never manufacture missing contract clauses, receipt events, amendments, labels, metrics, references or results. Clearly label synthetic examples; never mix them into empirical results.
3. Raw datasets are read-only. Do not modify, delete, overwrite, move or upload them. Do not commit datasets or personal information to Git. Select only necessary columns; omit national IDs, bank details, personal addresses and unnecessary names. Preserve source record IDs, provenance and original Spanish where relevant. Do not send raw rows to external AI services.
4. The local data directory is `/media/prabath/E67819907819609B/uni/5th year/FYP/datasets`. It is about 13 GB based on a user-supplied listing. ChatGPT has not verified the full local files. Use DuckDB or streaming reads; do not load all files into RAM. Check disk space for temporary files before generating derived data. Write derived outputs under the repository's ignored `data/processed/` or a user-approved location.
5. Verify headers, exact join keys, values, timestamps and field semantics before assuming mappings. An agreement-level join does not prove an obligation-level match. Never treat a payment or a percentage progress record as direct proof of physical delivery. Never interpret missing evidence as proof that nothing was delivered.
6. Use manually reviewed gold annotations. Split whole agreements between train/validation/test; use only information available by the target time. No test tuning, future snapshots, label-derived features or repeated rows across splits. Separate event relation from cumulative state.
7. Prefer a small, testable modular monolith. Proposed choices: Python, DuckDB, Pydantic, FastAPI, pre-trained multilingual Sentence Transformer, BM25, candidate XGBoost, NetworkX, deterministic rules, Streamlit IPD UI. Confirm choices with data and experiments rather than treating them as fixed.
8. Use **trunk-based Git** (`main` as the single trunk, with small, tested changes committed directly or via short-lived branches merged quickly back to `main`) and prefix commit messages by change type (e.g., `feature:`, `bug:`, `deployment:`), tests, data/model/config versions, stable random seeds and a research decision log. Do not overwrite existing repository files without checking their contents; reconcile conflicting instructions with the student. Explain each change and how to test it. Do not claim a result without the command/output or source supporting it.
9. Ethics acceptance and official IPD requirements must be verified with the student/supervisor. Current scope uses historical public procurement data, no human participants or live legal decisions. No activity requiring ethics approval before required approval is in place.

## First task — do this before implementing features
Read `docs/DATASET_SPECIFICATION.md` and `docs/DEVELOPMENT_PROGRESS.md`. Inspect the five local exports without editing them. Check filenames/header signatures, file sizes, parse integrity, actual row counts, source counts if verifiable, unique IDs, join overlap, goods/supply type values, receipt rows, meaningful descriptions, quantities, units, expected/actual dates, timestamps, cancellations, repeated snapshots, and amendment approval/scope. Build a tiny anonymized report of real matched cases and distinguish verified facts from unresolved semantics. Determine whether original contractual sources are necessary to reconstruct obligations independently of actual delivery evidence. Do not train a model before the feasibility and annotation gates pass. Report blockers and recommended next steps. See work package 1 in the implementation plan.
