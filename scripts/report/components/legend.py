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
from report.components.labels import (
    CRITICALITY_LABELS, DECISION_IMPACT_LABELS, EVIDENCE_STATUS_LABELS, EVIDENCE_VERDICT_LABELS,
)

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
        ("hyp", EVIDENCE_STATUS_LABELS["source_needed_hypothesis"],
         "A flagged, useful idea awaiting a source — not the same as unsupported."),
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
        ("done", EVIDENCE_VERDICT_LABELS["entails"], "The passage supports the claim."),
        ("open", EVIDENCE_VERDICT_LABELS["does_not_entail"], "The passage does not support it."),
        ("part", EVIDENCE_VERDICT_LABELS["partial"], "Supports it only in part."),
        ("part", EVIDENCE_VERDICT_LABELS["uncertain"], "Support could not be judged."),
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
        ("open", CRITICALITY_LABELS["pivotal"], "Load-bearing; the decision hinges on it."),
        ("part", CRITICALITY_LABELS["contributing"], "Adds weight but is not decisive."),
        ("kind", CRITICALITY_LABELS["peripheral"], "Minor bearing on the decision."),
    ]),
    ("Resolution-plan impact", [
        ("open", DECISION_IMPACT_LABELS["would_flip"], "Settling it could change the decision."),
        ("part", DECISION_IMPACT_LABELS["might_flip"], "Settling it might change the decision."),
        ("kind", DECISION_IMPACT_LABELS["unlikely_to_change"], "Unlikely to change the decision."),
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
    """Render the collapsed chip-legend `<details>` block as a two-column table
    (chip swatch | meaning) so the meaning column aligns; each family is a spanning
    header row."""
    body = []
    for title, rows in LEGEND_GROUPS:
        body.append(f'<tr class="legend-head"><th colspan="2">{e(title)}</th></tr>')
        for tone, label, gloss in rows:
            body.append(
                f'<tr><td class="legend-chip"><span class="tag {tone}">{e(label)}</span></td>'
                f'<td class="legend-gloss">{e(gloss)}</td></tr>'
            )
    return (
        '<details class="legend"><summary>What the status labels mean</summary>'
        '<table class="legend-table">' + "".join(body) + "</table>"
        "</details>"
    )
