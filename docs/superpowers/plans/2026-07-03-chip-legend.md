# Chip Legend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add one collapsed "Chip legend" panel to the report so a reader can look up what every status chip means, on the same page.

**Architecture:** A new static module `report/components/legend.py` holds the full chip vocabulary as `LEGEND_GROUPS` and renders a collapsed `<details>` block whose color swatches reuse the live `.tag` CSS classes. `document.py` renders it once via `sec("Chip legend", legend_html(), "report")`; `styles.css` gets minimal `.legend` layout. No existing chip render code changes.

**Tech Stack:** Pure Python stdlib (matches the rest of `scripts/report/`); `unittest` for tests.

## Global Constraints

- Pure Python stdlib only — no third-party imports.
- Native arm64 Python: prefer `/opt/homebrew/bin/python3.12`.
- Report language is English — all glosses in English.
- Never touch existing chip rendering, colors, or labels. Reuse existing `.tag open/part/done/kind` classes only; add no new colors or CSS variables beyond `.legend` layout.
- HTML text goes through `e()` (`report.components.base.e`).

---

### Task 1: Legend module

**Files:**
- Create: `scripts/report/components/legend.py`
- Test: `tests/test_render_report.py` (add two methods to the existing `RenderReportTest`)

**Interfaces:**
- Consumes: `report.components.base.e` (HTML-escape).
- Produces: `LEGEND_GROUPS: list[tuple[str, list[tuple[str, str, str]]]]` and `legend_html() -> str` (no arguments; returns a collapsed `<details class="legend">…</details>` string).

- [ ] **Step 1: Write the failing tests**

Add these two methods inside `class RenderReportTest` in `tests/test_render_report.py`:

```python
    def test_report_includes_chip_legend(self):
        html = render_report.build({"title": "A decision"})
        # Present, and collapsed by default (no `open` attribute).
        self.assertIn('<details class="legend">', html)
        self.assertNotIn('<details class="legend" open', html)
        self.assertIn("Chip legend", html)
        # A known label + its gloss, and the swatch reuses a real .tag class.
        self.assertIn('<span class="tag open">unresolved</span>', html)
        self.assertIn("Open disagreement, not yet settled.", html)

    def test_chip_legend_absent_from_brief_layer(self):
        html = render_report.build({"title": "A decision"}, layer="brief")
        self.assertNotIn('class="legend"', html)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `/opt/homebrew/bin/python3.12 -m unittest tests.test_render_report -v`
Expected: both new tests FAIL (`'<details class="legend">'` not found in the rendered HTML).

- [ ] **Step 3: Create the legend module**

Create `scripts/report/components/legend.py` with exactly this content:

```python
"""Chip-legend panel: a collapsed reference key for every status chip the report
can display. One static, grouped `<details>` block; each swatch reuses the live
`.tag` CSS classes so legend colors never drift from the chips they document.

`tone` is a `.tag` class (open/part/done/kind). Values and tones mirror the
render sites in badges.py, document.py, deliberation.py, thresholds.py, and
metadata_adapters.py; where a live chip uses a bespoke class (strength, verdict,
criticality, impact, status banner, tripwire) the legend represents it with the
matching-color `.tag` tone rather than duplicating that class."""

from __future__ import annotations

from report.components.base import e

