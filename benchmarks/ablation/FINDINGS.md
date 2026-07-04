# Pilot findings — 2026-07-03 run

**Status: PILOT / LLM-assisted audit, N=2 questions, 0% human-reviewed.**
Read PROTOCOL.md "Design limitations" before quoting. The numbers live in
`ablation_report.md` / `ablation_metrics.json`; this file records what the
numbers alone hide.

## Headline reading (with honest caveats)

- **Fabricated citations: only the bare arm invented a paper.** A1-10 cites a
  HotNets 2019 paper ("Is Deep RL Ready... Traffic Splitting", Meng/Rao/Zeng)
  that six databases could not find under any variant; its DOI belongs to a
  different paper. The bare arm also attached a wrong arXiv ID (A2-03 →
  an unrelated NLP paper) and a wrong venue (A1-13: AAAI paper cited as
  SIGMETRICS PER). Retrieval-backed arms (B, C) invented no sources.
- **storm_council's 2% "fabrication" is not an invented paper** — it is two
  self-referential `run_log` citations (C1-12, C2-26: the run citing its own
  search log), which the auditors correctly refused to count as external
  sources. `verify.py` already flags exactly these claims
  (`run_log-only support`), so the deterministic gate and the independent
  audit agree.
- **Entailment-rate comparison across arms is NOT apples-to-apples.**
  storm_council's claim set (54) includes inference/forecast/recommendation
  claims that auditors were instructed to grade "partial" when the source
  supports the factual basis but not the synthesis step; the bare/search_lite
  arms mostly emitted narrow factual claims. C's 33% entails + 57% partial
  therefore reflects claim-type mix as much as grounding quality. A
  fact-claims-only slice is needed before reading this row as a ranking.
- **The bare arm's honesty profile:** 19% of its claims carried no citation at
  all, and 20% of its resolved citations could only be audited at metadata
  level (uncertain). Its 50% entailment rate is computed over the claims it
  *did* cite — survivor bias built in.
- **search_lite looked best on entailment (68%) but showed the
  characteristic single-pass failure mode:** real sources cited for things
  they don't quite say — 10% overclaim rate (highest of the three arms),
   a wrong-paper URL (B1-02: SWAN ref linking a B4 page), a citation to a
  "search result summary", and one flat does_not_entail (B2-12: a policy doc
  cited for an expert-consensus statement it never makes).

## Independent cross-arm finding: registry author corruption in Arm C

Both example bundles carry the same defect class: the paper resolves (DOI,
title, content all correct) but the **author list stored in
`03_source_registry.csv` is wrong** — S-001/Teal in network_flow_rl (11 claims
affected) and S-006/IMF note in ai_jobs_policy (10 claims affected, plus a
transliterated author name on S-011). This is precisely the failure the
SKILL.md §7.1 Semantic Scholar × OpenAlex metadata double-check targets; these
bundles predate that rule.

**Correction applied (2026-07-03).** Author lists were re-verified against
Crossref, Semantic Scholar, and OpenAlex, then fixed in each bundle's
`03_source_registry.csv`, `03_sources.bib`, and (where present)
`03_evidence_plan.md`, and the reports were re-rendered. The committed example
seals are not currently intact; see `docs/examples.md` for the current
`--check-seal` caveat.

- **S-001 / Teal** → Zhiying Xu; Francis Y. Yan; Rachee Singh; Justin T. Chiu;
  Alexander M. Rush; Minlan Yu (was an unrelated 12-name list).
- **S-011 / Hötte et al.** → Kerstin Hötte (was the transliteration
  "Kirsten Hotte").
- **S-006 / IMF SDN 2024/002** → Fernanda Brollo. All three databases credit
  only Brollo as the registered author for DOI `10.5089/9798400277177.006`; the
  prior eight-name list named people not credited to that DOI, and a fuller
  team roster could not be independently verified (IMF cover page returns 403),
  so the correction uses the verified lead author rather than an unverifiable
  list.

The Arm-C `claims.jsonl` snapshots under `runs/` are deliberately left
**unchanged** — they record the citations exactly as the audited run produced
them, which is the evidence for this finding.

## What this pilot does and does not establish

Does: the pipeline works end-to-end; the audit catches real, specific defects
in all three arms; fabrication concentrated in the no-retrieval arm as
predicted; the deterministic verifier's flags were corroborated independently.

Does not: rank the arms with statistical confidence (N=2 questions,
LLM-assisted audit, claim-type mix confound). Before quoting a ranking:
human-review at minimum every `unresolved`, `does_not_entail`, and
`overclaimed` record; add a fact-claims-only metric slice; run more pool
questions with all three arms generated fresh in the same week.
