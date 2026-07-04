# Safety and limitations

Storm Council is decision-*support*. It is designed to make uncertainty and
disagreement visible — not to remove the human from the decision.

## Model hallucination risk

A real LLM adapter can fabricate claims or sources. Storm Council mitigates this
by requiring source IDs and by running an independent citation-integrity check,
but it cannot guarantee a model did not invent a plausible-looking source.
**Verify sources before relying on them.**

## Retrieval quality risk

If a retrieval adapter returns weak, outdated, or biased material, the
downstream claims inherit those flaws. The reviewer deterministically flags
low-credibility sources; source concentration is only a qualitative question
posed to the stage-6 review, not a guaranteed, deterministically-computed check.
Garbage in still degrades the output.
Configured MCP servers are optional runtime dependencies; a run should record
which retrieval tools actually returned evidence.

## Source bias

Over-reliance on a single publisher, venue, or viewpoint skews conclusions. The
review stage asks whether one lens's voice dominated and flags supported claims
that lean on low-credibility sources.

## False consensus

The biggest failure mode of multi-agent tools is manufacturing agreement. Storm
Council treats disagreement as a first-class artifact and explicitly checks for
"unresolved contradictions hidden by the synthesis." An honest `unresolved` is
preferred to a fake consensus.

## Measured verifier coverage

Storm Council's deterministic checks are regression-tested against the offline
benchmark in [`docs/benchmark.md`](benchmark.md). The current suite measures
false pass/block behavior plus locator, source-identity, overclaim,
abstract-only, and contradiction carry-through cases. Treat those numbers as
coverage for the saved fixture set, not proof that future model output is
correct.

## Over-automation risk

Scores are heuristic decision-support, not ground truth. A `STRUCTURAL_PASS`
means the artifacts cleared the integrity checks — not that the recommendation
is correct.
Do not wire the quality gate to an automated action without human review.

## Domain-expert review

For anything consequential, a domain expert must review the claims, sources, and
contradictions. The brief is a starting point for that review, not a substitute.

## Provenance sealing is integrity, not authenticity

`verify.py --seal` hashes every artifact into `provenance_manifest.json`, and
`--check-seal` re-hashes to report PASS / ALTERED. This proves a bundle is
**byte-identical to what was sealed** — it does **not** prove *who* sealed it. The
manifest is unsigned, so anyone with write access can alter a file and regenerate the
manifest to match; a rewritten manifest is not detected. Treat a PASS as a convenience
integrity check that supports — never replaces — organizational chain-of-custody
controls, and never as legal proof of non-tampering.

## Sensitive / high-stakes uses

Storm Council is **not** professional, legal, medical, financial, or policy
advice. Topics in those areas should use Council Mode and carry explicit
caveats; they still require qualified human judgement.

## Personal data

Do not put personal or confidential data into topics, claims, or sources. The
artifacts are plain files and may be shared; treat them accordingly.
