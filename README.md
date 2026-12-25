# DealProof AI

Aligning measurable goods delivery obligations in public procurement agreements with longitudinal execution evidence for auditable operational monitoring.

> **Research scope:** Alignment and monitoring of measurable goods delivery obligations (Colombia SECOP II primary, Paraguay DNCP fallback) — not supplier-risk prediction, future feasibility forecasting, or legal judgement. See [docs/RESEARCH_CONTEXT.md](docs/RESEARCH_CONTEXT.md).

## Repository Layout

- `configs/` — Non-secret configuration templates
- `docs/` — Research context, architecture, dataset specification, feasibility reports, and progress log
- `src/dealproof/` — Core modular monolith package:
  - `schemas/` — Typed Pydantic models (`Agreement`, `Obligation`, `Evidence`, `Amendment`, `SourceRef`, `State`)
  - `adapters/` — Source adapters (DuckDB/SQL + Python) with raw locators
  - `preprocessing/` — Identifier, date, quantity, unit normalization, and snapshot/duplicate flags
  - `extraction/` — Authoritative contractual obligation extraction
  - `retrieval/` — Agreement-scoped candidate retrieval (BM25 + multilingual embeddings)
  - `features/` — Six feature groups (semantic, temporal, party, event type, quantity, amendment context)
  - `alignment/` — Relation classification and uncertainty estimation
  - `graph/` — Agreement Execution Graph (`NetworkX MultiDiGraph`)
  - `state/` — Pure deterministic as-of-$T$ state engine
  - `api/` — FastAPI + Pydantic endpoints
  - `evaluation/` — Agreement-grouped splits, baselines, metrics, and ablations
- `scripts/` — Data audit, recovery, pilot, and evaluation scripts
- `tests/` — `unit/`, `integration/`, and sanitized synthetic `fixtures/`
- `app/` — Minimal Streamlit UI (deferred until data and schema gates pass)
- `data/processed/` — Ignored derived outputs
- `artifacts/` — Ignored models, manifests, and evaluation artifacts

## Environment Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-audit.txt
export DEALPROOF_DATA_DIR='/home/ubuntu/data/secop_validation' # Change to your data directory
```
