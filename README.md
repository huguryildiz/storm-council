<!-- markdownlint-disable MD033 MD041 -->

<p align="center">
  <img src="assets/logo.png" alt="Storm Council" width="132">
</p>

<h1 align="center">Storm Council</h1>

<p align="center">
  <strong>Contradiction-aware research workflow for decision support</strong><br>
  <sub>Frame the decision. Gather evidence. Preserve disagreement. Verify the artifacts. Render the brief.</sub>
</p>

<p align="center">
  <a href="https://claude.ai/code"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude_Code-plugin-111827?style=for-the-badge&logo=claude&logoColor=D97757&labelColor=111827"></a>
  <a href="docs/using-with-codex.md"><img alt="Codex compatible" src="https://img.shields.io/badge/Codex-compatible-111827?style=for-the-badge&logo=openai&logoColor=10A37F&labelColor=111827"></a>
  <a href="skills/storm-council/SKILL.md"><img alt="Five research lenses" src="https://img.shields.io/badge/5_lenses-council_mode-111827?style=for-the-badge&logo=googlescholar&logoColor=4285F4&labelColor=111827"></a>
  <a href="docs/verification-and-provenance.md"><img alt="Deterministic verifier" src="https://img.shields.io/badge/verifier-stdlib-111827?style=for-the-badge&logo=python&logoColor=FFD43B&labelColor=111827"></a>
  <a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/license-Apache_2.0-111827?style=for-the-badge&logo=apache&logoColor=D22128&labelColor=111827"></a>
</p>

<p align="center">
  <a href="docs/quickstart.md">Quickstart</a>
  · <a href="docs/examples.md">Examples</a>
  · <a href="docs/output-bundle.md">Output bundle</a>
  · <a href="docs/CLAIMS_VS_IMPLEMENTATION.md">Claims audit</a>
  · <a href="NOTICE.md">Notice</a>
</p>

---

Storm Council turns one decision question into a source-linked, contradiction-aware
research bundle. It runs inside Claude Code as a plugin skill: five functional
research lenses, structured claim/evidence records, an explicit contradiction
ledger, a deterministic quality gate, and a self-contained HTML report.

It is for decisions where a clean answer would be suspicious: contested evidence,
tradeoffs, architecture choices, policy questions, risk reviews, and research
direction calls.

## 🌀 How it Works

<p align="center">
  <img src="assets/workflow.svg" alt="Storm Council six-stage workflow: Decision Frame, Perspective Scan across five lenses, Evidence Plan, Claims and Sources, Contradiction Ledger with a bounded Council Mode cross-examination loop, Synthesis, Adversarial Review, and Render Report, producing storm_council_report.html, the quality gate, and an optional provenance seal." width="100%">
</p>

---

## ✅ What It Does

| Layer | Output |
| --- | --- |
| 🧭 Frame | Scope, stakeholders, exclusions, acceptance criteria |
| 🧠 Lenses | Practitioner, academic, skeptic, economist, historian |
| 🔎 Evidence | `C-###` claims, `S-###` sources, `E-###` evidence records |
| ⚖️ Contradictions | `X-###` conflicts and Council Mode deliberation |
| 🧾 Synthesis | Findings, options, argument map, decision brief |
| 🛡️ Verification | Quality gate, optional seal, optional recheck |
| 📦 Report | `storm_council_report.html` |

Storm Council does not force consensus. Open contradictions remain visible and
are carried into the final brief.

## 🚫 What It Does Not Do

Storm Council is not a truth engine, guaranteed fact-checker, autonomous
decision-maker, or multi-model consensus system. The core skill is not itself an
MCP server; optional MCP-bridge apps exist for ChatGPT and Claude Desktop (see
[`docs/chatgpt-mcp-mvp.md`](docs/chatgpt-mcp-mvp.md),
[`docs/claude-desktop-mcp-mvp.md`](docs/claude-desktop-mcp-mvp.md)). The verifier
checks artifact integrity and deterministic guardrails; it does not prove that a
recommendation is objectively true.

