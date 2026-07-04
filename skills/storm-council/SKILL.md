---
name: storm-council
description: Contradiction-aware, evidence-grounded multi-agent research workflow. Use when a question needs competing expert perspectives, source-traceable claims, an explicit contradiction ledger, and a decision-ready brief — especially for contested, high-impact, policy, finance, medicine, safety, security, research-design, institutional, or architecture decisions.
---

# Storm Council

Turn one research question into competing expert perspectives, source-grounded
claims, an explicit contradiction ledger, a source-mapped synthesis, an
adversarial review, and a decision-ready brief.

> **Core principle: parallel answers are not the same as collective reasoning.**
> Do not produce five independent persona answers and concatenate them. Make the
> perspectives inspect one another's claims, evidence, assumptions, and
> uncertainties before synthesising.

## 1. When to use this skill

Use Storm Council when the user wants a researched decision, not a quick answer —
when perspectives genuinely differ, trade-offs are real, or the topic is
contested or high-stakes. If the request is a simple factual lookup, do not use
this skill.

## 2. Ask only the necessary framing questions

Before researching, confirm just enough to frame the decision. Ask at most a few
short questions, and only for what you cannot infer:

- What decision will this inform, and who is the audience?
- What is in and out of scope?
- Time horizon and risk tolerance?

If the user already gave these, do not re-ask. Then write **`01_decision_frame.md`**.

### Default perspectives (the research lenses)

Run these five lenses unless the user specifies others. They are configurable
research lenses, **not** fixed personas — each is chartered to seek different
evidence and to name its own blind spots. In `02_perspective_scan.md`, give each
a role charter, priority questions, expected evidence types, likely blind spots,
potential conflicts with other lenses, and escalation triggers.

| Lens | Focus | Likely blind spot |
| --- | --- | --- |
| **practitioner** | Operational constraints, implementation reality, failure modes, adoption friction | Discounting advances not yet productized |
| **academic** | Peer-reviewed evidence, theoretical assumptions, reproducibility, methodological limits | Under-weighting deployment/maintenance reality |
| **skeptic** | Unsupported claims, alternative explanations, weak assumptions, incentive problems | Reflexive dismissal of genuinely novel methods |
| **economist** | Cost, incentives, externalities, opportunity cost, distributional effects | Measuring only what is quantifiable |
| **historian** | Precedent, historical analogies, repeated failure patterns, institutional context | Assuming the past fully constrains a new method |

The whole point is that these lenses **inspect one another** (Council Mode) — not
that they answer in parallel.

Each lens is also shipped as a **subagent** (`storm-council:practitioner`, `…:academic`, `…:skeptic`, `…:economist`, `…:historian`). In Council Mode you may dispatch each as its own subagent so they research and reason in independent contexts before cross-examining one another; then assemble their claims into the shared ledger. If you do not dispatch independent subagents, do not claim independent lens contexts; record the actual dispatch mode in `run_manifest.json` when present.

### Domain-specific lens packs (optional)

The five default lenses above suit technology-strategy and policy questions. For
other domains, swap in one of these packs (or design your own following the same
table format) in `02_perspective_scan.md` instead of the defaults.

**Medicine**

| Lens | Focus | Likely blind spot |
| --- | --- | --- |
| clinician | Patient-facing efficacy, real-world practice patterns | Overweighting personal case experience |
| methodologist | Trial design, statistical validity, bias | Underweighting clinical urgency/context |
| patient_safety | Adverse events, harm/benefit balance | Excess caution against any net-positive intervention |
| ethics_regulatory | Consent, equity, regulatory approval pathway | Treating compliance as sufficient for ethical soundness |

**Cybersecurity**

| Lens | Focus | Likely blind spot |
| --- | --- | --- |
| attacker | Exploitability, attack surface, adversary incentives | Ignoring defender-side operational constraints |
| defender | Detection, mitigation cost, operational burden | Underestimating attacker creativity |
| threat_modeler | Asset/trust-boundary mapping, systemic risk | Missing novel attack classes outside the model |
| incident_responder | Real-world breach patterns, containment cost | Overfitting to past incidents |

**OR / Optimization**

