# Skill examples

Two complete, regenerable worked examples live at the repository root:

- [`examples/network_flow_rl/`](../../../examples/network_flow_rl/) — *"Should RL replace or augment classical optimization for real-time network flow control?"*
- [`examples/ai_jobs_policy/`](../../../examples/ai_jobs_policy/) — *"Should governments tax or slow AI-driven automation to protect jobs, or let labor markets adjust?"*

Each shows all six stages for a five-lens Council Mode run, explicit
contradictions, evidence/source artifacts, and an inconclusive-but-useful brief.
Quality gate verdicts differ per run — `STRUCTURAL_PASS_WITH_CAVEATS` for
`ai_jobs_policy`, `REVISE` for `network_flow_rl` — check each run's own
`06_quality_gate.json` for the current verdict. Treat retrieval/tool claims as
run-specific: check `run_manifest.json`, source artifacts, and the quality gate
before copying wording.

## Invocations to try

```text
Use Storm Council to prepare a decision brief on whether to migrate a monolith to microservices.
Use Storm Council in council mode to evaluate adopting an LLM for clinical triage support.
Use Storm Council in hub-and-spoke mode to compare Postgres and SQLite for an embedded analytics product.
```