## ⚡ Quickstart

```text
/plugin marketplace add huguryildiz/storm-council
/plugin install storm-council@huguryildiz
```

**Codex:** start Codex in a local clone, open the plugin browser, and install
`storm-council` from the repo-local marketplace — see
[`docs/using-with-codex.md`](docs/using-with-codex.md).

**ChatGPT / Claude Desktop:** connect the hosted MCP server at
`https://storm-council.vercel.app/api/mcp` — see
[`docs/chatgpt-mcp-mvp.md`](docs/chatgpt-mcp-mvp.md) and
[`docs/claude-desktop-mcp-mvp.md`](docs/claude-desktop-mcp-mvp.md).

Local clone:

```bash
git clone https://github.com/huguryildiz/storm-council
cd storm-council
bash setup.sh
```

Run locally from the terminal:

```bash
./storm-council "Should a deep-RL controller replace rule-based routing in an underwater sensor network?"
```

This is the CLI, not the plugin itself. It creates a Storm Council artifact
bundle under `out/` that Claude Code, Codex, or a human reviewer can continue.
For an API-backed draft, users can run:

```bash
OPENAI_API_KEY=... ./storm-council run "Should we replace X with Y?" --provider openai
```

The OpenAI provider mode uses the user's API key, does not retrieve sources, and
must not be described as source-verified unless later artifacts prove it.

Run in Claude Code:

```text
Use Storm Council in council mode to evaluate whether a deep-RL controller should replace rule-based routing in an underwater sensor network.
```

MCP retrieval is optional and environment-dependent. Record only tools that
actually returned evidence.

**Optional API key.** The core workflow needs no API key. For richer academic
retrieval, copy `.env.example` to `.env` and set `SEMANTIC_SCHOLAR_API_KEY` (or
the `S2_API_KEY` alias) and/or `OPENALEX_API_KEY` — these only raise retrieval
rate limits, never gate the workflow. Never commit secrets.

## 🧪 Example Runs

| Example | Claims | Sources | Evidence | Contradictions | Gate |
| --- | ---: | ---: | ---: | ---: | --- |
| [`network_flow_rl`](examples/network_flow_rl/) | 28 | 9 | 20 records / 48 verdicts | 8 | `REVISE` |
| [`ai_jobs_policy`](examples/ai_jobs_policy/) | 26 | 12 | 26 records / 43 verdicts | 8 | `STRUCTURAL_PASS_WITH_CAVEATS` |

Render an example:

```bash
python3 scripts/verify.py examples/network_flow_rl --write
python3 scripts/render_report.py examples/network_flow_rl/report_data.json -o examples/network_flow_rl/storm_council_report.html
```

## 📦 Output Bundle

A run writes plain files: decision frame, lens scan, claims, source registry,
evidence records, evidence verdicts, contradiction ledger, council deliberation,
synthesis, argument map, decision brief, quality gate, `report_data.json`, and
`storm_council_report.html`.

Optional files include `run_manifest.json`, `decision_tripwires.json`,
`decision_criticality.json`, `metadata_verification.jsonl`, `source_versions.jsonl`,
`retrieval_log.jsonl`, `provenance_manifest.json`, `refresh_diff.json`, and
`refresh_report.md`.

See [`docs/output-bundle.md`](docs/output-bundle.md).

## 🛡️ Verification

```bash
python3 scripts/verify.py <output_dir> --write
python3 scripts/render_report.py <output_dir>/report_data.json -o <output_dir>/storm_council_report.html
python3 scripts/metadata_adapters.py <output_dir> --no-retrieve
python3 scripts/verify.py <output_dir> --seal
python3 scripts/verify.py <output_dir> --check-seal
python3 scripts/verify.py <output_dir> --recheck --offline
```

