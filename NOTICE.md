# NOTICE

## Attribution

Storm Council is **inspired by** research-first knowledge-curation systems such
as [Stanford OVAL's **STORM** (*Synthesis of Topic Outlines through Retrieval
and Multi-perspective Question Asking*)](https://github.com/stanford-oval/storm).
The conceptual debt is to the broader idea of multi-perspective inquiry grounded
in retrieval and bounded deliberation.

## Non-affiliation

Storm Council is **independently developed** and is **not affiliated with,
endorsed by, or derived from**:

- Stanford University or Stanford OVAL,
- the STORM project,
- Anthropic or Claude Code,
- YouMind,

or any other organisation. The name "Storm Council" is an **homage** to that
research lineage, not a claim of affiliation, endorsement, or shared provenance.

No text, prompts, diagrams, headings, code, or examples were copied from those
sources. The workflow, prompt templates, role charters, schemas, examples, and
documentation in this repository were written independently.

## Bundled agent files

The five research lens subagents in `agents/` (`academic`, `economist`,
`historian`, `practitioner`, `skeptic`) are original works written for this
project. They reference no third-party content and carry no separate license
beyond the Apache 2.0 license that covers this repository.

## Example runs notice

The two bundled example runs (`examples/network_flow_rl/`, `examples/ai_jobs_policy/`)
were produced with live retrieval tools, not a mock adapter — check each run's
`run_manifest.json` for the `retrieval_tools_used` it actually recorded. They are
still illustrative of the workflow's *output shape*, not a guarantee that any
individual claim is currently accurate: sources age, and a quality-gate verdict
of `REVISE` or `STRUCTURAL_PASS_WITH_CAVEATS` (see each run's `06_quality_gate.json`)
means open issues remain by design. Verify anything you rely on independently.

## Dependencies

The `scripts/verify.py` and `scripts/render_report.py` scripts use the Python
standard library only — no third-party packages, no network requests, no LLM
calls, no API key.

## License

Storm Council is licensed under the Apache License, Version 2.0. See
[`LICENSE`](LICENSE).
