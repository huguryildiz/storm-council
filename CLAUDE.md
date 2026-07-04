# Storm Council — CLAUDE.md

## What this project is

A **Claude Code plugin** that runs a six-stage, contradiction-aware research workflow.
One question -> five functional research lenses -> explicit contradiction ledger -> decision-ready brief + HTML report.
The core local scripts require no API key. Optional retrieval tools may use MCP servers and optional API keys for rate limits.
The five lenses are the default; optional domain-specific lens packs (medicine, cybersecurity, OR/optimization) are documented in `SKILL.md` under "Domain-specific lens packs."

## Repository layout

```text
skills/storm-council/SKILL.md          # the skill definition (source of truth for the workflow)
skills/storm-council/prompts/          # stage1–stage6 prompt templates (+ stage_content_verification.md, the 3b passage support audit)
skills/storm-council/templates/        # JSON/MD record templates for stage artifacts
agents/                                # five lens subagents: academic, economist, historian, practitioner, skeptic
scripts/verify.py                      # deterministic quality-gate scorer, seal, recheck (pure stdlib)
scripts/metadata_adapters.py           # opt-in publication-identity adapters (stdlib, cache-backed network)
scripts/render_report.py               # thin re-export shim; CLI + build() delegate to scripts/report/
scripts/report/                        # HTML renderer package (components/, layers/, styles.css — pure stdlib)
scripts/storm_council.py               # CLI entrypoint (also `./storm-council` wrapper): scaffold a run, or
                                        # `run --provider openai` for an illustrative OpenAI-backed draft
scripts/benchmark.py                   # verifier benchmark harness over tests/fixtures/benchmark/
scripts/ablation.py                    # ablation-benchmark aggregator (pure stdlib; counts audit records)
examples/                              # full example runs (network_flow_rl, ai_jobs_policy)
benchmarks/ablation/                   # bare vs. search_lite vs. storm_council honesty benchmark (PROTOCOL.md, runs/, FINDINGS.md)
tests/                                 # offline regression suite (unittest baseline; pytest optional)
docs/                                  # methodology, safety-and-limitations, claim-traceability
api/, apps/chatgpt/, apps/claude-desktop/  # Vercel-hosted MCP servers exposing Storm Council to ChatGPT and
                                        # Claude Desktop (see docs/chatgpt-mcp-mvp.md, docs/claude-desktop-mcp-mvp.md)
.codex-plugin/                         # Codex plugin manifest — repo is also a Codex plugin (docs/using-with-codex.md)
.claude-plugin/plugin.json             # plugin manifest
```

## The six stages and their artifacts

| Stage | Artifact(s) |
| - | - |
| 1 Decision Frame | `01_decision_frame.md` (+ optional `decision_tripwires.json`: flat `T-###` revisit conditions bound to real claims/options; `manual_watch` is human-only, `auto_recheckable` requires a source ID/DOI metadata event) |
| 2 Perspective Scan | `02_perspective_scan.md`, `02_perspective_scan.json` |
| 3 Evidence | `03_evidence_plan.md`, `03_claims.jsonl`, `03_sources.bib`, `03_source_registry.csv` |
| 4 Contradiction Ledger | `04_contradiction_ledger.md`, `04_contradictions.json` (+ `04_council_deliberation.*` in Council Mode) (+ optional `resolution_plan` on any non-`resolved` record: ordinal evidence-acquisition plan — `evidence_type_needed`, experiment/`data_source`, `approx_effort` low/medium/high, `decision_impact` would_flip/might_flip/unlikely_to_change, required `rationale`; no numeric VOI, `would_flip` only when a linked claim is 07c-pivotal; + optional nested `pilot_design` when a real experiment/pilot is proposed — ordinal `approx_cost`/`approx_timeline`, qualitative `success_threshold`, `stop_go_criteria`, required `rationale`; inconsistent when `decision_impact` is `unlikely_to_change`) |
| 5 Synthesis | `05_synthesis.md`, `05_argument_map.mmd`, `05_decision_brief.md` (+ optional `decision_criticality.json`: ordinal `pivotal/contributing/peripheral` load-bearing ranking from `options[]` + `05_argument_map.mmd`; no numeric score, never reads confidence) |
| 6 Adversarial Review | `06_adversarial_review.md`, `06_quality_gate.json` |
| Final | `report_data.json` → `storm_council_report.html` |
| Seal (optional) | `provenance_manifest.json` (`verify.py --seal`; integrity, not authenticity) |
| Recheck (optional) | `refresh_diff.json`, `refresh_report.md` (`verify.py --recheck`; before/after diff, re-seals on `--write`) |

## ID conventions

- Sources: `S-001`, `S-002`, …
- Claims: `C-001`, `C-002`, …
- Contradictions: `X-001`, `X-002`, …
- Evidence: `E-001`, …; deliberation moves: `M-001`, …; tripwires: `T-001`, …
- Every `fact`/`inference` claim marked `supported` or `partially_supported` must reference at least one `S-###` source.
- IDs must be consistent across all stage files.