`--seal` is local integrity, not authenticity. `--recheck` is point-in-time
refresh, not monitoring. The gate also reports advisory-only **full-text
coverage** — how much of the evidence base was read as full text vs. abstract or
metadata (the outcome of the full-text acquisition ladder in
[`SKILL.md`](skills/storm-council/SKILL.md) §7.1). See
[`docs/verification-and-provenance.md`](docs/verification-and-provenance.md).

## 🏛️ Architecture

| Path | Role |
| --- | --- |
| `skills/storm-council/SKILL.md` | Six-stage workflow |
| `agents/` | Five lens subagents |
| `scripts/verify.py` | Quality gate, seal, recheck |
| `scripts/metadata_adapters.py` | Publication identity adapters |
| `scripts/render_report.py`, `scripts/report/` | HTML renderer |
| `scripts/ablation.py`, `benchmarks/ablation/` | Honesty benchmark (bare vs. search vs. full workflow) |
| `scripts/storm_council.py`, `./storm-council` | CLI: scaffold a run, or an illustrative OpenAI-backed draft |
| `api/`, `apps/chatgpt/`, `apps/claude-desktop/` | Vercel-hosted MCP servers for ChatGPT / Claude Desktop |
| `.codex-plugin/` | Codex plugin manifest |
| `tests/` | Offline regression suite |

See [`docs/architecture.md`](docs/architecture.md).

## 🎭 Role Model

| Lens | Function |
| --- | --- |
| 🛠️ Practitioner | Operations, deployment, failure modes |
| 🎓 Academic | Evidence, benchmarks, methods |
| 🔍 Skeptic | Unsupported claims, overclaims, missing evidence |
| 💸 Economist | Costs, incentives, tradeoffs |
| 🕰️ Historian | Precedent, adoption patterns, institutional memory |

These are configurable research lenses, not fixed personas. See
[`docs/architecture.md`](docs/architecture.md#role-model).

## 📚 Documentation

[`Quickstart`](docs/quickstart.md) ·
[`Examples`](docs/examples.md) ·
[`Output bundle`](docs/output-bundle.md) ·
[`Verification`](docs/verification-and-provenance.md) ·
[`Limitations`](docs/safety-and-limitations.md) ·
[`Claims audit`](docs/CLAIMS_VS_IMPLEMENTATION.md)

## 🧰 Development

```bash
python3 -m unittest discover -s tests
python3 -m pytest tests/
python3 scripts/benchmark.py
python3 scripts/ablation.py benchmarks/ablation --write
```

The **ablation benchmark** (`benchmarks/ablation/`) is the project's own honesty
test: it asks the same question three ways — bare model, single-pass search, and
the full workflow — and audits every claim's citation for existence, entailment,
and scope. See [`benchmarks/ablation/PROTOCOL.md`](benchmarks/ablation/PROTOCOL.md)
and the pilot [`FINDINGS.md`](benchmarks/ablation/FINDINGS.md) (PILOT / LLM-assisted
audit — read the design limitations before quoting any number).

On Apple Silicon, use a native arm64 Python — verify with
`python3 -c "import platform; print(platform.machine())"` (must print `arm64`).
Prefer `/opt/homebrew/bin/python3.12`; avoid the Anaconda `x86_64` `python3`,
which runs under Rosetta and is silently slow. `pytest` is only required for the
`python3 -m pytest tests/` path.

## Citation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25146660.svg)](https://doi.org/10.5281/zenodo.25146660)

Cite the [13 December 2026 snapshot](https://doi.org/10.5281/zenodo.25146661) to identify this exact archive. The [project DOI](https://doi.org/10.5281/zenodo.25146660) covers all versions.

## 🧬 Lineage and License

Storm Council is independently developed and is inspired in part by
[Stanford OVAL's STORM](https://github.com/stanford-oval/storm). See
[`NOTICE.md`](NOTICE.md).

Apache-2.0. See [`LICENSE`](LICENSE).
