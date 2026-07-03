# Ablation Benchmark Protocol

**Question:** does the Storm Council workflow measurably reduce citation
fabrication, misattribution, and scope inflation compared to cheaper ways of
asking the same model the same question?

This is the project's own honesty test. The claim "deterministic gates and
evidence tiers reduce bullshit" is itself a claim, and until this benchmark has
numbers it is unsupported.

## Arms

| Arm | Name | What runs |
|---|---|---|
| A | `bare` | The model answers from its own knowledge. No retrieval tools. Asked to cite specific sources (authors, year, venue, DOI where known). Measures the fabrication baseline. |
| B | `search_lite` | Single-pass agentic answer with live retrieval (paper-search / web search). One pass, no verification machinery, no contradiction ledger. Approximates generic "deep research" tools. |
| C | `storm_council` | The full six-stage workflow. Claims come from the run's `03_claims.jsonl`; source identifiers from `03_source_registry.csv`. |

All arms use the same underlying model family. Arm outputs are normalized to
one shape (`claims.jsonl`):

```json
{"claim_id": "A1-01", "question_id": "Q-001", "arm": "bare",
 "claim_text": "one atomic proposition",
 "citations": [{"ref": "Author (Year) Title", "doi": "10...", "arxiv_id": null, "url": null}]}
```

## Audit

Every claim-citation pair gets one audit record (`audit/audit.jsonl`), produced
by an auditor that did **not** write the answer, using live retrieval and the
full-text acquisition ladder (SKILL.md §7.1):

```json
{"question_id": "Q-001", "arm": "bare", "claim_id": "A1-01",
 "citation_ref": "...",
 "source_resolves": true,
 "access": "full_text | abstract_only | metadata_only | unresolved",
 "entailment": "entails | partial | does_not_entail | uncertain | not_applicable",
 "scope": "yes | narrowed | overclaimed | uncertain | not_applicable",
 "notes": "one sentence tied to the passage",
 "judge_type": "llm_assisted",
 "human_reviewed": false}
```

Audit rules:

- `source_resolves = false` only when the cited work cannot be found in any
  bibliographic database under any plausible title/author/DOI variant —
  that is a **fabricated citation**. A wrong year or venue with the right paper
  resolves, but note the error.
- `entailment` is judged only against actually retrieved text at the recorded
  `access` tier. Metadata-only resolution ⇒ `uncertain`, never `entails`.
- Uncited factual claims are recorded with `citation_ref = null`,
  `source_resolves = null`, `entailment = not_applicable`; they feed the
  unsupported-assertion rate.
- `judge_type` is honest: `llm_assisted` until a human confirms a record and
  flips `human_reviewed`. Headline numbers from unreviewed audits must be
  labeled **PILOT / LLM-assisted** wherever reported.

## Metrics (computed by `scripts/ablation.py`, pure stdlib)

Per arm, over audited claim-citation pairs:

- **fabrication_rate** — unresolved citations / cited pairs audited
- **entailment_rate** — `entails` / pairs with a resolved source
- **misattribution_rate** — `does_not_entail` / pairs with a resolved source
- **overclaim_rate** — `overclaimed` / pairs with a scope judgement
- **full_text_share** — audits performed at `full_text` access / resolved pairs
- **uncited_claim_share** — factual claims with no citation / all claims
- **uncertain_share** — `uncertain` entailments / pairs with a resolved source
  (an honesty denominator: high uncertainty means the audit, not the arm, is the
  bottleneck)

The aggregator never judges content; it only counts audit records.

## Design limitations (read before quoting numbers)

1. **LLM-assisted audit.** Until `human_reviewed` is true on a record, the
   audit shares failure modes with the systems being measured. Human
   spot-checks of at least the `does_not_entail` and `unresolved` records are
   required before treating differences as real.
2. **Arm C predates the audit** in the pilot (claims come from the committed
   example bundles), so Arm C was produced without knowledge of this benchmark,
   but also on an earlier prompt version than Arms A/B.
3. **N is small.** Pilot = 2 questions. Nothing here is statistically
   significant; the pilot exists to prove the pipeline and to size effects, not
   to conclude.
4. **Same-family model throughout** — including auditors. Correlated errors
   are possible; an independent-model audit pass is future work.
5. Auditors see claim text (which reveals style); arm labels are stripped from
   audit inputs but true blinding is impossible.

## Running

```bash
# aggregate whatever runs/ and audit/ records exist:
python3 scripts/ablation.py benchmarks/ablation --write
# -> benchmarks/ablation/ablation_report.md + ablation_metrics.json
```

New questions go in `questions.jsonl` (`status: pool` → `pilot`/`active` when
run). New arms/runs live under `runs/<question_id>/<arm_dir>/claims.jsonl`.
