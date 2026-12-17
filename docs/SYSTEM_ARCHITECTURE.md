# System architecture (proposed)

Use a modular monolith rather than microservices. Separate the offline data/research pipeline from application inference. Each module has a clear typed interface and unit tests; avoid building unnecessary UI until data feasibility is established.

## Flow A — offline training and experiments
Raw exports → DuckDB inspection/filtering → verified source adapter → normalized obligations/evidence/amendments → candidate generation → independent human labels → group split by agreement → feature computation and baseline/model fitting on training only → validation tuning → frozen held-out test → save model, feature schema, metrics and dataset/version manifest.

## Flow B — application inference
Select an agreement and target time T → read normalized obligation(s) and records available by T → retrieve candidate records from that agreement → compute six feature groups → trained classifier predicts relation and uncertainty → review/reject ambiguous links → graph records accepted links and provenance → deterministic state rules calculate status → API and basic UI expose evidence trail. Historical agreements teach the classifier; they are not evidence for a new agreement. An unknown link does not become a confirmed delivery.

## Module boundaries
| Component | Responsibility / candidate tools |
|---|---|
| Source adapter | DuckDB/SQL + Python; map source headers, retain raw locators, validate schema. |
| Preprocessing | Normalize identifiers, dates, quantities, units and source text; distinguish missing from zero; detect invalid/snapshot rows. |
| Obligation extraction | Use independent authoritative contractual item/clause source; begin with manually verified structured extraction; don't claim automated PDF extraction unless evaluated. |
| Candidate retrieval | Agreement-scoped candidates using BM25 and multilingual embeddings; compare exact item-key rules if reliable. |
| Features | Compute consistent numeric and categorical signals; missing indicators and time-aware context. |
| Classifier | Candidate XGBClassifier; train using manual labels. Simpler logistic regression/tree/rules fallback if data is sparse. |
| Graph | NetworkX MultiDiGraph; typed edges with evidence IDs, dates, relation and provenance; separate evidence from inference. PostgreSQL persistence for final system if necessary. |
| State engine | Pure deterministic functions, given vetted links, evidence validity and target time; no LLM guesses. |
| API | FastAPI and Pydantic typed request/response schemas. |
| UI | Streamlit IPD review and status view (suggested); React deferred unless needed. |
| Evaluation | Scikit-learn metrics, grouped splits, retrieval recall, classification and status evaluation, ablations. |

## Six feature groups
- Semantic: cosine similarity of original Spanish obligation and evidence embeddings; suggested pre-trained multilingual `paraphrase-multilingual-MiniLM-L12-v2` (evaluate suitability). Lexical BM25 comparison. High semantic similarity does not prove identical item.
- Temporal: expected/actual date relative to effective deadline, age, sequence and availability; explicit missingness. Never exclude late events just because outside delivery window.
- Party: verified supplier/buyer consistency where independent evidence supports it. If inherited from same contract ID, document that this may be constant and uninformative; don't invent party data.
- Event type: receipt, amendment, delay, other; encode categories. Beware trivial label shortcuts; compare structured rules fairly.
- Quantity: effective requirement and observed accepted quantity, ratio/difference if units compatible and denominator positive; handle nulls/cancelled records/snapshots. Don't compute label-derived future cumulative quantities.
- Amendment context: verified approval, affected obligation, revision dates and changes available by T; use only information independent of gold label. Unverified scope remains unknown.

## Graph and state rules
Nodes: Agreement, ObligationRevision, Evidence, Amendment, StatusSnapshot. Edges: contains, candidate_link, verified_relation (with type), amends, derived_from, supports. Represent many-to-many candidates explicitly. Each source reference should point to the exact record/clause. Store prediction vs accepted/reviewed link separately. Edges may include score, model version and review rationale. No legal conclusion.

State inputs: effective required quantity/deadline at T, validated compatible units, distinct confirmed accepted receipt events available by T, applicable approved amendments. Resolve version ordering and avoid double-counting. For cumulative snapshots, do not add totals; select appropriate revision based on documented semantics. For incremental events, sum only deduplicated valid events. If unknown or contradictory, return insufficient evidence/needs review, not zero. If known accepted total meets requirement, mark satisfied and track completion date/timeliness separately; partial if positive but below requirement; overdue/incomplete only if deadline elapsed and evidence sufficiently complete; otherwise unknown or pending. Delay notice flags risk, not legal breach. Amendments apply only to affected obligations from verified effective date and known time. Cancelled/draft amendments never change state. Expose calculations and trace, not just status.

## Suggested implementation details
Use Python environment, requirements lock and versioned configs. Install only needed dependencies; start DuckDB, pandas for small subsets, Pydantic, pytest, scikit-learn, sentence-transformers, rank-bm25 and xgboost after data gate, NetworkX, FastAPI, uvicorn, Streamlit. Use deterministic random seeds and pinned versions. Do not install large models or packages before checking environment and available disk/RAM. Example API endpoints (proposed): `GET /agreements`, `GET /agreements/{id}/obligations`, `GET /obligations/{id}/evidence`, `GET /obligations/{id}/state?as_of=...`, `POST /align` for local demo inference. Validate IDs and output redacted source locators. Persist normalized tables and experiments with DuckDB/Parquet initially; no need for production DB at IPD. PostgreSQL is a proposed final choice. Save trained model separately with feature contract, parameters, model/encoder version and training split manifest; never fit on application inference requests.

## Suggested repo layout (adapt existing repository first)
```
AGENTS.md
README.md
configs/
docs/
src/dealproof/{adapters,schemas,preprocessing,extraction,retrieval,features,alignment,graph,state,api,evaluation}/
scripts/{inspect_data,build_pilot,annotate,train,evaluate}.py
tests/{unit,integration,fixtures}/
app/                  # small Streamlit UI
data/processed/        # ignored
artifacts/             # ignored models and reports as appropriate
```
No raw CSVs in the repository; set path via environment/config. Use sanitized synthetic fixtures for unit tests only.
