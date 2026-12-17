# Start here — install the DealProof Codex context pack

This pack is repository-specific guidance, not a copy of the entire ChatGPT conversation. It includes research context, proposed architecture, datasets and an implementation roadmap. The first task is a local read-only data audit.

1. Extract the ZIP somewhere safe. It contains `AGENTS.md`, this file, and the `docs/` folder. Copy them into `~/personal/projects/dealproof-ai` without replacing any existing files blindly. If `AGENTS.md` already exists, merge its instructions with these and resolve conflicts first.
2. From the repo root, start Codex:
```bash
cd ~/personal/projects/dealproof-ai
codex --sandbox read-only
```
3. Give Codex this prompt:

> Read AGENTS.md and the linked docs. You are helping me implement my DealProof AI FYP. Start with the read-only dataset feasibility audit in work package 1. My five large CSVs are in /media/prabath/E67819907819609B/uni/5th year/FYP/datasets. Identify and verify the files, actual counts, completeness, exact join keys, usable goods delivery obligations and execution records, duplicates, and amendment validity. Use memory-efficient processing and omit personal data. Report results and blockers; do not modify original files, train a model or claim success without evidence.

4. Review what Codex found. If the session needs access outside its sandbox, allow only the specific read operation you trust, not unrestricted filesystem access. Once you agree on the audit, move to implementation with suitable permissions limited to the project repo. Record verified outcomes in `docs/DEVELOPMENT_PROGRESS.md` and share a redacted summary in ChatGPT as needed.

No local files have been renamed, changed, or inspected by this context-pack creation. The included sample findings were checked from uploaded copies. All full-export findings remain pending.