| Lens | Focus | Likely blind spot |
| --- | --- | --- |
| or_modeler | Formulation validity, solver behavior, optimality gap | Model assumptions that don't hold in practice |
| domain_engineer | Physical/operational feasibility, constraints | Under-modeling soft/organizational constraints |
| data_measurement | Data quality, measurement error, sample bias | Treating clean data as ground truth |
| deployment_owner | Rollout risk, monitoring, rollback cost | Discounting model improvements not yet operational |

These packs are documentation-only role charters, not shipped subagents (unlike
the default five in `agents/`). If you dispatch them as independent subagents, use
the general-purpose subagent per lens and follow the rule above: do not claim
independent lens contexts you did not actually dispatch.

## The six stages — run in order

This is the runbook. Execute the stages in sequence; each writes its artifact(s)
into the output folder before the next begins.

1. **Decision Frame** → `01_decision_frame.md`
   Frame the decision, scope, exclusions, stakeholders, acceptance criteria, and
   what would change the answer. Surface ambiguity before researching.
2. **Perspective Scan** → `02_perspective_scan.md` + `02_perspective_scan.json`
   Charter each lens (see the table above): priority questions, expected evidence,
   blind spots, conflicts with other lenses, escalation triggers.
3. **Evidence-Grounded Inquiry** → `03_evidence_plan.md`, `03_claims.jsonl`,
   `03_sources.bib`, `03_source_registry.csv`, `03_evidence.jsonl`,
   `03_support_packets.jsonl`, `source_material/`
   Each lens produces an evidence plan and source-grounded claims (fact / inference
   / forecast / assumption / recommendation kept distinct; sources and exact
   evidence locators by ID). You may dispatch each lens as its subagent so they
   reason in independent contexts.
   Stage 3b passage support audit writes `03_support_packets.jsonl` and
   `03_evidence_verdicts.jsonl`: local quoted-passage packets plus
   LLM-assisted or human entailment/scope verdicts. `verify.py` checks packet
   path/hash/quote integrity, verdict presence, shape, and declared outcomes; it
   does not decide entailment itself.
4. **Contradiction Ledger** → `04_contradiction_ledger.md` + `04_contradictions.json`
   Compare claims across lenses and classify each conflict. In **Council Mode**, run
   bounded cross-examination and log it in `04_council_deliberation.md` / `.jsonl`.
5. **Source-Mapped Synthesis** → `05_synthesis.md`, `05_argument_map.mmd`,
   `05_decision_brief.md`
   Integrate without erasing disagreement: strongest findings, confidence-ranked
   claims, evidence gaps, decision options, argument map, one-page brief.
6. **Adversarial Review** → `06_adversarial_review.md` + `06_quality_gate.json`
   Run the independent review (do not let the synthesis grade itself) and emit the
   verdict.

**Then render the report** → `storm_council_report.html` (see "Final deliverable").

The numbered requirements (1–10) in this skill are cross-cutting rules that apply
across all six stages.

### Stage prompt library

Each stage has a ready-to-run prompt template in
[`prompts/`](prompts/README.md). They are the operational instructions for the
stage — substitute the `{{placeholders}}` and run them in order, carrying each
stage's question into a source-traceable, artifact-producing pipeline.

| Stage | Prompt template |
| --- | --- |
| 1 Decision Frame | [`prompts/stage1_decision_frame.md`](prompts/stage1_decision_frame.md) |
| 2 Perspective Scan | [`prompts/stage2_perspective_scan.md`](prompts/stage2_perspective_scan.md) |
| 3 Evidence | [`prompts/stage3_evidence_inquiry.md`](prompts/stage3_evidence_inquiry.md) |
| 3b Passage Support Audit | [`prompts/stage_content_verification.md`](prompts/stage_content_verification.md) |
| 4 Contradiction Ledger | [`prompts/stage4_contradiction_ledger.md`](prompts/stage4_contradiction_ledger.md) |
| 5 Synthesis | [`prompts/stage5_synthesis.md`](prompts/stage5_synthesis.md) |
| 6 Adversarial Review | [`prompts/stage6_adversarial_review.md`](prompts/stage6_adversarial_review.md) |

## 3. Default to evidence traceability

Every external factual claim must carry a stable source ID and (where it exists)
a URL. Sources get IDs like `S-001`; claims get IDs like `C-001`; contradictions
get `X-001`; evidence records get `E-001`; deliberation moves get `M-001`; and
optional tripwires get `T-001`. Claims reference sources and each other **only by ID**.