`verify.py` enforces the referential-integrity rules here — cross-file ID
consistency, unresolved-reference detection, and the "supported claim must cite a
source" rule — plus strict `T-###` tripwire-format validation. It does **not**
regex-validate the literal `S-/C-/X-/E-/M-###` string shape of the other IDs.

## Running the scripts

```bash
# Scaffold a new run (no LLM call; creates the artifact skeleton under out/):
./storm-council "QUESTION"

# Or generate an illustrative OpenAI-backed draft (marked ILLUSTRATIVE, never PASS):
./storm-council run "QUESTION" --provider openai
```

```bash
# Score and write the quality gate (after stage 6):
python3 scripts/verify.py <output_dir> --write

# Seal the bundle (hash every artifact -> provenance_manifest.json). Optional;
# run as the last step, and composes with --write (verify --write --seal):
python3 scripts/verify.py <output_dir> --seal

# Later, re-hash and report PASS / ALTERED (offline, no LLM):
python3 scripts/verify.py <output_dir> --check-seal

# Re-check a finished bundle: re-resolve every source's publication identity and
# emit a deterministic before/after diff (refresh_diff.json + refresh_report.md).
# Manual + point-in-time (NOT monitoring); --write re-seals the bundle afterward:
python3 scripts/verify.py <output_dir> --recheck --write
python3 scripts/verify.py <output_dir> --recheck --offline   # cache-only, honest "not_rechecked"

# Render the shareable HTML report (--layer report: the 7-section reading path;
# omit --layer, or pass --layer all, for the single-file version that also
# includes the appendix -- raw claims/evidence registries, run manifest,
# provenance, adversarial review notes):
python3 scripts/render_report.py <output_dir>/report_data.json -o <output_dir>/storm_council_report.html --layer report
```

`verify.py` and `render_report.py` are pure Python stdlib. `metadata_adapters.py`
is also stdlib but may use the network unless `--no-retrieve` is passed.

The quality gate also reports a `full_text_coverage` block — per-tier counts of
sources and support packets (`full_text` / `abstract_only` / `metadata_only`) plus
the share of declared sources held as full text. It measures how much of the
evidence base was actually read (the outcome of the full-text acquisition ladder in
`SKILL.md` §7.1). The per-tier counts are still advisory-only and never change any
*score*. The one exception is the *verdict*: if the full-text share backing
load-bearing claims (the `strongest_findings` claims, or `direct_support`/strong
claims when that concept is absent) is below 50%, `STRUCTURAL_PASS` is not
reachable — the ceiling drops to `STRUCTURAL_PASS_WITH_CAVEATS`. This is recorded
as `full_text_coverage.verdict_capped_by_coverage: true/false` so the reason is
always visible; `REVISE`/`BLOCKED_PENDING_EVIDENCE` are already below that ceiling
and are never affected.

The quality gate also reports `lens_source_overlap` — a **purely advisory**
Jaccard overlap ratio (`|shared sources| / |union|`) between every pair of lenses,
derived from which lens's claims in `03_claims.jsonl` cite which `S-###` sources
(`03_source_registry.csv` carries no per-lens attribution column). It surfaces how
independently the lenses actually searched; it never affects any score or the
verdict.

```bash
# Aggregate the ablation benchmark (bare vs. search_lite vs. storm_council).
# Counts audit records only; never judges content. See benchmarks/ablation/PROTOCOL.md:
python3 scripts/ablation.py benchmarks/ablation --write
```

**Sealing is integrity, not authenticity.** `--seal` hashes the artifacts and copies
the verdict `verify.py --write` already computed; it never re-scores. `--check-seal`
PASS means "byte-identical to the last seal," **not** "sealed by a trusted party" — an
unsigned manifest can be regenerated by anyone with write access. Note: regenerating
`storm_council_report.html` after sealing (e.g. to render the provenance section) makes
`--check-seal` report that one file as `altered`; seal as the true last step for a clean
round-trip.

## Python runtime

Always use a native **arm64** Python. Verify: `python3 -c "import platform; print(platform.machine())"` must print `arm64`.  
Prefer `/opt/homebrew/bin/python3.12`. Never use `/opt/anaconda3/bin/python3` (Rosetta, silently slow).

## Two interaction modes

- **Hub-and-Spoke** — lenses research independently, assembled centrally. Use for narrow / low-stakes questions.
- **Council Mode** — lenses cross-examine each other's claims on an escalation budget (baseline 2 rounds / ~5 items per lens, extendable to a hard ceiling of 4 rounds / 10 items — see `SKILL.md` §6). Auto-select when evidence is contested, trade-offs are significant, a recommendation is requested, or the topic involves policy, finance, medicine, safety, security, research design, institutional decisions, or system architecture.

