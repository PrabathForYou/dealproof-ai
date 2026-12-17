# Research context

**Project:** DealProof AI — aligning delivery obligations in public procurement agreements with real execution evidence, for monitoring that can be audited.
**Student:** Prabath Abeysinghe | IIT 20223163 | UoW W1986660 | BEng (Hons) Software Engineering | 6SENG010C | Supervisor: Thariq Hamad.

## Problem
An agreement states what should happen. Execution records show what actually happened. Public procurement agreements can contain measurable delivery obligations, while receipts, progress records, approved changes and other evidence are stored separately. The evidence may not be explicitly connected to the specific obligation, requiring manual reconciliation and making operational status difficult to audit.

## Research gap and novelty
Proposed gap: There is limited empirical evaluation of methods that explicitly align measurable delivery obligations in public procurement agreements with longitudinal execution evidence for auditable obligation-level monitoring.

Proposed novelty: explicit structured alignment between one measurable delivery obligation and its real execution evidence, using semantic, temporal, party, event type, quantity and amendment-context signals. The novelty is the evaluated alignment mechanism, not the use of embeddings, LLMs, extraction, graphs, or XGBoost on their own. The claim is provisional; deep-read closest literature and document comparison. Do not claim that no prior work exists. The proposal identifies contract NLP (CUAD, ContractNLI, ContractEval), structured/temporal reasoning (COMPACT, Time as Structure), procurement analytics and delay-risk research as related work. Verify each source and claim before citing; the deck's abbreviated reference list is not an authoritative bibliography.

## Aim and research questions
Aim: Design, implement and evaluate a reusable framework that links measurable delivery obligations in public procurement agreements to longitudinal execution evidence and maintains an auditable obligation state.

- RQ1: How accurately can structured alignment link measurable delivery obligations to execution evidence, compared with lexical, embedding-similarity and simpler structured baselines?
- RQ2: Do explicit obligation–evidence links improve the accuracy and auditability of delivery-obligation status?
- H1: Structured signals improve held-out alignment performance over the strongest baseline.
- H2: Explicit links improve status accuracy and provide complete source traces.

Hypotheses are to be tested, not guaranteed. Negative or inconclusive results are valid if reported transparently.

## Objectives and contributions
1. Verify data feasibility and construct a reusable representation from genuine agreements and evidence.
2. Create a documented gold annotation benchmark of obligation–evidence pairs.
3. Implement candidate retrieval and structured relation classification.
4. Implement Agreement Execution Graph and deterministic state engine.
5. Compare with BM25, semantic similarity and structured rules on held-out agreements.
6. Evaluate status accuracy, evidence-link correctness, trace completeness, and feature ablations.

Contributions: reusable structured alignment framework; graph and state model; labelled benchmark; controlled empirical comparison. Scope: goods/supply delivery obligations with measurable item quantities and due dates. Colombia SECOP II primary, Paraguay DNCP optional fallback only if justified. Same agreement's records support its state; different historical agreements are training/evaluation cases, not evidence for a new agreement.

## Example (synthetic — never report as dataset evidence)
Agreement A: deliver 500 laptops by 30 June. Receipt R1: 300 accepted on 12 June. Delay notice N1: 20 June. Approved extension M1: 28 June changes deadline to 31 July. Receipt R2: remaining 200 accepted on 25 July. A printer-maintenance invoice concerns a separate obligation.

R1 partially satisfies; N1 threatens if explicitly relevant; M1 modifies if approved and applicable; R2 completes the cumulative requirement. Distinguish per-record quantity contribution from cumulative state. Under the proposed event-level annotation rule, R2's 200 alone is a partial contribution, while the cumulative state becomes satisfied. If the team instead defines `satisfies` in cumulative context, it must specify and evaluate this consistently using only prior available evidence; do not silently mix the definitions. The invoice is unrelated to this delivery obligation. Final state: 500/500, amended deadline 31 July, fulfilled on 25 July assuming valid evidence. Retain provenance, timestamps, uncertainty, and a trace of state changes.

## Stakeholders and requirements
Procurement managers, receiving teams, auditors/reviewers; suppliers are affected parties. No live deployment or autonomous decisions in research scope.
- FR1: ingest agreement and dated evidence.
- FR2: represent supplier/buyer, item, quantity, date, conditions and source reference.
- FR3: link candidate evidence and classify its relation.
- FR4: apply verified approved changes and calculate status as of time T.
- FR5: trace every reported status to agreement/obligation and execution evidence.
- NFR: reproducibility, traceability, visible uncertainty, data minimisation, reliable error handling, accessible review UI.

Operational monitoring only; no legal breach, liability, enforceability or recommendations about suppliers. Restrict claims to evaluated data/language/task. The core research is not a forecasting system.
