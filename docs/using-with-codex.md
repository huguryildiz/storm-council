# Using with Codex

Storm Council ships as both a Claude Code plugin and a Codex plugin. The
six-stage method lives in
[`skills/storm-council/SKILL.md`](../skills/storm-council/SKILL.md), the five
lens charters live in [`agents/`](../agents/), and the local scripts
(`scripts/verify.py`, `scripts/render_report.py`, `scripts/metadata_adapters.py`,
`scripts/benchmark.py`) are pure Python standard library. Nothing in the core
artifact loop is Claude-Code-specific.

## Plugin install

From a local clone, Codex can discover the repo-local marketplace at
`.agents/plugins/marketplace.json`. Start Codex in this repository, open the
plugin browser, choose the **Storm Council Local** marketplace, install
`storm-council`, then start a new thread and ask Codex to use Storm Council.

You can also use the repository directly without installing the plugin:

1. Clone the repository and open it in your Codex workspace.
2. Point Codex at the workflow definition — `skills/storm-council/SKILL.md` is
   the source of truth for the six stages, and `agents/*.md` are the five lens
   role charters. Ask Codex to follow them in order.
3. Let Codex write the stage artifacts (`01_decision_frame.md` …
   `report_data.json`) into an output directory, exactly as SKILL.md describes.
4. Run the deterministic tooling yourself — it is agent-agnostic:

   ```bash
   python3 scripts/verify.py <output_dir> --write
   python3 scripts/render_report.py <output_dir>/report_data.json -o <output_dir>/storm_council_report.html --layer report
   ```

## What is and isn't supported

- **Supported under any agent:** the full six-stage method, the contradiction
  ledger, the deterministic quality gate, sealing, recheck, and HTML rendering —
  all driven by prompts and stdlib Python.
- **Codex supported:** repo-local plugin metadata lives in
  `.codex-plugin/plugin.json`, with marketplace metadata in
  `.agents/plugins/marketplace.json`.
- **Claude Code only:** Claude's `/plugin marketplace add` and `/plugin install`
  commands, and the `storm-council:<lens>` subagent dispatch syntax that
  SKILL.md and the stage prompts use for parallel lens contexts — that is Claude
  Code plugin-subagent naming. Under Codex, run the lenses sequentially in one
  context using `agents/*.md` as role charters, and record
  `dispatch_mode: single_context` in `run_manifest.json` instead of
  `independent_subagents`.
- **Retrieval** is optional and environment-dependent under either agent. Record
  the tools that actually returned evidence and mark unavailable evidence
  honestly — never invent citations.

The `network_flow_rl` example's evidence plan notes that its run happened in a
Codex session, so the artifact bundle is not tied to a single agent.