These two modes sit inside a broader **three-tier work mode** (`SKILL.md` §6,
"Three work tiers"): Quick Scan (lightweight, Hub-and-Spoke only), Evidence Review
(today's full six-stage default, Hub-and-Spoke), and Council Decision Review (full
six stages, Council Mode expected). The tier can be recorded as an optional,
self-declared `work_tier` field in `run_manifest.json`; `verify.py` only checks it
against the artifacts actually present, never scores it.

## Hard rules (never violate these)

1. **Never fake retrieval.** If no retrieval tool ran, mark claims `unsupported` and say so. No invented URLs or citations.
2. **Never hand-set quality-gate scores.** Let `verify.py` compute them.
3. **Never set `status.level = PASS`** unless live retrieval/verification actually occurred. Otherwise use `ILLUSTRATIVE` / `UNVERIFIED`.
4. **Never concatenate five independent persona answers** and call it Council Mode. Perspectives must inspect one another.
5. **Never loop Council Mode indefinitely.** Stop when no new high-impact contradiction appears.
6. **Caveat high-stakes output.** Always state the brief supports — and does not replace — domain expertise and human decision-making.

## Git workflow

If the user asks to publish, inspect status/diff first, then push directly to
`main` unless they request a different branch or PR flow.

## What's gitignored

| Pattern | Why |
|---------|-----|
| `/out/` | Default workflow output directory — runs go here, never committed |
| `__pycache__/`, `*.py[cod]` | Python bytecode |
| `.DS_Store`, `**/.DS_Store` | macOS metadata |
| `.env`, `.env.*` | Secrets — use `.env.example` for templates |
| `*.log` | Runtime logs |

**Preserving an example run:** copy the output folder from `/out/<run>/` into `examples/<name>/` and commit it there — that's the only way it gets into the repo.

## Evidence plan paper rendering (APA-lite)

In `_evidence_plan_html` (`scripts/report/layers/lenses.py`, re-exported by
`scripts/render_report.py`), `selected/top result` lines are rendered as APA-lite:

```text
Authors (Year). Title. Venue.   [cited by N]
```

- **Authors** — muted small text (`.qauthors`), parsed from `| authors: …` field; omitted if absent
- **(Year).** — inline after authors
- **Title** — linked to `https://www.semanticscholar.org/paper/{paperId}`, opens in new tab
- **Venue** — italic muted text (`.qvenue`), parsed from `| venue: …` field; omitted if absent
- **cited by N** — monospace chip (`.qcite`) on the right; wording is always exactly `cited by N`

The pipe-delimited format in `03_evidence_plan.md` (written by Stage 3) is:

```text
selected/top result: <title> | authors: <Last, F.> | venue: <Journal> | paperId=<id> | year=<YYYY> | citationCount=<N>
```

`authors` and `venue` are optional for backward compatibility; both are required when the API returns them.

## Lens icons (single global source of truth)

The five research-lens icons (academic, economist, historian, practitioner, skeptic)
are defined **once** in `LENS_ICONS` in `scripts/report/components/icons.py` (re-exported
by `scripts/render_report.py`) — one canonical icon per lens, as Lucide line-icon geometry
on a `0 0 24 24` viewBox, drawn in the lens accent via `currentColor`.

- **Never** add a second, divergent lens-icon set. Every place the report shows a lens
  icon must read from `LENS_ICONS`.
- Render through the shared helpers: `_lens_icon_inner(name)` returns the canonical inner
  geometry; `_lens_icon_svg(name, accent)` wraps it for lens-plan cards (`.lplan-ic`);
  `_lens_icon_ca(name)` wraps it for charter headers (`.ca-icon-svg`). Unknown names fall
  back to `LENS_ICON_FALLBACK`.
- To change a lens's icon, edit only its entry in `LENS_ICONS`; both the charter and the
  lens-plan renderings update together.

## Display labels (single global source of truth)

User-facing English labels for schema enum values (`claim_type`, `evidence_status`,
`full_text_status`, criticality, evidence-verdict, `resolution_status`,
`approx_effort`, `decision_impact`, `change_class`, lens tone, the quality-gate
verdict, `status.level`) are defined **once**, per family, in
`scripts/report/components/labels.py` (re-exported by `scripts/render_report.py`).
The raw schema strings themselves never change — only the render layer translates
them to readable text via the shared `_label_for(mapping, value)` helper, which
falls back to a title-cased version of the raw value for anything unrecognized
(never raises, never crashes on a future value).

- **Never** hardcode a second, divergent label dict anywhere in `scripts/report`.
  Every render site that shows one of these families must read from `labels.py`.
- To change a label's wording, edit only its entry in the matching dict in
  `labels.py`; every render site picks it up automatically.

## Tests

```bash
python3 -m unittest discover -s tests
python3 -m pytest tests/
```

`unittest` is the stdlib baseline. `pytest` requires pytest to be installed in
the selected interpreter. On Apple Silicon, prefer `/opt/homebrew/bin/python3.12`
for script verification; the default `python3` may be Anaconda `x86_64`.
