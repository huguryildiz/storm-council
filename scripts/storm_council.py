#!/usr/bin/env python3
"""Storm Council command-line entrypoint.

Two deliberately separate modes:

* ``storm-council "QUESTION"`` creates a local, no-LLM scaffold bundle that a
  Claude/Codex/ChatGPT session can fill by following the skill runbook.
* ``storm-council run "QUESTION" --provider openai`` asks the user's OpenAI API
  key to generate an illustrative no-retrieval bundle, then verifies/renders it.

The OpenAI mode is intentionally conservative: it must not invent external
sources. It is a convenience generator, not the Claude/Codex plugin itself.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import render_report  # noqa: E402
import verify as verify_mod  # noqa: E402


DEFAULT_MODEL = "gpt-5.4-mini"
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"

SOURCE_COLUMNS = [
    "source_id",
    "title",
    "url",
    "publisher",
    "publication_date",
    "source_type",
    "accessed_at",
    "credibility_notes",
    "relevance_notes",
    "doi",
    "full_text_status",
    "publication_status",
    "source_class",
]

LENSES = [
    {
        "name": "practitioner",
        "role_charter": "Test operational constraints, deployment reality, failure modes, and adoption friction.",
        "priority_questions": ["What breaks in production?", "What fallback is needed?"],
        "expected_evidence_types": ["case studies", "postmortems", "operational docs"],
        "likely_blind_spots": ["May discount advances not yet productized."],
        "potential_conflicts": ["May challenge academic evidence that lacks deployment proof."],
        "escalation_triggers": ["Any recommendation without rollback, monitoring, or owner."],
    },
    {
        "name": "academic",
        "role_charter": "Evaluate peer-reviewed evidence, assumptions, reproducibility, and methods.",
        "priority_questions": ["What does the best evidence actually show?", "Where is support only indirect?"],
        "expected_evidence_types": ["papers", "benchmarks", "replication studies"],
        "likely_blind_spots": ["May under-weight deployment and maintenance reality."],
        "potential_conflicts": ["May challenge practitioner anecdotes and unsupported heuristics."],
        "escalation_triggers": ["Strong factual claims without source locators."],
    },
    {
        "name": "skeptic",
        "role_charter": "Stress-test unsupported claims, alternatives, incentive problems, and missing evidence.",
        "priority_questions": ["What claim would fail under adversarial review?", "What evidence is absent?"],
        "expected_evidence_types": ["negative results", "limitations", "counterexamples"],
        "likely_blind_spots": ["May dismiss genuinely useful novelty too quickly."],
        "potential_conflicts": ["May challenge every other lens's optimistic reading."],
        "escalation_triggers": ["Proof, superiority, causality, or universality language."],
    },
    {
        "name": "economist",
        "role_charter": "Assess cost, incentives, opportunity cost, externalities, and distributional effects.",
        "priority_questions": ["What is the option value?", "Who bears cost and risk?"],
        "expected_evidence_types": ["cost models", "market data", "incentive analyses"],
        "likely_blind_spots": ["May measure only what is quantifiable."],
        "potential_conflicts": ["May challenge technically elegant options with weak ROI."],
        "escalation_triggers": ["Recommendation ignores cost, switching friction, or incentives."],
    },
    {
        "name": "historian",
        "role_charter": "Use precedent, analogies, repeated failure patterns, and institutional context.",
        "priority_questions": ["What similar decision failed before?", "What precedent is misleading?"],
        "expected_evidence_types": ["history", "policy precedent", "adoption patterns"],
        "likely_blind_spots": ["May assume the past over-constrains a new method."],
        "potential_conflicts": ["May challenge novelty claims and clean break narratives."],
        "escalation_triggers": ["Claims that a problem is unprecedented without checking analogies."],
    },
]


def slugify(text: str, limit: int = 54) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return (slug[:limit].strip("-") or "storm-council-run")


def default_output_dir(question: str) -> Path:
    return Path("out") / slugify(question)


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _prepare_output_dir(output_dir: Path, *, force: bool = False) -> None:
    if output_dir.exists() and any(output_dir.iterdir()) and not force:
        raise FileExistsError(f"{output_dir} already exists and is not empty; pass --force to overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    path.write_text(text, encoding="utf-8")


def _write_source_registry(path: Path, sources: list[dict]) -> None:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=SOURCE_COLUMNS)
    writer.writeheader()
    for source in sources:
        row = dict(source)
        if "id" in row and "source_id" not in row:
            row["source_id"] = row["id"]
        writer.writerow({key: row.get(key, "") for key in SOURCE_COLUMNS})
    path.write_text(buf.getvalue(), encoding="utf-8")


def _lens_scan_md() -> str:
    rows = [
        "| Lens | Role | Likely blind spot |",
        "| --- | --- | --- |",
    ]
    for lens in LENSES:
        rows.append(
            f"| {lens['name']} | {lens['role_charter']} | {lens['likely_blind_spots'][0]} |"
        )
    return "# 02 - Perspective Scan\n\n" + "\n".join(rows) + "\n"


def _manual_decision_frame(question: str) -> str:
    return f"""# 01 - Decision Frame

