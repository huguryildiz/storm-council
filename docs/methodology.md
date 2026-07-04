# Methodology

Storm Council is built on one principle:

> **Parallel answers are not the same as collective reasoning.**

Running five personas and concatenating their outputs produces breadth, not
scrutiny. Storm Council instead makes perspectives examine one another's claims,
evidence, assumptions, and uncertainties before anything is synthesised.

## 1. Research-first workflow

The decision is framed *before* research begins (Stage 1). Naming the decision,
its scope, the stakeholders, and "what would change my mind" exposes ambiguity
early and gives every later stage acceptance criteria to aim at.

## 2. Perspective diversity

Stage 2 charters several research lenses. The defaults — practitioner, academic,
skeptic, economist, historian — were chosen because they *systematically* attend
to different evidence (deployment reality, peer-reviewed results, reproducibility
and incentives, cost and opportunity cost, historical precedent). Each lens
declares its own likely blind spots, so the system reasons about its own gaps.
Lenses are configuration, not fixed roles.

## 3. Evidence / claim separation

Stage 3 records claims as structured data with an explicit `claim_type`
(fact / inference / forecast / assumption / recommendation) and `evidence_status`
(supported / partially_supported / unsupported / contested /
source_needed_hypothesis). Facts must cite a stable source ID; unsupported
claims are labelled, never silently upgraded into conclusions. Negative evidence,
run-scoped hypotheses still awaiting sources, and *absence* of evidence are
recorded explicitly.

Stage 3 also separates **publication identity** from **claim-to-source
entailment**. A paper can exist and be topically relevant without supporting a
specific claim. For direct support, Storm Council records an `evidence_id` with
an exact locator (page/section/table/figure/equation/clause/paragraph hint), a
short excerpt, a content-verification status, and the source scope
(benchmark/dataset, metric, baseline, conditions, time horizon, and deployment
vs simulation context). Stage 3b then records `03_support_packets.jsonl`: local
quoted-passage packets whose source text lives under `source_material/` and is
hashed. Abstract-only evidence cannot directly support strong empirical,
causal, comparative, quantitative, or safety-critical claims.

Phase 4 adds a separate verdict artifact, `03_evidence_verdicts.jsonl`, for
LLM-assisted or human passage-to-claim judgement. Each verdict names the
`claim_id`, `evidence_id`, and `packet_id`, records claim atoms, `verdict`
(`entails`, `partial`, `does_not_entail`, `uncertain`) and `scope_preserved`
(`yes`, `narrowed`, `overclaimed`, `uncertain`), and includes a short
rationale. `uncertain` is a valid downgrade, not a failure to hide.

## 4. Contradiction-ledger logic

Stage 4 compares claims across lenses and classifies each conflict:

- **contradiction / tension** — the claims genuinely disagree;
- **scope_difference** — they are about different parts of the problem;
- **definition_conflict** — they use a key term differently;
- **evidence_gap** — the comparison that would settle it has not been done;
- **evidence_conflict** — sources point in different directions;
- **version_conflict** — preprint / accepted manuscript / publisher versions
  differ, or one source is corrected, superseded, or retracted.

Each conflict carries an evidence balance, a resolution status, a next question,
and a human-review flag. Consensus is never forced; an honest "unresolved" is a
valid and valuable output.

## 5. Bounded deliberation (Council Mode)

When stakes are high or evidence is contested, the moderator runs cross-
examination. To avoid "agents talk forever", deliberation is bounded:

- a limited, *selected* set of claims is cross-examined (those in conflict,
  contested, or low-confidence first);
- each message is a single structured move — support, challenge, qualification,
  request-for-evidence, or reframing;
- deliberation runs on an **escalation budget**, not a flat cap: a baseline of
  2 rounds / ~5 items per lens, extendable to a hard ceiling of 4 rounds / 10
  items when a new high-impact contradiction keeps appearing (see `SKILL.md`
  §6). It stops earlier — a "dry round" — as soon as no new high-impact
  contradiction appears.

## 6. Source-mapped synthesis

Stage 5 integrates without erasing disagreement: strongest findings, confidence-
ranked claims, evidence gaps, decision options with honest evidence strength, a
Mermaid argument map connecting question → claims → sources → tensions → actions,
and a one-page decision brief. The main disagreements are carried forward, not
hidden.

## 7. Adversarial review

Stage 6 is an independent, deterministic artifact reviewer. It audits citation integrity,
overconfident wording, missing perspectives, source-concentration bias,
dependence on low-quality sources, contradictions hidden by the synthesis,
unjustified recommendations, missing time sensitivity, and smuggled value
judgements. It issues `STRUCTURAL_PASS`, `STRUCTURAL_PASS_WITH_CAVEATS`, `REVISE`,
or `BLOCKED_PENDING_EVIDENCE`, with explicit scores. Because the verdict is computed
rather than generated, the model does not hand-set the final quality gate.

The deterministic verifier is intentionally limited: it checks structural and
machine-checkable preconditions (IDs, source links, DOI shape, duplicate DOI,
retracted/superseded flags, direct-support locators, abstract-only gating,
comparative-claim scope fields, obvious overclaiming language, and the
presence/shape/outcome of evidence verdict records). It does not pretend to
solve semantic entailment by itself; passage-to-claim judgement and scope
interpretation remain LLM-assisted/human-review tasks that must be documented in
the artifacts.

## 8. Provenance and recheck

After verification, a bundle can be sealed with `verify.py --seal`. The seal is a
local SHA-256 integrity manifest, not authenticity proof. A later
`verify.py --check-seal` confirms whether the bundle is byte-identical to that
manifest.

Finished bundles can be manually rechecked with `verify.py --recheck`. Recheck
re-runs publication-identity adapters and emits `refresh_diff.json` plus
`refresh_report.md`. It does not schedule monitoring and does not rewrite claims
or decisions automatically.