# (group_title, [(tone, label, gloss), ...])
LEGEND_GROUPS = [
    ("Contradiction status", [
        ("open", "unresolved", "Open disagreement, not yet settled."),
        ("part", "partly", "Partly reconciled; some tension remains."),
        ("done", "resolved", "Settled by the evidence."),
    ]),
    ("Claim evidence support", [
        ("done", "supported", "Cited sources back the claim."),
        ("part", "partial", "Partly backed; gaps remain."),
        ("open", "unsupported", "No source backs it yet."),
        ("open", "contested", "Sources disagree."),
        ("open", "refuted", "Evidence contradicts the claim."),
    ]),
    ("Evidence strength", [
        ("done", "strong", "Multiple solid sources agree."),
        ("part", "moderate", "Some support, with limits."),
        ("kind", "weak", "Thin or indirect support."),
        ("open", "unsupported", "No evidence supplied."),
    ]),
    ("Deliberation move", [
        ("done", "support", "One lens backs another's claim."),
        ("open", "challenge", "One lens disputes a claim."),
        ("part", "qualification", "Adds a caveat or scope limit."),
        ("kind", "request evidence", "Asks for a source or data."),
        ("kind", "reframing", "Recasts what the claim is about."),
    ]),
    ("Source class", [
        ("kind", "peer-reviewed", "Published after peer review."),
        ("kind", "preprint", "Unreviewed preprint."),
        ("kind", "official", "Government or standards body."),
        ("kind", "gray literature", "Reports, blogs, non-archival material."),
        ("part", "run log", "Output from this project's own run."),
    ]),
    ("Publication identity", [
        ("done", "PUBLISHED_VERIFIED", "Identity confirmed against a registry."),
        ("done", "PREPRINT_VERIFIED", "Preprint confirmed against a registry."),
        ("kind", "METADATA_PARTIAL", "Only partial metadata resolved."),
        ("kind", "UNRESOLVED", "Identity not confirmed."),
        ("open", "RETRACTED", "Withdrawn by the publisher."),
        ("part", "SUPERSEDED", "A newer version exists."),
        ("part", "CORRECTED", "A correction was issued."),
        ("part", "DUPLICATE_VERSION", "Duplicate of another entry."),
    ]),
    ("Access / extraction", [
        ("done", "full_text", "Full text was read."),
        ("part", "abstract-only", "Only the abstract was read."),
        ("kind", "metadata-only", "Only metadata was read."),
    ]),
    ("Entailment verdict", [
        ("done", "entails", "The passage supports the claim."),
        ("open", "does_not_entail", "The passage does not support it."),
        ("part", "partial", "Supports it only in part."),
        ("part", "uncertain", "Support could not be judged."),
        ("part", "scope: narrowed", "Claim is narrower than the source."),
        ("open", "scope: overclaimed", "Claim goes beyond the source."),
    ]),
    ("Argument support", [
        ("done", "passage-checked", "A quoted passage was verified."),
        ("part", "partial/review", "Checked in part; needs review."),
        ("kind", "metadata only", "No full text to check against."),
        ("kind", "not checked", "No entailment check ran."),
    ]),
    ("Recheck / refresh", [
        ("done", "unchanged", "No change since the first check."),
        ("open", "retracted", "Became retracted since the first check."),
        ("open", "unavailable", "Source could not be re-fetched."),
        ("part", "superseded", "A newer version appeared."),
        ("part", "corrected", "A correction appeared."),
        ("kind", "not re-checked", "This source was not re-checked."),
    ]),
    ("Decision criticality", [
        ("open", "pivotal", "Load-bearing; the decision hinges on it."),
        ("part", "contributing", "Adds weight but is not decisive."),
        ("kind", "peripheral", "Minor bearing on the decision."),
    ]),
    ("Resolution-plan impact", [
        ("open", "would_flip", "Settling it could change the decision."),
        ("part", "might_flip", "Settling it might change the decision."),
        ("kind", "unlikely_to_change", "Unlikely to change the decision."),
    ]),
    ("Status level", [
        ("done", "pass / verified / source_checked", "Live verification occurred."),
        ("kind", "pass_with_caveats / caveats / illustrative", "Partial or illustrative only."),
        ("open", "revise / blocked", "Did not pass the quality gate."),
    ]),
    ("Tripwire type", [
        ("done", "auto_recheckable", "Bound to a source event; can auto-recheck."),
        ("kind", "manual_watch", "A human must watch for this."),
    ]),
]


def legend_html() -> str:
    """Render the collapsed chip-legend `<details>` block."""
    groups = []
    for title, rows in LEGEND_GROUPS:
        row_html = "".join(
            f'<div class="legend-row"><span class="tag {tone}">{e(label)}</span>'
            f'<span class="legend-gloss">{e(gloss)}</span></div>'
            for tone, label, gloss in rows
        )
        groups.append(f'<div class="legend-group"><h4>{e(title)}</h4>{row_html}</div>')
    return (
        '<details class="legend"><summary>Chip legend — what the status labels mean</summary>'
        + "".join(groups)
        + "</details>"
    )
```

- [ ] **Step 4: Wire the legend into the report**

In `scripts/report/layers/document.py`, add the import near the other `from report.components...` / `from report.layers...` imports at the top of the file (around lines 14–18):

```python
from report.components.legend import legend_html
```

Then, inside `build()`, add this as the **last** `sec(...)` call — immediately before the code that assembles the collected tiers into the final HTML document (after the existing `sec("The question and the council", ...)` / charters block near lines 638–641):

```python
    sec("Chip legend", legend_html(), "report")
