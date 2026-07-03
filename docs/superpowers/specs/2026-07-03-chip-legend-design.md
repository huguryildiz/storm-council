# Design: In-report Chip Legend

**Date:** 2026-07-03
**Status:** Approved (pending spec review)

## Problem

The HTML report renders ~14 distinct families of status chips (contradiction
status, publication identity, decision criticality, etc.). A reader who opens a
shared report has no way to learn what a chip like `unresolved`,
`PUBLISHED_VERIFIED`, or "Might flip the decision" means. Even the author does
not have the full vocabulary memorized.

## Goal

Any reader can, on the same page, discover the meaning of every status chip the
report can display — without an external companion document.

## Decision summary

- **Mechanism:** one collapsible "Chip legend" panel (not per-chip tooltips).
  Tooltips were rejected: they require touching every chip render site across
  ~14 files (invasive, scattered diff) and do not work in print/mobile.
- **Placement:** end of the **report tier** (`sec(..., tier="report")`), so it
  appears in both `--layer report` shares and the full `--layer all` version.
  Default **collapsed** so it never crowds the main reading path.
- **Content:** the **full** vocabulary, grouped by family — a stable reference
  key, like a map legend. Presence-gating (show only families that appear in
  this particular report) was rejected: it couples the legend to every data
  shape and adds code for little gain. YAGNI.
- **Language:** glosses in **English**, matching the report.

## Architecture (3 surgical touch points)

### 1. New file: `scripts/report/components/legend.py`

Follows the existing `components/` pattern (`badges.py`, `icons.py`).

- `LEGEND_GROUPS`: the single content source — an ordered list of
  `(group_title, [(tone_class, label, gloss), ...])`. `gloss` is a short
  English explanation. This is the only genuinely new content the feature adds.
- `legend_html() -> str`: renders a `<details class="legend">` (collapsed by
  default — no `open` attribute) with a `<summary>` and one block per group.

  **Key reuse point:** each row's color swatch **is** the real chip markup —
  `<span class="tag open">unresolved</span>` — so legend colors reuse the exact
  `.tag` CSS classes and can never drift from the live chips. The function takes
  no data argument (the vocabulary is static).

### 2. `scripts/report/layers/document.py`

Add a single call near the end of `build()`:

```python
sec("Chip legend", legend_html(), "report")
```

`sec(title, html, tier)` already gates by tier; `tier="report"` makes the legend
visible in the `report` and `all` layers, absent from `brief` and the
appendix-only layer. **No chip render code is touched.**

### 3. `scripts/report/styles.css`

Add minimal `.legend` layout styling only (the `<details>`/`<summary>` and a grid
for the group rows). Color swatches reuse existing classes:
`.tag.open/.part/.done/.kind`, `.green/.red` (status banner), and `verdict-*`.

## Content inventory (14 groups)

The legend documents these families (values already established from the code):

1. Contradiction status — `unresolved`, `partly`, `resolved`
2. Claim evidence support — `supported`, `partial`, `unsupported`, `contested`, `refuted`
3. Evidence strength — `strong`, `moderate`, `weak`, `unsupported`
4. Deliberation move — `support`, `challenge`, `qualification`, `request evidence`, `reframing`
5. Source class — `peer-reviewed`, `preprint`, `official`, `gray literature`, `run log`
6. Publication identity — `PUBLISHED_VERIFIED`, `PREPRINT_VERIFIED`, `METADATA_PARTIAL`, `UNRESOLVED`, `RETRACTED`, `SUPERSEDED`, `CORRECTED`, `DUPLICATE_VERSION`
7. Access / extraction — `abstract-only`, `metadata-only`, `full_text`
8. Entailment verdict — `entails`/`does_not_entail`/`partial`/`uncertain`; scope `yes`/`narrowed`/`overclaimed`/`uncertain`
9. Argument support — `passage-checked`, `partial/review`, `metadata only`, `not checked`
10. Recheck / refresh — `retracted`, `unavailable`, `superseded`, `corrected`, `unchanged`, `not re-checked`
11. Decision criticality — `pivotal`, `contributing`, `peripheral`
12. Resolution-plan impact — `would_flip`, `might_flip`, `unlikely_to_change`
13. Status level — `pass`/`verified`/`source_checked` (green), `pass_with_caveats`/`caveats`/`illustrative` (neutral), `revise`/`blocked` (red)
14. Tripwire type — `manual_watch`, `auto_recheckable`

Each row pairs the live chip swatch with a one-line English gloss.

## Testing

Add a test under `tests/`:

- The rendered report contains the legend panel.
- It contains a known `label` + its `gloss` (e.g. `unresolved` → its explanation).
- It is **collapsed by default** (`<details class="legend">` without `open`).
- Swatches use real `.tag` classes (assert the markup reuses `class="tag ..."`).

## Non-goals

- No per-chip tooltips.
- No presence-gating / dynamic filtering of families.
- No changes to any chip's existing rendering, colors, or labels.
- No new colors or CSS variables beyond layout for `.legend`.
