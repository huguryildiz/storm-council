# Stage 6 prompt · Adversarial Review

> Peer-review the briefing — score confidence, name the weakest claim, check
> for bias, find a missing perspective, assign a grade — but run every check as
> an **independent reviewer with a computed verdict**: the synthesis does not
> get to grade itself, and the scores are produced by `verify.py`, not asserted
> by the model.
>
> Writes: `06_adversarial_review.md` + `06_quality_gate.json`. Shape:
> [`../templates/quality_gate.json`](../templates/quality_gate.json).

---

Independently review the synthesis for **{{topic}}**. Do **not** let the stage-5
author grade its own work — adopt a reviewer stance whose job is to find what is
weak.

**Reviewer independence.** Run this review as its own subagent dispatch, in a
fresh context that has not seen the Stage 5 synthesis conversation's reasoning
trace — only the written artifacts (`05_synthesis.md`, `05_decision_brief.md`,
`03_claims.jsonl`, etc.). A reviewer that shares the author's context can be
anchored by the author's own framing instead of checking it independently. If a
fresh dispatch is not possible (e.g. a single-context Hub-and-Spoke run), do not
pretend otherwise — record `reviewer_independent_context: false` in
`run_manifest.json` (see
[`../templates/run_manifest.json`](../templates/run_manifest.json)) so the
constraint is visible, the same honesty pattern already used for lens dispatch
mode.

Write `06_adversarial_review.md` auditing, with specific claim/source/
contradiction IDs as evidence:

1. **Confidence scores** — for each headline finding, a credibility score and a
   one-line justification (the seed's 1–10 scoring).
2. **Weakest link** — the claim you trust least, and the *specific* evidence
   needed to confirm or kill it (the seed's "weakest link" question).
3. **Bias check** — is any single lens over-represented? Did one voice dominate
   the synthesis? Is source concentration distorting the picture?
4. **Missing perspective** — is there a sixth lens whose inclusion would change
   the conclusions? Name it and what it would add.
5. **Integrity audit** — citation mismatches, supported claims with no source,
   overconfident wording, low-quality-source dependence, contradictions hidden
   by the synthesis, recommendations not justified by evidence, missing time
   sensitivity, smuggled value judgements.
6. **Publication/content verification audit** — identify any source that is only
   metadata- or abstract-level, any missing DOI/version/retraction status, any
   `direct_support` claim without a page/section/table/figure/equation/clause/
   paragraph locator, any secondary citation used instead of a primary source,
   any missing `03_support_packets.jsonl` packet or `03_evidence_verdicts.jsonl`
   entry for located direct/strong/comparative support, any support packet whose
   quote is not present in local `source_material/`, any `does_not_entail` or
   `overclaimed` verdict, and any claim whose wording exceeds the cited source's
   scope. Target packet IDs (`P-###`) and evidence IDs (`E-###`) as well as
   claim IDs (`C-###`).
7. **Overall note** — if a tough external reviewer graded this brief, what grade
   and what must be fixed first (the seed's "Stanford professor" check).

Then compute the verdict **deterministically** — do not hand-set the scores:

```bash
python3 scripts/verify.py <output_dir> --write
```

If the run includes `03_support_packets.jsonl` and `03_evidence_verdicts.jsonl`,
treat them as inspectable passage-support audit artifacts. Packets bind a claim
and evidence ID to a local quoted passage; verdicts record `verdict` (`entails`
| `partial` | `does_not_entail` | `uncertain`) and `scope_preserved` (`yes` |
`narrowed` | `overclaimed` | `uncertain`) for each judged packet. `uncertain`
is a valid non-fatal verdict that must downgrade confidence rather than fake
support.

`verify.py` checks reference integrity plus deterministic publication/content
guards (duplicate/malformed DOI, retracted/superseded source flags,
direct-support locator requirements, support packet path/hash/quote checks,
abstract-only gating, comparative-claim scope fields, obvious overclaiming
language, and presence/shape/outcome of LLM-assisted or human evidence
verdicts). It does **not** decide semantic entailment itself. It computes five
scores (coverage, traceability, argument-support, contradiction-handling,
recommendation-support), writes `06_quality_gate.json` with one verdict —
`STRUCTURAL_PASS` · `STRUCTURAL_PASS_WITH_CAVEATS` · `REVISE` ·
`BLOCKED_PENDING_EVIDENCE` — and patches `report_data.json`.

**Honesty rule:** the report's status banner may show a green / `PASS` state
**only** if live retrieval/verification actually happened. If sources were not
verified, mark the run `ILLUSTRATIVE` / `UNVERIFIED`. Never fake a verification
badge, and never talk the reviewer into approving weak work — the verdict is
computed, not negotiated.

## Real high-stakes gate (optional, additive)

If the topic is high stakes under the quality-gate domain enum (policy, finance,
medicine, safety, security, institutional decisions, system architecture, or
another domain that should be recorded as `other`), add
`high_stakes_assessment` to `06_quality_gate.json` by hand (verify.py never
authors it, only validates it):

- `is_high_stakes` — your honest classification, true/false.
- `domain` — one of `medicine|policy|finance|safety|security|institutional|architecture|other`.
- `recommendation_posture` — `full_recommendation` when the pivotal evidence
  is solid; `conditional_recommendation` when the recommendation depends on a
  stated condition; `abstain_pending_evidence` or
  `abstain_requires_expert_signoff` when a `pivotal` claim/contradiction (per
  `decision_criticality.json`) rests on weak evidence
  (`contested`/`unsupported`/`partially_supported`/`insufficient`) — running
  `verify.py --write` flags `full_recommendation` in that state as an issue.
- `rationale` — required, non-empty: why this posture given the pivotal
  claims' evidence strength.

When posture is one of the `abstain_*` values, `05_decision_brief.md` must say
so plainly — "this recommendation is withheld pending [stronger evidence /
expert sign-off]" — not bury it under a confident bottom line.
