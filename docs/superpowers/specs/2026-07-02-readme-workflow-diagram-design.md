# README workflow diagram — design

## Purpose

Add a single visual diagram of Storm Council's actual six-stage pipeline to
`README.md`, so a first-time reader gets the stage → artifact shape at a
glance instead of only the existing `## ✅ What It Does` table.

## Visual language

- Light card, rounded rows, pastel left-accent stripes per row, monospace
  artifact filenames under each row title, numbered circular badges, one
  decision-diamond feedback loop, a row of file-type badges at the bottom for
  final outputs, and one dashed side box for optional artifacts — same shape
  as the user's second reference image.
- Colors are drawn from Storm Council's existing palette, not the reference's
  arbitrary pastels:
  - Brand violet (from `assets/icon.svg`: `#3D2E97` / lavender `#E7E2FF`) for
    Decision Frame and Render Report.
  - The five lens accent colors already used in `scripts/report/styles.css`
    (academic `#3b5bdb`, economist `#087f5b`, historian `#c47c08`,
    practitioner `#6741d9`, skeptic `#c92a2a`) for the Perspective Scan row's
    5-dot cluster icon.
  - Blue for Evidence Plan / Claims & Sources (`#3b5bdb`, same as the
    academic lens — evidence rows are academic-flavored by nature).
  - Rust for Contradiction Ledger (`#d9480f`), reusing the "broken link"
    glyph already drawn in `icon.svg`. Deliberately a different hue from the
    skeptic lens's crimson (`#c92a2a`) so the row isn't mistaken for "the
    skeptic's stage" — contradictions come from any pair of lenses.
  - Indigo (`#4263eb`) for Synthesis, graphite (`#495057`) for Adversarial
    Review — both distinct from all five lens hues and from brand violet, so
    no stage color is misread as "belonging to" a specific lens.

## Row-by-row content (numbered, top to bottom)

1. User Question — no artifact.
2. Decision Frame — `01_decision_frame.md` (+ optional `decision_tripwires.json`).
3. Perspective Scan — `02_perspective_scan.md` / `.json`; icon is a 5-dot
   cluster in the five lens colors (no separate row per lens).
4. Evidence Plan — `03_evidence_plan.md`.
5. Claims & Sources — `03_claims.jsonl` · `03_sources.bib` ·
   `03_source_registry.csv`.
6. Contradiction Ledger — `04_contradiction_ledger.md` ·
   `04_contradictions.json`.
   - Decision loop directly after this row: "New high-impact contradiction? "
     Yes → Council Mode cross-examines, bounded ≤2 rounds (loops back into
     this row) / No → continue. This mirrors the reference's Yes/No diamond
     with a real Storm Council behavior (see `CLAUDE.md` hard rule 5), not a
     decorative loop.
7. Synthesis — `05_synthesis.md` · `05_argument_map.mmd` ·
   `05_decision_brief.md`.
8. Adversarial Review — `06_adversarial_review.md` · `06_quality_gate.json`.
9. Render Report — `report_data.json` → `storm_council_report.html`.

**Final outputs row** (bottom, file-type badges): `storm_council_report.html`,
`06_quality_gate.json`, and an optional `provenance_manifest.json` (dashed /
optional styling, since sealing is opt-in).

**Optional-artifacts side box** (dashed, connected with dashed lines to the
rows they attach to): `decision_tripwires.json`, `resolution_plan`,
`decision_criticality.json`, `provenance_manifest.json`, `refresh_diff.json`.

## Deliverable and placement

- Single hand-authored SVG at `assets/workflow.svg` — same hand-coded vector
  approach as the existing `assets/icon.svg`, not a PNG screenshot, so it
  stays crisp and small.
- New `## 🌀 How it Works` section in `README.md`, placed immediately after
  the existing intro paragraph and before `## ✅ What It Does` (which stays,
  as a complementary compact summary — the diagram is not a replacement).

## Verification approach

Because this is a hand-authored SVG (not built from a live DOM), coordinates
won't be trustworthy on the first pass. Before treating the diagram as done:

1. Render the local SVG file in a headless browser (chrome-devtools MCP:
   `navigate_page` to the local `file://` path, `take_screenshot`).
2. Read the resulting screenshot image to visually check alignment, text
   overflow, color contrast, and that arrows/loop connect to the right rows.
3. Iterate on the SVG and re-screenshot until it looks right.
4. Confirm the SVG renders correctly embedded in `README.md` (GitHub's SVG
   sanitizer strips `<script>`/`<foreignObject>`/external `url()` references —
   keep the SVG to plain shapes, `<text>`, and `<path>`, no embedded fonts or
   scripts, to avoid GitHub stripping content).

## Out of scope

- No changes to the HTML report renderer (`scripts/report/`) or its own
  in-report visuals — this diagram is README-only.
- No PNG fallback/export step; SVG is the only artifact produced.
- No changes to `assets/icon.svg` itself, only new icon glyphs reused/adapted
  inside `workflow.svg`.