## 4. Separate fact, inference, and recommendation

Label every claim with a `claim_type`: `fact`, `inference`, `forecast`,
`assumption`, or `recommendation`, and an `evidence_status`: `supported`,
`partially_supported`, `unsupported`, `contested`, or `source_needed_hypothesis`.
`source_needed_hypothesis` marks a deliberately flagged, potentially useful idea
that has not yet been checked against a source — distinct from `unsupported` (a
claim that was checked and found wanting); like `unsupported`, it does not require
a `source_ids` entry. Never silently turn weak evidence into a conclusion. Record
negative evidence and *absence* of evidence explicitly.

## 5. Produce all six artifacts

Create these in the user's chosen output folder:

| Stage | Artifact(s) |
| --- | --- |
| 1 Decision Frame | `01_decision_frame.md` (+ optional `decision_tripwires.json`: flat `T-###` revisit conditions bound to real claims/options) |
| 2 Perspective Scan | `02_perspective_scan.md`, `02_perspective_scan.json` |
| 3 Evidence | `03_evidence_plan.md`, `03_claims.jsonl`, `03_sources.bib`, `03_source_registry.csv`, `03_evidence.jsonl`, `03_support_packets.jsonl`, `source_material/` |
| 3b Passage Support Audit | `03_evidence_verdicts.jsonl` (+ optional `evidence_appraisal` per verdict: `methodological_risk`/`inference_type`/`independent_replication`/`currency` with required `rationale` — advisory only, never affects any score) |
| 4 Contradiction Ledger | `04_contradiction_ledger.md`, `04_contradictions.json` (+ `04_council_deliberation.md`/`.jsonl` in Council Mode — each move carries a required `disposition` (`upheld`/`revised`/`unresolved`/`escalated`), plus optional `disputed_evidence` (`E-###`) and `responds_to` (`M-###`) to chain a reply to the move it answers) (+ optional `resolution_plan` on any non-`resolved` record, now with a required `rationale`, plus optional nested `pilot_design`: ordinal experiment summary/success threshold/cost/timeline/stop-go criteria, required `rationale`) |
| 5 Synthesis | `05_synthesis.md`, `05_argument_map.mmd`, `05_decision_brief.md` (+ optional `decision_criticality.json`: ordinal `pivotal/contributing/peripheral` load-bearing ranking, `pivotal`/`contributing` require `rule_trace`; + optional `option_robustness` per option, derived from the ranking's own counts) |
| 6 Adversarial Review | `06_adversarial_review.md`, `06_quality_gate.json` (+ optional `human_review` block: a human's own reviewer/override_verdict/rationale, added by hand, sitting beside — never overriding — the machine-computed verdict) |

Use the JSON shapes in [`templates/`](templates/). Keep IDs consistent across
all files.

### Final deliverable: verify, then render one polished report

The single shareable output is **`storm_council_report.html`**. Its scoring is
**computed deterministically** and its format is **rendered deterministically** —
neither is hand-asserted by the model. After stage 6:

1. Write the consolidated run as **`report_data.json`** (bottom line, strongest
   findings, contradictions, decision options with evidence strength, next actions,
   gaps, sources, counts), alongside the structured stage artifacts
   (`03_claims.jsonl`, `03_evidence.jsonl`, optional
   `03_support_packets.jsonl`, `03_evidence_verdicts.jsonl`,
   `04_contradictions.json`, `03_source_registry.csv`). See
   [the example](../../examples/network_flow_rl/report_data.json).

   For each entry in `strongest_findings`, optionally add perspective attribution:
   ```json
   {
     "text": "...",
     "claims": ["C-001"],
     "supported_by": { "perspectives": ["academic", "skeptic"], "note": "source note" },
     "challenged_by": { "perspectives": ["practitioner"], "note": "challenge note or resolution ref" }
   }
   ```
   `supported_by` lists perspectives that converge on the finding; `challenged_by` lists
   those that contest it, with a note on how/whether it was resolved. Both are optional.

   Optionally add `lens_snapshot` when the HTML report should show a compact
   qualitative posture snapshot — one plain-language line per lens (tone dot +
   stance) above the contradiction table. This is a **council posture map, not a
   quality score**: emit no numeric intensities. Derive each lens's `tone`
   (`support`/`challenge`/`caution`/`mixed`) and `stance` from the council
   synthesis, and keep the `summary` honest about what the posture means:
   ```json
   {
     "lens_snapshot": {
       "summary": "Skeptic pressure is high; hybrid support remains bounded.",
       "lenses": [
         {
           "name": "academic",
           "stance": "hybrid evidence",
           "tone": "support",
           "note": "Surveys support learned components."
         }
       ]
     }
   }
   ```
   The renderer displays the posture list only when this field is present with at
   least three lenses, and it never infers posture from prose. It renders no
   numbers — any `score`/`scale_label` field is ignored, so don't invent posture
   decimals.
2. **Verify + score** (pure stdlib — no network, no LLM, no API key):

   ```bash
   python3 scripts/verify.py <output_dir> --write
   ```

   This checks reference integrity (IDs resolve, supported facts cite sources,
   evidence IDs resolve, contradictions reference real claims), plus deterministic
   publication/content guards: duplicate/malformed DOI, retracted or superseded
   sources, direct-support locator requirements, support packet
   `source_material/` path/hash/quote checks, abstract-only gating,
   comparative-claim scope fields, obvious overclaiming language, and
   LLM-assisted/human evidence-verdict presence/shape/outcome. It computes the
   coverage, traceability, argument-support, contradiction-handling, and
   recommendation-support scores and the verdict, writes `06_quality_gate.json`, and patches
   `report_data.json`. **Do not hand-set the scores** — let `verify.py` compute them.
   Optionally, before this step, run the Phase-3 publication metadata adapters:

   ```bash
   python3 scripts/metadata_adapters.py <output_dir>
   ```

   This writes `metadata_verification.jsonl`, `source_versions.jsonl`, and
   `retrieval_log.jsonl`. The adapters verify publication identity only
   (DOI/version/retraction/correction/supersession/duplicates), not passage to
   claim support. They are opt-in and cache-backed; `--no-retrieve` uses only
   cached responses. Domain adapters additionally resolve `arxiv_id` through
   arXiv and `pmid`/`pmcid` through PubMed/PMC; IEEE Xplore, ACM DL, SSRN,
   NBER, RePEc, and standards sources are logged as not yet wired when no
   native adapter exists. If no adapter run occurred, publication identity
   remains `UNRESOLVED` and must not be described as verified.
3. **Render** the report (`--layer report` ships the 7-section reading path;
   the appendix -- raw claims/evidence registries, run manifest, provenance,
   adversarial review notes -- stays in the bundle's own files and can be
   rendered into one file with `--layer all` when a full single-file record
   is needed):

   ```bash
   python3 scripts/render_report.py <output_dir>/report_data.json -o <output_dir>/storm_council_report.html --layer report
   ```

4. Give the user the path to the HTML.
5. **Optional — seal and re-check** (integrity, not authenticity):
   - `verify.py <output_dir> --seal` hashes every artifact into
     `provenance_manifest.json`; `--check-seal` later reports PASS / ALTERED.
     Run sealing as the true last step (composes with `--write`).
   - `verify.py <output_dir> --recheck` re-resolves each source's publication
     identity and emits a deterministic before/after diff (`refresh_diff.json`
     + `refresh_report.md`); `--write` re-seals afterward, `--offline` uses only
     cached responses. This is manual and point-in-time, not monitoring.

**Honesty rule for the status banner:** set `status.level` to reflect whether
sources were actually verified. Use a green / `PASS` state **only** if live
retrieval/verification actually happened; otherwise mark the report
`ILLUSTRATIVE` / `UNVERIFIED`. Never fake a verification badge.

Alongside `status.level`, optionally set `status.provenance_class` — a
complementary field, never a replacement — to name what *kind* of evidence base
backed this run: `live_web` (retrieval actually happened this run),
`offline_corpus` (a pre-downloaded/cached, repeatable source set — this is a
*different* class from `live_web`, not a weaker one: don't conflate freshness
with adequacy), `user_provided` (the user supplied their own sources/files),
`synthetic` (no retrieval, model reasoning only), or `not_retrieved` (retrieval
was never attempted). `verify.py` validates the enum but never computes or sets
this field — only the agent that ran the retrieval knows which class applies.

## 6. Escalate to Council Mode when contested or high-impact

Two interaction modes:

- **Hub-and-Spoke** — perspectives research independently; you assemble. Use for
  narrow, low-stakes questions.
- **Council Mode** — perspectives cross-examine selected claims and respond with
  one structured move each (support / challenge / qualification /
  request-for-evidence / reframing). Use when evidence is contested, trade-offs
  are significant, a recommendation is requested, or the topic involves policy,
  finance, medicine, safety, security, research design, institutional decisions,
  or system architecture.

Council Mode runs on an **escalation budget**, not a flat cap (this replaces a
fixed "~2 rounds, ~5 items" rule that made "no new high-impact contradiction"
self-reported and ungameable-in-name-only):

- **Baseline:** 2 rounds, ~5 cross-examination items per perspective.
- **Extend by one round** (up to the hard ceiling below) only when the round
  just finished surfaced at least one contradiction that is both *new*
  (not raised in an earlier round) and *high-impact* — high-impact means
  either the contradiction is tied to a claim ranked `pivotal` in
  `decision_criticality.json` (Stage 5's 07c artifact, if it exists yet), or
  it carries `evidence_balance: mixed` or changes an option's `strength`.
- **Hard ceiling:** 4 rounds total, 10 items per perspective. Never exceeded,
  regardless of how the extension condition is read — this is the
  safety net that keeps escalation from becoming an unbounded loop.
- **Stop** ("dry round") the first round that adds no new high-impact
  contradiction, even before the ceiling.

Record the exchanges in `04_council_deliberation.md`/`.jsonl` and the actual
rounds/items used plus the stop reason in `run_manifest.json`'s
`escalation_log` (`rounds_used`, `items_used_per_lens`, `stop_reason`:
`dry_round` | `budget_exhausted` | `ceiling_reached`) — this makes the stop
decision auditable instead of a self-report. Never loop indefinitely.

**Council Mode auditability.** Every move must name a `disposition` —
`upheld` | `revised` | `unresolved` | `escalated` — so a reader can tell what
became of a challenge without re-deriving it from `effect`. When a move
disputes a specific evidence record, cite it in `disputed_evidence` (`E-###`);
when a move answers an earlier move in the round, cite that move's `move_id`
in `responds_to` so replies read as a chain. See
[`templates/deliberation_move.json`](templates/deliberation_move.json).

### Three work tiers

Hub-and-Spoke vs. Council Mode governs how lenses interact within Stage 4; a
separate, coarser choice is how much of the six-stage pipeline a question needs
at all. Pick one of three tiers before Stage 1:

| Tier | When | Stage depth |
| --- | --- | --- |
| **Quick Scan** | Narrow, low-stakes, fast exploration | Lightweight Stage 1 + Stage 3 (the full support-packet ladder is not required) + a short Stage 5 brief. Write Stage 4/6 only if a real contradiction actually surfaces. Hub-and-Spoke only, never Council Mode. |
| **Evidence Review** | Literature/evidence-weighted look | Today's default: all six stages, Hub-and-Spoke. Escalate to Council Mode only if the triggers above fire. |
| **Council Decision Review** | High-stakes, multi-stakeholder, hard-to-reverse decisions | All six stages, Council Mode expected, escalation budget engaged as needed. |

Record the tier as `work_tier` in `run_manifest.json` (`quick_scan` |
`evidence_review` | `council_decision_review`) when present — self-declared, like
`dispatch_mode` and `provenance_class`. `verify.py` validates the enum and checks
it against what actually ran (e.g. `council_decision_review` with no Council Mode
deliberation record at all is flagged) but never assigns the tier itself and never
lets it move a score.

## 7. Never fake retrieval

Only claim that you browsed, retrieved, or verified something if a tool actually
returned that evidence. If you have no retrieval tool, say so plainly, mark
claims as `unsupported` or `partially_supported`, and do **not** invent sources
or URLs. Fabricated citations are a hard failure.

**Label the evidence tier truthfully.** Set `full_text` only when you retrieved
and stored a verbatim, claim-length passage; an abstract or a 2–4 sentence search
snippet is `abstract_only`, and never-seen text is `metadata_only`. A short quote
lifted from a genuinely retrieved full text is still `full_text`; a short quote
that *is* everything you held is not. Support-packet `quoted_passage` values must
be verbatim, never paraphrase. Mislabeling a snippet as `full_text` to clear the
abstract-only gate is a form of fake retrieval — `verify.py` emits a
full-text-over-snippet advisory when a `full_text` packet stores only a short
passage.

## 7.1 Use academic MCP servers for retrieval

Academic MCP servers are configured in this project (`.mcp.json`) for optional
retrieval. Prefer them over general web search whenever peer-reviewed evidence is
needed and the server actually launches in the current environment. They are not
guaranteed infrastructure; if a configured MCP is absent or fails to launch, mark
retrieval quality accordingly and do not invent sources. Both the
`semantic-scholar` and `paper-search` servers source `.env` on launch, so set
`SEMANTIC_SCHOLAR_API_KEY` and `OPENALEX_API_KEY` there (see `.env.example`) if
you're hitting rate limits.

**Retrieval backend ladder (hard rule — apply in this exact order):**

1. **Semantic Scholar first.** Always try `semantic-scholar` with
   `SEMANTIC_SCHOLAR_API_KEY` first for academic retrieval, citation graph, or
   exact-paper metadata work.
2. **OpenAlex second.** If no Semantic Scholar API key is configured (or the
   `semantic-scholar` server is absent / fails to launch), fall back to
   **OpenAlex** — via `paper-search` (`search_openalex`) with `OPENALEX_API_KEY`.
3. **CrossRef third.** If OpenAlex is also unavailable (or to cross-check a
   DOI-bearing hit), try `paper-search`'s `search_crossref` / `download_crossref`
   / `get_crossref_paper_by_doi`. CrossRef's REST API needs no API key at all —
   only an optional `mailto` parameter for the "polite pool" rate limit — so
   this rung is never blocked by missing credentials.
4. **Web search last.** Only if CrossRef is also unavailable, fall back to
   `WebSearch` / `WebFetch` and record the reduced retrieval quality
   (`ILLUSTRATIVE`).

Never skip a rung: web search is a last resort, not a shortcut past OpenAlex or
CrossRef.

**Double-check (hard rule).** When both Semantic Scholar and OpenAlex return the
same paper, double-check them against each other on DOI, title, and publication
year. Record any divergence in the source record's
`publication_identity.metadata_mismatches` (this is what `verify.py --recheck`
and `metadata_adapters.cross_check_ss_openalex` populate deterministically) and
do not silently trust one source over the other.

The registry record must also match the resolved metadata: `title`, `authors`,
and `venue` are recorded **verbatim** as Crossref/OpenAlex/Semantic Scholar
report them — no paraphrase, abbreviation, reordering, or mnemonic prefix (write
the metadata title, never `SWAN: …`). When a source resolves,
`metadata_adapters.py` diffs the hand-entered title against the resolved title
and records any divergence as a `title` entry in
`publication_identity.metadata_mismatches` (lowering
`metadata_consistency_score`). A source that never resolves stays `UNRESOLVED`
with its title unverified — that is honest, but it is never described as
verified.

**Full-text acquisition ladder (hard rule — apply in this exact order).**
Metadata and abstracts cannot answer "does the paper actually say this?" — for
every source that backs a `direct_support`, strong, or load-bearing claim, climb
this ladder until you hold real full text, then store it under
`source_material/`. Prefer structured text over PDF at every rung: JATS XML and
HTML extract cleanly; PDF is the fallback format, not the goal.

1. **arXiv ID** (from `externalIds`) → `paper-search` `read_arxiv_paper` /
   `download_arxiv`. Cleanest source when it exists.
2. **PMCID / PMID** → PubMed Central full text (`read_pubmed_paper` /
   `download_pubmed`).
3. **DOI** → Unpaywall (`search_unpaywall`) → fetch the best OA location it
   returns.
4. **OA URL fields** already in hand — OpenAlex `open_access.oa_url`, Semantic
   Scholar `openAccessPdf` — fetch directly.
5. **Repositories** — CORE, BASE, HAL, Zenodo, DOAJ via
   `download_with_fallback`.
6. **Publisher OA HTML page** via `WebFetch` (many OA papers serve full HTML).
7. **All rungs failed** → stay at `abstract_only` / `metadata_only` honestly.
   A documented failure to obtain full text is a finding, not a defect — never
   paper over it by upgrading the tier.

Bounds and logging (hard rule):
- **Bounded, not endless.** Attempt each applicable rung at most once per
  source; skip rungs whose identifier is absent. When the ladder is exhausted,
  stop — do not retry in a loop.
- **Log every attempt.** Append one row per rung attempt to
  `retrieval_log.jsonl` (`source_id`, rung tried, tool, outcome or error) so
  the acquisition path is auditable. "Full text not obtainable" must be a
  *documented* outcome, not a silent one.
- **No Sci-Hub.** Never use `download_scihub` or similar shadow-library rungs;
  a paywalled source stays `abstract_only` with its access honestly labeled.
- Store obtained text under `source_material/` (hashed, quoted verbatim in
  support packets) and set the source's `full_text_status` accordingly —
  `verify.py` reports the resulting full-text coverage in the quality gate.

### Tool selection guide

| Goal | Preferred MCP | Tool |
|---|---|---|
| Multi-source topic search (arXiv, OpenAlex, PubMed, CORE…) | `paper-search` | `search_papers` |
| Second-opinion search when Semantic Scholar is unavailable | `paper-search` | `search_openalex` |
| Third-opinion / no-API-key-needed search or DOI lookup | `paper-search` | `search_crossref`, `get_crossref_paper_by_doi` |
| Download / full-text retrieval | `paper-search` | `download_with_fallback` |
| Deep citation graph (who cites / what does it cite) | `semantic-scholar` | `paper_citations`, `paper_references` |
| Paper recommendations from a seed | `semantic-scholar` | `get_paper_recommendations_single` |
| Author profile + paper list | `semantic-scholar` | `author_search` → `author_papers` |
| Exact paper metadata by ID | `semantic-scholar` | `paper_details` |

**`paper-search`** (`uvx paper-search-mcp`) — configured as the preferred unified interface over 20+ sources
(arXiv, OpenAlex, PubMed, Semantic Scholar, CrossRef, bioRxiv, CORE, SSRN,
Zenodo, DOAJ, Europe PMC, and more) when it is available in the current
environment. Use `search_papers` as the default first call only after validating
the server exposes that tool.

**`semantic-scholar`** (`uvx semantic-scholar-fastmcp`) — paper metadata and
richer graph tools: citation chains, author graphs, recommendations. Use when
you need to trace evidence depth beyond a keyword hit and the server is
available.

Usage notes:
- For `semantic-scholar`, pass `fields=title,abstract,year,authors,citationCount,externalIds`.
- `externalIds` returns DOI, arXiv ID, PubMed ID — map `doi` /
  `doi_normalized` to DOI resolver, Crossref, and OpenAlex; `arxiv_id` to
  arXiv; `pmid` to PubMed; and `pmcid` to PMC / PubMed E-utilities. Do not
  treat Semantic Scholar alone as publication truth.
- If no Semantic Scholar API key is configured, or if MCPs are absent or fail to
  launch, fall back to `WebSearch` / `WebFetch` and mark retrieval quality
  accordingly in the status banner (`ILLUSTRATIVE`).

## 7.2 Ground novelty and gap claims in search — or scope them

"No one has studied X", "this is novel", "there is no evidence for Y", and
similar **absence** claims are only as strong as the search behind them. A single
query — or one that stopped on a rate-limit — cannot support "there is no source
for X". For any gap / novelty / "no evidence" statement, do one of:

- **(a) Search-back it.** Run a documented multi-source search — several queries
  across more than one database, including the question's **own domain** (e.g. a
  UASN question must actually query the underwater-sensor / deployment literature,
  not just generic ML) — and record the queries, databases, and the zero-hit
  result in `03_evidence_plan.md` / `retrieval_log.jsonl`. Only then may the
  synthesis call it a genuine gap.
- **(b) Scope it honestly.** If the search was partial (rate-limited, one
  database, snippets only), phrase the claim strictly as a **run-scoped absence**
  and state the search limitation **inline in the reader path** — "no supporting
  source surfaced in this run's limited search," not a bare "no evidence exists."
  Do not bury the limitation in an appendix caveat while the reader-path text
  reads as an established gap.

Stage 5 must not upgrade a run-scoped absence into an unqualified novelty claim.

## 8. Require source identifiers for external facts

Any claim about the external world (`fact`/`inference`) presented as supported
must reference at least one `S-###` source, with a URL when available. A
supported claim with no source is invalid — downgrade it or cite it. A claim
marked `direct_support` must also reference at least one `E-###` evidence record
with an exact locator (page/section/table/figure/equation/clause/paragraph hint).
Relevance is not entailment: a real paper or similar title is not proof that the
source supports the specific atomic claim.

**Evidence appraisal (optional, additive).** Entailment (§7's `verdict`) says
whether a passage supports a claim; it says nothing about the *source study's*
quality. When useful, add an `evidence_appraisal` block to
`03_evidence_verdicts.jsonl` grading `methodological_risk`, `inference_type`,
`independent_replication`, and `currency` (ordinal, each optional, `rationale`
required whenever the block exists — see
[`templates/evidence_verdict.json`](templates/evidence_verdict.json)). This is
**advisory only** — `verify.py` checks its shape, never lets it change any
score, gate, or verdict.

## 9. End with a quality gate

Run an independent review (do not let the synthesis grade itself). Check for:
claims without sufficient evidence, citation mismatch, overconfident wording,
missing stakeholder perspectives, source concentration, dependence on low-quality
sources, unresolved contradictions hidden by the synthesis, recommendations not
justified by evidence, missing time sensitivity, hidden value judgements,
abstract-only overclaiming, publication version/retraction warnings, missing
evidence locators, and scope expansion (`some → all`, `simulation → deployment`,
`associated with → causes`, `metric A → superior overall`).
Emit one verdict in `06_quality_gate.json`:

`STRUCTURAL_PASS` · `STRUCTURAL_PASS_WITH_CAVEATS` · `REVISE` · `BLOCKED_PENDING_EVIDENCE`

The `STRUCTURAL_` prefix says what actually passed: referential/formal integrity,
not truth. `06_quality_gate.json` always also carries a constant
`epistemic_validity: "not_established"` field — a standing caveat, not a
computed judgement — so the verdict name alone can never be read as an epistemic
guarantee; see `docs/` and `CLAUDE.md` for the full honesty rationale. This is
separate from `status.level` (`PASS`/`ILLUSTRATIVE`/`UNVERIFIED`, §7), which is
never renamed by this.

**Optional human review.** A person may add a `human_review` block to
`06_quality_gate.json` after `verify.py --write` has run — `reviewer`,
`override_verdict`, a required `rationale`, and `at` (see
[`templates/quality_gate.json`](templates/quality_gate.json)). `verify.py`
never authors this block's content, only validates its shape when present, and
carries it forward unchanged through every later `--write`/`--recheck` so a
re-run cannot silently discard it. The machine-computed `status` is **never**
overwritten by it — the report shows both, clearly labeled, side by side.

## 10. Caveat high-stakes output

Do not present output as professional, legal, medical, financial, or policy
advice. State that the brief supports — and does not replace — domain expertise,
source verification, and accountable human decision-making.

**Make it a real gate, not just a caveat (optional, additive).** Stage 6 may add
`high_stakes_assessment` to `06_quality_gate.json`: `is_high_stakes`, `domain`
(one of `policy`, `finance`, `medicine`, `safety`, `security`, `institutional`,
`architecture`, or `other` — the set `verify.py` validates; §6 triggers that
fall outside it, such as research design, map to `other`), a `recommendation_posture`
(`full_recommendation` | `conditional_recommendation` |
`abstain_pending_evidence` | `abstain_requires_expert_signoff`), and a required
`rationale`. `verify.py` never classifies these fields itself — that is a
judgment call — but it does enforce one consistency rule: if `is_high_stakes`
is true and a `pivotal` claim/contradiction (per `decision_criticality.json`)
rests on weak evidence (`contested`/`unsupported`/`partially_supported`/
`insufficient`), `recommendation_posture` must be one of the `abstain_*` values
— staying at `full_recommendation` in that state is flagged. When posture is
`abstain_*`, `05_decision_brief.md` must say so plainly ("this recommendation
is withheld pending stronger evidence / expert sign-off"), not bury it under a
confident bottom line. See
[`templates/quality_gate.json`](templates/quality_gate.json).

---

## Invocation examples

```text
Use Storm Council to investigate whether reinforcement learning is appropriate for university course timetabling.

Use Storm Council in hub-and-spoke mode to compare OR-Tools CP-SAT and MIP for university course timetabling.

Use Storm Council in council mode to evaluate whether a deep-RL controller should replace rule-based routing in an underwater sensor network.

Use Storm Council to prepare a decision brief on [TOPIC].
```