## Decision Question
{question}

## Scope
- Fill in what is in scope before evidence collection.

## Exclusions
- Fill in what should not be analyzed.

## Stakeholders
- Fill in the decision-maker and affected groups.

## What Would Change The Decision
- Add observable evidence that would flip or weaken the recommendation.

## Known Uncertainties
- Mark unknowns explicitly. Do not invent sources.
"""


def _manual_next_steps(output_dir: Path) -> str:
    return f"""# Next Steps

This is a Storm Council scaffold, not a finished research report.

1. open this bundle: `{output_dir}`
2. Fill the stage artifacts in order using `skills/storm-council/SKILL.md`.
3. Add only real source IDs, source registry rows, and local evidence records.
4. Run:

```bash
python3 scripts/verify.py {output_dir} --write
python3 scripts/render_report.py {output_dir}/report_data.json -o {output_dir}/storm_council_report.html --layer report
```
"""


def _base_report(question: str, *, title: str | None = None, dispatch_mode: str = "manual_scaffold",
                 model: str | None = None) -> dict:
    generated_at = _now()
    run_manifest = {
        "generated_at": generated_at,
        "dispatch_mode": dispatch_mode,
        "independent_contexts": False,
        "models_per_lens": {"orchestrator": model or "none"},
        "retrieval_tools_used": [],
        "schema_version": "1.1",
        "generator_version": "storm-council-cli",
        "_schema_notes": (
            "CLI-generated bundle. Empty retrieval_tools_used means no retrieval ran; "
            "do not describe sources or claims as verified unless later artifacts prove it."
        ),
    }
    return {
        "eyebrow": "Storm Council - CLI",
        "title": title or question,
        "subtitle": "Local Storm Council bundle. No external retrieval is implied.",
        "date": generated_at[:10],
        "mode": "CLI scaffold" if dispatch_mode == "manual_scaffold" else "CLI provider run",
        "audience": "Decision-maker or reviewer",
        "counts": {"lenses": 5, "claims": 0, "sources": 0, "conflicts": 0},
        "status": {
            "level": "illustrative",
            "pill": "ILLUSTRATIVE",
            "headline": "Bundle generated without external retrieval.",
            "detail": "This is not source-verified. Fill or review the artifacts before relying on it.",
            "verdict": "UNVERIFIED",
            "checks": [{"value": "0", "label": "sources retrieved", "tone": "neutral"}],
        },
        "bottom_line": "Not yet analyzed. Complete the Storm Council stages before using this for a decision.",
        "how_to_read": [
            "<b>Not a finished brief.</b> Treat this as a scaffold until the quality gate is written.",
            "<b>Do not infer source support.</b> Empty retrieval logs mean no external evidence was checked.",
        ],
        "lens_charters": LENSES,
        "claims": [],
        "sources": [],
        "evidence": [],
        "contradictions": [],
        "next_actions": [{"text": "Complete the six Storm Council stages before acting."}],
        "run_manifest": run_manifest,
    }


def create_manual_scaffold(output_dir: Path, question: str, *, force: bool = False,
                           render: bool = True) -> Path:
    _prepare_output_dir(output_dir, force=force)
    report = _base_report(question)

    (output_dir / "01_decision_frame.md").write_text(_manual_decision_frame(question), encoding="utf-8")
    (output_dir / "02_perspective_scan.md").write_text(_lens_scan_md(), encoding="utf-8")
    _write_json(output_dir / "02_perspective_scan.json", {"lenses": LENSES})
    (output_dir / "03_evidence_plan.md").write_text(
        "# 03 - Evidence Plan\n\nList source queries, retrieval tools, and evidence gaps here.\n",
        encoding="utf-8",
    )
    _write_jsonl(output_dir / "03_claims.jsonl", [])
    _write_jsonl(output_dir / "03_evidence.jsonl", [])
    _write_source_registry(output_dir / "03_source_registry.csv", [])
    (output_dir / "03_sources.bib").write_text("", encoding="utf-8")
    (output_dir / "04_contradiction_ledger.md").write_text(
        "# 04 - Contradiction Ledger\n\nNo contradictions recorded yet.\n",
        encoding="utf-8",
    )
    _write_json(output_dir / "04_contradictions.json", [])
    (output_dir / "05_synthesis.md").write_text(
        "# 05 - Source-Mapped Synthesis\n\nNot yet written.\n", encoding="utf-8")
    (output_dir / "05_argument_map.mmd").write_text("flowchart TD\n  Q[Decision question]\n", encoding="utf-8")
    (output_dir / "05_decision_brief.md").write_text(
        "# 05 - Decision Brief\n\nNot yet written.\n", encoding="utf-8")
    (output_dir / "06_adversarial_review.md").write_text(
        "# 06 - Adversarial Review\n\nNot yet written.\n", encoding="utf-8")
    _write_json(output_dir / "report_data.json", report)
    _write_json(output_dir / "run_manifest.json", report["run_manifest"])
    (output_dir / "NEXT_STEPS.md").write_text(_manual_next_steps(output_dir), encoding="utf-8")
    if render:
        render_bundle(output_dir)
    return output_dir


def _normalize_claims(claims: list[dict]) -> list[dict]:
    normalized = []
    for i, claim in enumerate(claims or [], start=1):
        row = dict(claim)
        row.setdefault("claim_id", f"C-{i:03d}")
        row.setdefault("perspective", "orchestrator")
        row.setdefault("claim_type", "assumption")
        row.setdefault("evidence_status", "unsupported")
        row.setdefault("source_ids", [])
        row.setdefault("evidence_ids", [])
        if "claim_text" not in row and "text" in row:
            row["claim_text"] = row["text"]
        row.setdefault("claim_text", "Unspecified claim.")
        normalized.append(row)
    return normalized


def _normalize_sources(sources: list[dict]) -> list[dict]:
    normalized = []
    for i, source in enumerate(sources or [], start=1):
        row = dict(source)
        row.setdefault("source_id", row.get("id") or f"S-{i:03d}")
        row.setdefault("title", "Unspecified source")
        row.setdefault("source_type", "other")
        row.setdefault("source_class", "gray")
        row.setdefault("publication_status", "UNRESOLVED")
        row.setdefault("full_text_status", "metadata_only")
        normalized.append(row)
    return normalized


def _normalize_evidence(evidence: list[dict]) -> list[dict]:
    normalized = []
    for i, item in enumerate(evidence or [], start=1):
        row = dict(item)
        row.setdefault("evidence_id", f"E-{i:03d}")
        row.setdefault("source_id", "")
        row.setdefault("locator", {})
        row.setdefault("evidence_excerpt", "")
        normalized.append(row)
    return normalized


def render_bundle(output_dir: Path, *, layer: str = "report") -> None:
    render_report.main([
        str(output_dir / "report_data.json"),
        "-o",
        str(output_dir / "storm_council_report.html"),
        "--layer",
        layer,
    ])


def verify_bundle(output_dir: Path) -> dict:
    gate = verify_mod.verify(output_dir)
    verify_mod._write_quality_gate(output_dir, gate)
    return gate


def write_generated_bundle(output_dir: Path, question: str, bundle: dict, *, provider: str,
                           model: str, force: bool = False, render: bool = True) -> Path:
    _prepare_output_dir(output_dir, force=force)
    claims = _normalize_claims(bundle.get("claims") or [])
    sources = _normalize_sources(bundle.get("sources") or [])
    evidence = _normalize_evidence(bundle.get("evidence") or [])
    contradictions = bundle.get("contradictions") or []

    report = _base_report(
        question,
        title=bundle.get("title") or question,
        dispatch_mode=f"{provider}_single_context",
        model=model,
    )
    report.update({
        "bottom_line": bundle.get("bottom_line") or report["bottom_line"],
        "decision_frame": bundle.get("decision_frame") or _manual_decision_frame(question),
        "strongest_findings": bundle.get("strongest_findings") or [],
        "decision_options": bundle.get("decision_options") or [],
        "next_actions": bundle.get("next_actions") or report["next_actions"],
        "claims": claims,
        "sources": sources,
        "evidence": evidence,
        "contradictions": contradictions,
        "counts": {
            "lenses": 5,
            "claims": len(claims),
            "sources": len(sources),
            "conflicts": len(contradictions),
        },
    })
    report["status"]["headline"] = "Provider-generated bundle; no retrieval is implied."
    report["status"]["detail"] = (
        f"Generated through provider '{provider}' with model '{model}'. "
        "External source retrieval is not performed by this CLI mode unless future artifacts record it."
    )
    report["status"]["checks"] = [
        {"value": str(len(sources)), "label": "sources declared", "tone": "neutral"},
        {"value": str(len(claims)), "label": "claims drafted", "tone": "neutral"},
    ]

    (output_dir / "01_decision_frame.md").write_text(report["decision_frame"], encoding="utf-8")
    (output_dir / "02_perspective_scan.md").write_text(_lens_scan_md(), encoding="utf-8")
    _write_json(output_dir / "02_perspective_scan.json", {"lenses": LENSES})
    (output_dir / "03_evidence_plan.md").write_text(
        bundle.get("evidence_plan") or "# 03 - Evidence Plan\n\nNo retrieval was performed by the CLI provider mode.\n",
        encoding="utf-8",
    )
    _write_jsonl(output_dir / "03_claims.jsonl", claims)
    _write_jsonl(output_dir / "03_evidence.jsonl", evidence)
    _write_source_registry(output_dir / "03_source_registry.csv", sources)
    (output_dir / "03_sources.bib").write_text(bundle.get("sources_bib") or "", encoding="utf-8")
    (output_dir / "04_contradiction_ledger.md").write_text(
        bundle.get("contradiction_ledger") or "# 04 - Contradiction Ledger\n\nNo contradictions recorded.\n",
        encoding="utf-8",
    )
    _write_json(output_dir / "04_contradictions.json", contradictions)
    (output_dir / "05_synthesis.md").write_text(
        bundle.get("synthesis") or "# 05 - Source-Mapped Synthesis\n\nNot supplied.\n",
        encoding="utf-8",
    )
    (output_dir / "05_argument_map.mmd").write_text(
        bundle.get("argument_map") or "flowchart TD\n  Q[Decision question]\n",
        encoding="utf-8",
    )
    (output_dir / "05_decision_brief.md").write_text(
        bundle.get("decision_brief") or "# 05 - Decision Brief\n\nNot supplied.\n",
        encoding="utf-8",
    )
    (output_dir / "06_adversarial_review.md").write_text(
        bundle.get("adversarial_review") or "# 06 - Adversarial Review\n\nNo adversarial review supplied.\n",
        encoding="utf-8",
    )
    _write_json(output_dir / "report_data.json", report)
    _write_json(output_dir / "run_manifest.json", report["run_manifest"])
    verify_bundle(output_dir)
    if render:
        render_bundle(output_dir)
    return output_dir


def build_openai_prompt(question: str) -> str:
    return f"""Create a Storm Council starter bundle for this decision question:

