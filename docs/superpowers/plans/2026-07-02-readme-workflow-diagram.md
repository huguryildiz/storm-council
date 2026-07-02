# README Workflow Diagram Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a single hand-authored SVG diagram of Storm Council's real six-stage/artifact pipeline to `README.md`, in a new `## 🌀 How it Works` section.

**Architecture:** One static SVG file (`assets/workflow.svg`), authored by hand in the same style as the existing `assets/icon.svg`, embedded via a plain `<img>`/markdown image reference in `README.md`. No build step, no generator script, no PNG.

**Tech Stack:** Raw SVG 1.1 (rect/circle/path/text/polygon/marker only — no `<script>`, `<foreignObject>`, or external `url()` references, since GitHub's SVG sanitizer strips those). Verification uses a headless-browser screenshot (chrome-devtools MCP tools) plus visual inspection via the `Read` tool on the resulting PNG — there is no automated pixel-diff test for this asset.

## Global Constraints

- Deliverable is a single SVG at `assets/workflow.svg` — no PNG fallback, no export step (per spec, "Out of scope").
- SVG must use only plain shapes, `<text>`, and `<path>` — no `<script>`, `<foreignObject>`, or external `url()` references, so GitHub's SVG sanitizer doesn't strip content (per spec, "Verification approach").
- Colors come from Storm Council's existing palette only: brand violet `#3D2E97`/`#4C3FBF` (from `assets/icon.svg`), the five lens accents from `scripts/report/styles.css` (academic `#3b5bdb`, economist `#087f5b`, historian `#c47c08`, practitioner `#6741d9`, skeptic `#c92a2a`), contradiction rust `#d9480f` (deliberately distinct from skeptic's crimson), indigo `#4263eb` for Synthesis, graphite `#495057` for Adversarial Review.
- New README section goes immediately after the existing intro paragraph and before `## ✅ What It Does`, which stays as-is (per spec, "Deliverable and placement").
- Row content and artifact filenames must match `CLAUDE.md`'s "six stages and their artifacts" table exactly — no invented filenames.
- Full design reference: `docs/superpowers/specs/2026-07-02-readme-workflow-diagram-design.md`.

---

### Task 1: Author `assets/workflow.svg`

**Files:**
- Create: `assets/workflow.svg`

**Interfaces:**
- Produces: a standalone SVG file with `viewBox="0 0 900 1180"`, referenced by Task 3 as `assets/workflow.svg`. No other task's code depends on internal structure — Task 2 only needs the file path, Task 3 only needs the file path and its natural width/height ratio (900:1180) for the `<img>` tag.

- [ ] **Step 1: Write the SVG file**

