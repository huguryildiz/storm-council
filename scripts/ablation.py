#!/usr/bin/env python3
"""Ablation-benchmark aggregator (pure stdlib).

Counts audit records produced under benchmarks/ablation/runs/ and emits a
per-arm metrics table. It never judges content — it only aggregates the
audit verdicts humans/auditor agents recorded. See benchmarks/ablation/PROTOCOL.md
for the metric definitions and the design limitations that must accompany any
quoted number.

Usage:
    python3 scripts/ablation.py benchmarks/ablation [--write]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ARMS = ("bare", "search_lite", "storm_council")

_ENTAILMENTS = {"entails", "partial", "does_not_entail", "uncertain", "not_applicable"}
_SCOPES = {"yes", "narrowed", "overclaimed", "uncertain", "not_applicable"}
_ACCESS = {"full_text", "abstract_only", "metadata_only", "unresolved"}


def _read_jsonl(path: Path) -> list:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _ratio(num: int, den: int) -> float | None:
    return round(num / den, 3) if den else None


def load(base: Path) -> tuple[dict, dict]:
    """Return (claims_by_arm, audits_by_arm) across all question runs."""
    claims_by_arm: dict = {a: [] for a in ARMS}
    audits_by_arm: dict = {a: [] for a in ARMS}
    runs = base / "runs"
    if not runs.is_dir():
        return claims_by_arm, audits_by_arm
    for qdir in sorted(runs.iterdir()):
        if not qdir.is_dir():
            continue
        for arm in ARMS:
            for c in _read_jsonl(qdir / arm / "claims.jsonl"):
                c.setdefault("arm", arm)
                c.setdefault("question_id", qdir.name)
                claims_by_arm[arm].append(c)
        for a in _read_jsonl(qdir / "audit" / "audit.jsonl"):
            arm = a.get("arm")
            if arm in audits_by_arm:
                audits_by_arm[arm].append(a)
    return claims_by_arm, audits_by_arm


def arm_metrics(claims: list, audits: list) -> dict:
    cited = [c for c in claims if c.get("citations")]
    uncited = [c for c in claims if not c.get("citations")]

    pair_audits = [a for a in audits if a.get("citation_ref")]
    unresolved = [a for a in pair_audits if a.get("source_resolves") is False]
    resolved = [a for a in pair_audits if a.get("source_resolves") is True]

    def _ent(v):
        return [a for a in resolved if (a.get("entailment") or "").lower() == v]

    scope_judged = [a for a in resolved
                    if (a.get("scope") or "").lower() in _SCOPES - {"not_applicable"}]
    overclaimed = [a for a in scope_judged if (a.get("scope") or "").lower() == "overclaimed"]
    full_text = [a for a in resolved if (a.get("access") or "").lower() == "full_text"]
    reviewed = [a for a in audits if a.get("human_reviewed") is True]

    return {
        "claims_total": len(claims),
        "cited_claims": len(cited),
        "uncited_claim_share": _ratio(len(uncited), len(claims)),
        "pairs_audited": len(pair_audits),
        "fabrication_rate": _ratio(len(unresolved), len(pair_audits)),
        "entailment_rate": _ratio(len(_ent("entails")), len(resolved)),
        "partial_rate": _ratio(len(_ent("partial")), len(resolved)),
        "misattribution_rate": _ratio(len(_ent("does_not_entail")), len(resolved)),
        "uncertain_share": _ratio(len(_ent("uncertain")), len(resolved)),
        "overclaim_rate": _ratio(len(overclaimed), len(scope_judged)),
        "full_text_share": _ratio(len(full_text), len(resolved)),
        "human_reviewed_share": _ratio(len(reviewed), len(audits)),
    }


_ROWS = (
    ("claims_total", "Claims"),
    ("cited_claims", "Cited claims"),
    ("uncited_claim_share", "Uncited-claim share"),
    ("pairs_audited", "Claim-citation pairs audited"),
    ("fabrication_rate", "Fabrication rate (unresolved citations)"),
    ("entailment_rate", "Entailment rate (full support)"),
    ("partial_rate", "Partial-support rate"),
    ("misattribution_rate", "Misattribution rate (does_not_entail)"),
    ("uncertain_share", "Uncertain share (audit limit)"),
    ("overclaim_rate", "Overclaim rate"),
    ("full_text_share", "Audited at full text"),
    ("human_reviewed_share", "Human-reviewed audit share"),
)


def _fmt(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        return f"{round(v * 100)}%"
    return str(v)


def render_report(metrics: dict) -> str:
    lines = [
        "# Ablation benchmark — pilot metrics",
        "",
        "**PILOT / LLM-assisted audit.** Read PROTOCOL.md \"Design limitations\"",
        "before quoting any number below. Records with `human_reviewed: false`",
        "have not been confirmed by a person.",
        "",
        "| Metric | bare (A) | search_lite (B) | storm_council (C) |",
        "|---|---|---|---|",
    ]
    for key, label in _ROWS:
        cells = " | ".join(_fmt(metrics[arm][key]) for arm in ARMS)
        lines.append(f"| {label} | {cells} |")
    lines.append("")
    lines.append("Generated by `scripts/ablation.py`; counts only, no content judgement.")
    return "\n".join(lines) + "\n"


def aggregate(base: Path) -> dict:
    claims_by_arm, audits_by_arm = load(base)
    return {arm: arm_metrics(claims_by_arm[arm], audits_by_arm[arm]) for arm in ARMS}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base_dir", help="benchmarks/ablation directory")
    ap.add_argument("--write", action="store_true",
                    help="write ablation_report.md + ablation_metrics.json into base_dir")
    args = ap.parse_args(argv)
    base = Path(args.base_dir)
    if not base.is_dir():
        print(f"error: {base} is not a directory", file=sys.stderr)
        return 1
    metrics = aggregate(base)
    report = render_report(metrics)
    print(report)
    if args.write:
        (base / "ablation_report.md").write_text(report, encoding="utf-8")
        (base / "ablation_metrics.json").write_text(
            json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
        print("wrote ablation_report.md and ablation_metrics.json", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