{question}

Return only one JSON object. Do not use markdown fences. Do not invent URLs,
citations, DOI values, source IDs, or retrieval evidence. This mode has no web
or library retrieval; therefore any claim that would need external evidence must
be written as an unsupported assumption, inference, or recommendation with an
empty source_ids array.

Required JSON keys:
- title: short title
- bottom_line: one cautious paragraph
- decision_frame: markdown for 01_decision_frame.md
- evidence_plan: markdown for 03_evidence_plan.md, including what sources should be collected later
- claims: array of claim records with claim_id, perspective, claim_text, claim_type, evidence_status, source_ids
- sources: empty array unless the user supplied a source in the question
- evidence: empty array unless the user supplied quoted evidence
- contradictions: array, may be empty
- synthesis: markdown
- decision_brief: markdown
- adversarial_review: markdown
- next_actions: array of objects with text
"""


def call_openai_responses(api_key: str, prompt: str, *, model: str = DEFAULT_MODEL,
                          timeout: int = 120, endpoint: str = OPENAI_RESPONSES_URL) -> dict:
    body = {
        "model": model,
        "reasoning": {"effort": "low"},
        "max_output_tokens": 12000,
        "input": [
            {
                "role": "system",
                "content": (
                    "You generate conservative Storm Council artifact bundles. "
                    "You never invent citations or retrieval evidence."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def extract_response_text(response: dict) -> str:
    if isinstance(response.get("output_text"), str):
        return response["output_text"]
    chunks: list[str] = []
    for item in response.get("output") or []:
        if not isinstance(item, dict):
            continue
        for content in item.get("content") or []:
            if not isinstance(content, dict):
                continue
            text = content.get("text")
            if isinstance(text, str):
                chunks.append(text)
    return "\n".join(chunks).strip()


def parse_json_object(text: str) -> dict:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped, flags=re.I)
        stripped = re.sub(r"\s*```$", "", stripped)
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("model response did not contain a JSON object")
    parsed = json.loads(stripped[start:end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("model response JSON root must be an object")
    return parsed


def run_openai(question: str, output_dir: Path, *, model: str, force: bool,
               render: bool, stdout, stderr) -> int:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("error: OPENAI_API_KEY is required for --provider openai", file=stderr)
        return 2
    try:
        response = call_openai_responses(api_key, build_openai_prompt(question), model=model)
        bundle = parse_json_object(extract_response_text(response))
        write_generated_bundle(output_dir, question, bundle, provider="openai", model=model,
                               force=force, render=render)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        print(f"error: OpenAI API returned HTTP {exc.code}: {detail}", file=stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: OpenAI provider failed: {exc}", file=stderr)
        return 1
    print(f"wrote Storm Council bundle: {output_dir}", file=stdout)
    return 0


def _build_scaffold_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="storm-council", description="Create a Storm Council local bundle.")
    ap.add_argument("question", help="decision question to scaffold")
    ap.add_argument("-o", "--output", type=Path, help="output directory (default: out/<question-slug>)")
    ap.add_argument("--force", action="store_true", help="allow writing into a non-empty output directory")
    ap.add_argument("--no-render", action="store_true", help="do not render storm_council_report.html")
    return ap


def _build_run_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="storm-council run", description="Run a provider-backed Storm Council generator.")
    ap.add_argument("question", help="decision question to run")
    ap.add_argument("--provider", choices=["openai"], required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("-o", "--output", type=Path, help="output directory (default: out/<question-slug>)")
    ap.add_argument("--force", action="store_true", help="allow writing into a non-empty output directory")
    ap.add_argument("--no-render", action="store_true", help="do not render storm_council_report.html")
    return ap


def main(argv=None, *, stdout=None, stderr=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    if argv and argv[0] == "run":
        args = _build_run_parser().parse_args(argv[1:])
        output_dir = args.output or default_output_dir(args.question)
        if args.provider == "openai":
            return run_openai(
                args.question,
                output_dir,
                model=args.model,
                force=args.force,
                render=not args.no_render,
                stdout=stdout,
                stderr=stderr,
            )
        print(f"error: unsupported provider {args.provider}", file=stderr)
        return 2

    args = _build_scaffold_parser().parse_args(argv)
    output_dir = args.output or default_output_dir(args.question)
    try:
        create_manual_scaffold(output_dir, args.question, force=args.force, render=not args.no_render)
    except FileExistsError as exc:
        print(f"error: {exc}", file=stderr)
        return 1
    print(f"wrote Storm Council scaffold: {output_dir}", file=stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