```

`sec(title, html, tier)` gates by tier; `"report"` renders it in the `report` and `all` layers, absent from `brief` and appendix-only.

- [ ] **Step 5: Add legend CSS**

Append to `scripts/report/styles.css` (end of file):

```css
  .legend summary{ cursor:pointer; font-weight:600; }
  .legend-group{ margin:12px 0; }
  .legend-group h4{ margin:0 0 5px; font-size:11px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); }
  .legend-row{ display:flex; gap:9px; align-items:baseline; margin:4px 0; }
  .legend-row .tag{ flex:0 0 auto; }
  .legend-gloss{ font-size:13px; color:var(--muted); }
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `/opt/homebrew/bin/python3.12 -m unittest tests.test_render_report -v`
Expected: PASS (all methods, including the two new ones).

- [ ] **Step 7: Run the full suite (no regressions)**

Run: `/opt/homebrew/bin/python3.12 -m unittest discover -s tests`
Expected: OK. If `tests/test_render_golden.py` fails because the golden HTML now includes the legend, regenerate the golden fixture per its module docstring/header instructions, confirm the only diff is the added legend block, then re-run.

- [ ] **Step 8: Commit**

```bash
git add scripts/report/components/legend.py scripts/report/layers/document.py scripts/report/styles.css tests/test_render_report.py
git commit -m "report: add collapsed chip-legend panel to the report tier"
```

---

### Task 2: Re-render committed example reports

**Files:**
- Modify: `examples/network_flow_rl/storm_council_report.html`
- Modify: `examples/ai_jobs_policy/storm_council_report.html`

**Interfaces:**
- Consumes: the `legend_html()` wiring from Task 1 (no new symbols).
- Produces: nothing new; refreshes committed artifacts so they show the legend.

- [ ] **Step 1: Re-render both example reports**

The committed examples are rendered with the full appendix (`--layer all`). Re-render each so the legend appears:

```bash
/opt/homebrew/bin/python3.12 scripts/render_report.py examples/network_flow_rl/report_data.json -o examples/network_flow_rl/storm_council_report.html --layer all
/opt/homebrew/bin/python3.12 scripts/render_report.py examples/ai_jobs_policy/report_data.json -o examples/ai_jobs_policy/storm_council_report.html --layer all
```

- [ ] **Step 2: Verify the legend is present**

Run: `grep -c '<details class="legend">' examples/network_flow_rl/storm_council_report.html examples/ai_jobs_policy/storm_council_report.html`
Expected: each file reports `1`.

- [ ] **Step 3: Confirm the diff is only the legend**

Run: `git diff --stat examples/`
Expected: only the two `storm_council_report.html` files changed. Spot-check `git diff examples/network_flow_rl/storm_council_report.html` shows the added `legend` block and no unrelated churn.

Note: these bundles are sealed. Re-rendering the HTML after sealing makes `verify.py --check-seal` report that one file as `altered` (documented behavior in CLAUDE.md). Do **not** re-seal as part of this plan unless the user asks — the working tree already had these examples modified before this work began.

- [ ] **Step 4: Commit**

```bash
git add examples/network_flow_rl/storm_council_report.html examples/ai_jobs_policy/storm_council_report.html
git commit -m "examples: re-render reports with chip-legend panel"
```

---

## Self-Review

- **Spec coverage:** mechanism = single collapsed legend panel (Task 1, Step 3 `legend_html`) ✓; placement = end of report tier via `sec(..., "report")` (Task 1, Step 4) ✓; full 14-group vocabulary (Task 1, Step 3 `LEGEND_GROUPS`) ✓; swatches reuse `.tag` classes (Task 1, Step 3 + test assertion) ✓; English glosses ✓; collapsed by default + tests (Task 1, Steps 1 & 6) ✓; CSS layout only, no new colors (Task 1, Step 5) ✓; example re-render so readers see it (Task 2) ✓.
- **Placeholder scan:** none — all code, commands, and expected outputs are literal.
- **Type consistency:** `legend_html()` is defined and called with zero arguments everywhere; `LEGEND_GROUPS` row shape `(tone, label, gloss)` matches the unpacking in `legend_html`.
