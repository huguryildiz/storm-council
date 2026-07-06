---
name: docs-as-claims
description: Use when maintaining a repo where documentation makes checkable claims about deterministic code (enum sets, gate thresholds, verifier/renderer behavior, CLI output) and committed example bundles carry provenance seals — doc-sync sweeps, drift fixes, corrections inside sealed example artifacts. Built from storm-council; applies to any spec-heavy repo with committed example runs.
---

# Docs as Claims, Examples as Sealed Data

## Overview

Two working assumptions drive everything here:

1. **Every doc sentence is a claim with a testable referent in code.** Enum lists, "same set as" statements, threshold values, CLI output shapes — all verifiable by opening the source. Verify; never trust.
2. **Every committed example bundle is data with internal duplication and a seal.** One fact (an author list, a title) lives in 4–5 sibling files, and a hash manifest notices every byte you touch.

## Doc-sync sweeps: how to break the work down

- **Sweep by drift class, not by file.** Recurring classes: enum omissions (a doc listing 4 of 7 values), behavior misdescriptions (doc says X produces Y; the code's constant excludes it), false "same set as" claims, stale file inventories, command examples that no longer match CLI output, template enums the code never emits. Pick a class, sweep the whole repo for it.
- **Fan out search agents, but treat their reports as leads, not findings.** Every sweep round produces false positives. Re-verify each reported discrepancy against the actual code yourself before editing anything.
- **Every confirmed discrepancy gets one of three explicit outcomes:** fix the doc, fix the code, or record it as a known gap in the claims-vs-implementation doc (PARTIAL row). Never silently skip; a gap you chose not to fix belongs in the docs too.

## Fix the class, not the instance

The two real misses in this repo's history were both class-vs-instance failures:

- An author-list correction was applied per-bundle, and one bundle's CSV row was missed — found only a day later.
- A stage-file omission was fixed in CONTRIBUTING.md while CLAUDE.md carried the identical sentence, still wrong.

After any fix, grep for the same string/pattern across the **entire** repo: the other example bundle(s), and every doc that mirrors the fact (README, CLAUDE.md, CONTRIBUTING, docs/, SKILL frontmatter vs. body — facts here are routinely quadruplicated).

## Verifying enum and behavior claims

- Doc lists enum values → open the code, diff the sets literally.
- Doc says two lists "are the same set" → diff both; in this repo that claim was false (one side lacked a value).
- Doc describes behavior → read the actual constant/branch, not another doc. (`_NEGATIVE_CHANGE` excluding `not_rechecked` contradicted two docs.)
- Templates are docs too: a template declaring an enum the CLI never writes is drift.

## Sealed example bundles

- **One fact, many files.** A source's metadata lives in `03_source_registry.csv`, `03_sources.bib`, `03_evidence_plan.md`, `report_data.json`, and the rendered HTML — and the renderer backfills from the sibling CSV. Fix all of them, re-render, then **diff the HTML and confirm only the intended span changed**.
- **Seal ordering is one-way.** Regenerating any artifact after `--seal` makes `--check-seal` report ALTERED. Sealing is the true last step. Before touching a sealed bundle, run `--check-seal`; if it is already ALTERED, say so in the commit and treat re-sealing as a separate, explicit decision — never re-seal as a side effect.
- **Audit snapshots are immutable.** Files that record what a benchmark run *produced* (e.g. ablation-arm claims snapshots) keep their errors on purpose. Correcting them destroys the audit record.

## Bibliographic honesty

- Titles/authors verbatim from resolved metadata — no paraphrase, no mnemonic prefixes ("SWAN: …" was a real bug; Crossref's title had no such prefix).
- Triangulate against ≥2 of Crossref / Semantic Scholar / OpenAlex before changing committed metadata. If a fuller author roster can't be independently verified, record only the verified subset and say why.
- A mismatch between registry and resolved metadata gets *recorded* (score-lowering mismatch entry), never silently overwritten.

## Before reporting done

- Full test suite; state the pass count in the commit message.
- `git status` on `examples/` (or wherever bundles are committed) must be clean after the test run — tests regenerating committed artifacts is itself a bug.
- Never hand-set quality-gate scores or verdict levels; the verifier computes them, and PASS requires that live retrieval actually happened.
- Commit message records three things: what was fixed, what was flagged-but-deliberately-not-fixed (and where that's now documented), and the bundle's seal state if touched.

## Red flags — stop and check

- "The other bundle presumably got the same fix" → check its files directly.
- "The docs say the two enum lists match" → diff the code's lists.
- "I'll just re-render the report after sealing" → that breaks the seal round-trip.
- "The sweep agent reported N discrepancies, apply them all" → several are false positives; verify each one.
- "This benchmark snapshot has a wrong citation, I'll fix it" → it's an audit record; leave it.