Create `assets/workflow.svg` with exactly this content:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 1180" width="900" height="1180" role="img" aria-label="Storm Council six-stage workflow diagram">
  <title>Storm Council — How it Works</title>
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#495057"/>
    </marker>
    <marker id="arrowRust" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#d9480f"/>
    </marker>
  </defs>

  <rect x="1" y="1" width="898" height="1178" rx="28" fill="#ffffff" stroke="#e9ecef" stroke-width="2"/>

  <rect x="40" y="34" width="6" height="34" rx="3" fill="#3D2E97"/>
  <text x="58" y="60" font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="26" font-weight="700" fill="#111827">Storm Council — How it Works</text>
  <text x="58" y="82" font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="13.5" fill="#868e96">One decision question &#8594; six stages &#8594; source-linked, contradiction-aware brief</text>

  <line x1="380" y1="174" x2="380" y2="204" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="268" x2="380" y2="298" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="362" x2="380" y2="392" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="456" x2="380" y2="486" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="550" x2="380" y2="580" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="644" x2="380" y2="682" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="746" x2="380" y2="774" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <text x="393" y="765" font-family="-apple-system, sans-serif" font-size="11.5" font-weight="600" fill="#495057">No</text>
  <line x1="380" y1="838" x2="380" y2="868" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="932" x2="380" y2="962" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="380" y1="1026" x2="380" y2="1054" stroke="#495057" stroke-width="2" marker-end="url(#arrow)"/>

  <g>
    <rect x="110" y="110" width="540" height="64" rx="14" fill="#f8f9fa" stroke="#ced4da" stroke-width="1.5"/>
    <rect x="110" y="110" width="8" height="64" rx="4" fill="#868e96"/>
    <circle cx="70" cy="142" r="18" fill="#868e96"/>
    <text x="70" y="147" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">1</text>
    <circle cx="140" cy="134" r="7" fill="none" stroke="#868e96" stroke-width="2.5"/>
    <path d="M129,158 a11,11 0 0 1 22,0" fill="none" stroke="#868e96" stroke-width="2.5"/>
    <text x="168" y="138" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">User Question</text>
    <text x="168" y="158" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#868e96">a decision question, in plain language</text>
  </g>

  <g>
    <rect x="110" y="204" width="540" height="64" rx="14" fill="#f2f0fb" stroke="#4C3FBF" stroke-width="1.5"/>
    <rect x="110" y="204" width="8" height="64" rx="4" fill="#4C3FBF"/>
    <circle cx="70" cy="236" r="18" fill="#4C3FBF"/>
    <text x="70" y="241" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">2</text>
    <circle cx="140" cy="236" r="10" fill="none" stroke="#4C3FBF" stroke-width="2.5"/>
    <circle cx="140" cy="236" r="2.5" fill="#4C3FBF"/>
    <line x1="140" y1="226" x2="140" y2="230" stroke="#4C3FBF" stroke-width="2"/>
    <line x1="140" y1="242" x2="140" y2="246" stroke="#4C3FBF" stroke-width="2"/>
    <text x="168" y="230" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Decision Frame</text>
    <text x="168" y="250" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">01_decision_frame.md <tspan fill="#868e96">(+ optional decision_tripwires.json)</tspan></text>
  </g>

  <g>
    <rect x="110" y="298" width="540" height="64" rx="14" fill="#f8f9fa" stroke="#adb5bd" stroke-width="1.5"/>
    <rect x="110" y="298" width="8" height="64" rx="4" fill="#4C3FBF"/>
    <circle cx="70" cy="330" r="18" fill="#4C3FBF"/>
    <text x="70" y="335" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">3</text>
    <circle cx="140" cy="320" r="3" fill="#3b5bdb"/>
    <circle cx="150" cy="326" r="3" fill="#087f5b"/>
    <circle cx="147" cy="337" r="3" fill="#c47c08"/>
    <circle cx="133" cy="337" r="3" fill="#6741d9"/>
    <circle cx="130" cy="326" r="3" fill="#c92a2a"/>
    <circle cx="140" cy="330" r="2.5" fill="#4C3FBF"/>
    <text x="168" y="324" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Perspective Scan — 5 lenses</text>
    <text x="168" y="344" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">02_perspective_scan.md &#183; 02_perspective_scan.json</text>
  </g>

  <g>
    <rect x="110" y="392" width="540" height="64" rx="14" fill="#eef2ff" stroke="#3b5bdb" stroke-width="1.5"/>
    <rect x="110" y="392" width="8" height="64" rx="4" fill="#3b5bdb"/>
    <circle cx="70" cy="424" r="18" fill="#3b5bdb"/>
    <text x="70" y="429" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">4</text>
    <circle cx="137" cy="418" r="7" fill="none" stroke="#3b5bdb" stroke-width="2.5"/>
    <line x1="142" y1="423" x2="149" y2="430" stroke="#3b5bdb" stroke-width="2.5" stroke-linecap="round"/>
    <text x="168" y="418" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Evidence Plan</text>
    <text x="168" y="438" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">03_evidence_plan.md</text>
  </g>

  <g>
    <rect x="110" y="486" width="540" height="64" rx="14" fill="#eef2ff" stroke="#3b5bdb" stroke-width="1.5"/>
    <rect x="110" y="486" width="8" height="64" rx="4" fill="#3b5bdb"/>
    <circle cx="70" cy="518" r="18" fill="#3b5bdb"/>
    <text x="70" y="523" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">5</text>
    <rect x="132" y="508" width="16" height="20" rx="2" fill="none" stroke="#3b5bdb" stroke-width="2"/>
    <line x1="135" y1="514" x2="145" y2="514" stroke="#3b5bdb" stroke-width="1.5"/>
    <line x1="135" y1="519" x2="145" y2="519" stroke="#3b5bdb" stroke-width="1.5"/>
    <line x1="135" y1="524" x2="141" y2="524" stroke="#3b5bdb" stroke-width="1.5"/>
    <text x="168" y="512" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Claims &amp; Sources</text>
    <text x="168" y="532" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">03_claims.jsonl &#183; 03_sources.bib &#183; 03_source_registry.csv</text>
  </g>

  <g>
    <rect x="110" y="580" width="540" height="64" rx="14" fill="#fff4ec" stroke="#d9480f" stroke-width="1.5"/>
    <rect x="110" y="580" width="8" height="64" rx="4" fill="#d9480f"/>
    <circle cx="70" cy="612" r="18" fill="#d9480f"/>
    <text x="70" y="617" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">6</text>
    <path d="M132,604 L140,612 L136,616" fill="none" stroke="#d9480f" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M148,620 L140,612 L144,608" fill="none" stroke="#d9480f" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="168" y="606" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Contradiction Ledger</text>
    <text x="168" y="626" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">04_contradiction_ledger.md &#183; 04_contradictions.json</text>
  </g>

  <polygon points="380,682 472,714 380,746 288,714" fill="#fff4ec" stroke="#d9480f" stroke-width="1.5"/>
  <text x="380" y="710" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="11" font-weight="600" fill="#212529">New high-impact</text>
  <text x="380" y="723" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="11" font-weight="600" fill="#212529">contradiction?</text>

  <path d="M472,714 C 560,714 616,676 616,644" fill="none" stroke="#d9480f" stroke-width="2" marker-end="url(#arrowRust)"/>
  <text x="486" y="702" font-family="-apple-system, sans-serif" font-size="11.5" font-weight="600" fill="#d9480f">Yes</text>
  <text x="486" y="716" font-family="-apple-system, sans-serif" font-size="10.5" fill="#d9480f">Council Mode cross-examines</text>
  <text x="486" y="729" font-family="-apple-system, sans-serif" font-size="10.5" fill="#d9480f">(bounded, &#8804;2 rounds)</text>

  <g>
    <rect x="110" y="774" width="540" height="64" rx="14" fill="#f1f0ff" stroke="#4263eb" stroke-width="1.5"/>
    <rect x="110" y="774" width="8" height="64" rx="4" fill="#4263eb"/>
    <circle cx="70" cy="806" r="18" fill="#4263eb"/>
    <text x="70" y="811" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">7</text>
    <line x1="130" y1="799" x2="140" y2="806" stroke="#4263eb" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="130" y1="813" x2="140" y2="806" stroke="#4263eb" stroke-width="2.5" stroke-linecap="round"/>
    <line x1="140" y1="806" x2="150" y2="806" stroke="#4263eb" stroke-width="2.5" stroke-linecap="round"/>
    <text x="168" y="800" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Synthesis</text>
    <text x="168" y="820" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">05_synthesis.md &#183; 05_argument_map.mmd &#183; 05_decision_brief.md</text>
  </g>

  <g>
    <rect x="110" y="868" width="540" height="64" rx="14" fill="#f1f3f5" stroke="#495057" stroke-width="1.5"/>
    <rect x="110" y="868" width="8" height="64" rx="4" fill="#495057"/>
    <circle cx="70" cy="900" r="18" fill="#495057"/>
    <text x="70" y="905" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">8</text>
    <path d="M140,891 L149,895 L149,904 C149,911 145,915 140,917 C135,915 131,911 131,904 L131,895 Z" fill="none" stroke="#495057" stroke-width="2"/>
    <text x="168" y="894" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Adversarial Review</text>
    <text x="168" y="914" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">06_adversarial_review.md &#183; 06_quality_gate.json</text>
  </g>

  <g>
    <rect x="110" y="962" width="540" height="64" rx="14" fill="#f2f0fb" stroke="#4C3FBF" stroke-width="1.5"/>
    <rect x="110" y="962" width="8" height="64" rx="4" fill="#4C3FBF"/>
    <circle cx="70" cy="994" r="18" fill="#4C3FBF"/>
    <text x="70" y="999" text-anchor="middle" font-family="-apple-system, sans-serif" font-size="14" font-weight="700" fill="#ffffff">9</text>
    <path d="M133,985 L145,985 L149,989 L149,1003 L133,1003 Z" fill="none" stroke="#4C3FBF" stroke-width="2"/>
    <path d="M145,985 L145,989 L149,989 Z" fill="#4C3FBF"/>
    <text x="168" y="988" font-family="-apple-system, sans-serif" font-size="16" font-weight="600" fill="#212529">Render Report</text>
    <text x="168" y="1008" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" fill="#495057">report_data.json &#8594; storm_council_report.html</text>
  </g>

  <text x="168" y="1050" font-family="-apple-system, sans-serif" font-size="13" font-weight="700" fill="#868e96" letter-spacing="0.5">OUTPUTS</text>

  <g>
    <rect x="140" y="1058" width="150" height="72" rx="12" fill="#f2f0fb" stroke="#4C3FBF" stroke-width="1.5"/>
    <rect x="158" y="1072" width="26" height="32" rx="3" fill="none" stroke="#4C3FBF" stroke-width="2"/>
    <path d="M177,1072 L177,1078 L184,1078" fill="none" stroke="#4C3FBF" stroke-width="1.5"/>
    <text x="196" y="1090" font-family="-apple-system, sans-serif" font-size="12" font-weight="600" fill="#212529">Report</text>
    <text x="158" y="1112" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#495057">storm_council_</text>
    <text x="158" y="1122" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#495057">report.html</text>
  </g>

  <g>
    <rect x="305" y="1058" width="150" height="72" rx="12" fill="#f1f3f5" stroke="#495057" stroke-width="1.5"/>
    <path d="M323,1104 L323,1076 L332,1072 L341,1076 L341,1104 Z" fill="none" stroke="#495057" stroke-width="2"/>
    <text x="352" y="1090" font-family="-apple-system, sans-serif" font-size="12" font-weight="600" fill="#212529">Quality Gate</text>
    <text x="323" y="1112" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#495057">06_quality_</text>
    <text x="323" y="1122" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#495057">gate.json</text>
  </g>

  <g>
    <rect x="470" y="1058" width="150" height="72" rx="12" fill="#f8f9fa" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="5 4"/>
    <circle cx="497" cy="1088" r="11" fill="none" stroke="#868e96" stroke-width="2"/>
    <path d="M492,1088 L496,1092 L503,1084" fill="none" stroke="#868e96" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="516" y="1084" font-family="-apple-system, sans-serif" font-size="12" font-weight="600" fill="#495057">Seal (optional)</text>
    <text x="488" y="1112" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#868e96">provenance_</text>
    <text x="488" y="1122" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#868e96">manifest.json</text>
  </g>

  <rect x="700" y="130" width="170" height="140" rx="12" fill="#f8f9fa" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="716" y="152" font-family="-apple-system, sans-serif" font-size="12" font-weight="700" fill="#495057">Optional artifacts</text>
  <text x="716" y="172" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#868e96">decision_tripwires.json</text>
  <text x="716" y="188" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#868e96">resolution_plan</text>
  <text x="716" y="204" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#868e96">decision_criticality.json</text>
  <text x="716" y="220" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#868e96">provenance_manifest.json</text>
  <text x="716" y="236" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#868e96">refresh_diff.json</text>

  <line x1="785" y1="270" x2="785" y2="1094" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="4 4"/>
  <line x1="650" y1="236" x2="700" y2="236" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="4 4"/>
  <line x1="650" y1="612" x2="785" y2="612" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="4 4"/>
  <line x1="650" y1="806" x2="785" y2="806" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="4 4"/>
  <line x1="620" y1="1094" x2="785" y2="1094" stroke="#adb5bd" stroke-width="1.5" stroke-dasharray="4 4"/>
</svg>
```

- [ ] **Step 2: Validate the file is well-formed XML**

Run: `python3 -c "import xml.dom.minidom as m; m.parse('assets/workflow.svg'); print('OK')"`
Expected: `OK` (no `xml.parsers.expat.ExpatError`)

- [ ] **Step 3: Commit**

```bash
git add assets/workflow.svg
git commit -m "assets: add hand-authored workflow diagram SVG"
```

---

### Task 2: Screenshot-verify and iterate on the diagram

**Files:**
- Modify: `assets/workflow.svg` (in place, based on what the screenshot shows)

**Interfaces:**
- Consumes: `assets/workflow.svg` from Task 1.
- Produces: a visually-correct `assets/workflow.svg` (no interface for later tasks beyond the file path, already known).

- [ ] **Step 1: Load the chrome-devtools tool schemas**

Call `ToolSearch` with query `"select:mcp__plugin_ecc_chrome-devtools__navigate_page,mcp__plugin_ecc_chrome-devtools__take_screenshot,mcp__plugin_ecc_chrome-devtools__new_page,mcp__plugin_ecc_chrome-devtools__resize_page"` to load their schemas before calling them.

- [ ] **Step 2: Open the SVG in a headless page and screenshot it**

Use `new_page` (or `navigate_page` on the existing page) with the local file URL, e.g. `file:///Users/huguryildiz/Documents/GitHub/storm-council/assets/workflow.svg`. Use `resize_page` to set the viewport to at least 950x1230 so nothing is clipped. Then call `take_screenshot` and save the result to `/private/tmp/claude-501/-Users-huguryildiz-Documents-GitHub-storm-council/f7603f03-002c-4039-a56d-f14116b160ce/scratchpad/workflow-preview.png` (adjust to the current session's scratchpad path if different).

- [ ] **Step 3: Read the screenshot and check it against this list**

Use `Read` on the saved PNG and check:
- No text overflows its row card or gets clipped at the card's right edge.
- All 9 numbered rows are present, in order, each with a filled numbered circle, an icon, a title, and a monospace filename line.
- The decision diamond after row 6 reads clearly, with a solid rust "Yes" loop curving back toward the Contradiction Ledger row and a "No" arrow continuing down to Synthesis.
- The three output badges at the bottom are legible, with the "Seal (optional)" badge visually distinct (dashed border) from the other two (solid border).
- The dashed "Optional artifacts" side box and its four stub lines don't cross through or visually collide with row text or the decision diamond.
- Colors match the palette in Global Constraints — no stray default colors.

- [ ] **Step 4: Fix any issues found, then re-screenshot**

Edit `assets/workflow.svg` directly (adjust `x`/`y`/`width` coordinates, font sizes, or text content — most likely fixes are: shortening a filename line, nudging a text `x` position, or widening a row's card) and repeat Steps 2–3 until the checklist in Step 3 passes with no issues.

- [ ] **Step 5: Commit the corrected SVG**

```bash
git add assets/workflow.svg
git commit -m "assets: fix workflow diagram alignment issues from visual review"
```

(Skip this commit if Task 1's version already passed Step 3 with no edits.)

---

### Task 3: Embed the diagram in `README.md`

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: `assets/workflow.svg` (existing file, path only).

- [ ] **Step 1: Insert the new section**

In `README.md`, find this existing paragraph (currently the last line before the `## ✅ What It Does` section):

```
It is for decisions where a clean answer would be suspicious: contested evidence,
tradeoffs, architecture choices, policy questions, risk reviews, and research
direction calls.
```

Immediately after it (and before the `---` that precedes `## ✅ What It Does`), insert:

```markdown

## 🌀 How it Works

<p align="center">
  <img src="assets/workflow.svg" alt="Storm Council six-stage workflow: Decision Frame, Perspective Scan across five lenses, Evidence Plan, Claims and Sources, Contradiction Ledger with a bounded Council Mode cross-examination loop, Synthesis, Adversarial Review, and Render Report, producing storm_council_report.html, the quality gate, and an optional provenance seal." width="100%">
</p>
```

- [ ] **Step 2: Verify the markdown renders correctly**

Run: `python3 -c "
import re
content = open('README.md').read()
assert 'assets/workflow.svg' in content
assert content.index('How it Works') < content.index('What It Does')
print('OK')
"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add README.md
git commit -m "docs: embed workflow diagram in README"
```

- [ ] **Step 4: Push**

Only after the user confirms — per this project's git workflow, push directly to `main`:

```bash
git push origin main
```
