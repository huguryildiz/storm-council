"""Source-class, evidence, verdict, and move badge fragments."""

from __future__ import annotations


from report.components.base import e, refs, text_refs
from report.components.labels import (
    CURRENCY_LABELS, EVIDENCE_STATUS_LABELS, EVIDENCE_VERDICT_LABELS, INFERENCE_TYPE_LABELS,
    METHODOLOGICAL_RISK_LABELS, REPLICATION_LABELS, _label_for,
)


_STRENGTH = {"strong": ("s-strong", "evidence: strong"), "moderate": ("s-mod", "evidence: moderate"),
             "weak": ("s-weak", "evidence: weak"), "unsupported": ("s-none", "unsupported")}


_CONFLICT = {"unresolved": ("open", "unresolved"), "partly": ("part", "partly"),
             "partially_resolved": ("part", "partly"), "resolved": ("done", "resolved")}


_EVIDENCE_TAG = {
    "supported": ("done", "supported"),
    "partially_supported": ("part", "partial"),
    "partial": ("part", "partial"),
    "unsupported": ("open", "unsupported"),
    "contested": ("open", "contested"),
    "refuted": ("open", "refuted"),
    # New (1.2): a flagged-but-unverified hypothesis, distinct from "unsupported"
    # (a claim that was checked and found wanting) — a bespoke "hyp" tone keeps it
    # from being conflated with the open/red unsupported chip.
    "source_needed_hypothesis": ("hyp", EVIDENCE_STATUS_LABELS["source_needed_hypothesis"]),
}


_MOVE_TAG = {
    "support": ("done", "support"),
    "challenge": ("open", "challenge"),
    "qualification": ("part", "qualification"),
    "request-for-evidence": ("kind", "request evidence"),
    "request-evidence": ("kind", "request evidence"),
    "reframing": ("kind", "reframing"),
}


# Council Mode move disposition (08.2) — what happened to this specific move,
# distinct from _MOVE_TAG (what kind of move it was).
_DISPOSITION_TAG = {
    "upheld": ("done", "upheld"),
    "revised": ("part", "revised"),
    "unresolved": ("open", "unresolved"),
    "escalated": ("kind", "escalated"),
}


_SOURCE_CLASS_LABELS = {
    "peer_reviewed": "peer-reviewed",
    "preprint": "preprint",
    "official": "official",
    "gray": "gray literature",
    "run_log": "run log",
}


def _locator_text(locator) -> str:
    if not isinstance(locator, dict):
        return ""
    parts = []
    labels = (("page", "page"), ("section", "section"), ("subsection", "subsection"),
              ("table", "table"), ("figure", "figure"), ("equation", "equation"),
              ("clause", "clause"), ("paragraph_hint", "paragraph"))
    for key, label in labels:
        val = locator.get(key)
        if val is not None and str(val).strip() and str(val).lower() != "null":
            parts.append(f"{label} {val}" if key in {"page", "section", "subsection", "clause"} else str(val))
    return "; ".join(parts)


def _evidence_source_badges(ev: dict, sources_by_id: dict) -> str:
    badges = []
    method = (ev.get("extraction_method") or "").lower()
    if method == "abstract":
        badges.append('<span class="tag kind">abstract-only</span>')
    elif method == "metadata":
        badges.append('<span class="tag kind">metadata-only</span>')
    src = sources_by_id.get(ev.get("source_id") or "") if sources_by_id else None
    if src:
        pi = src.get("publication_identity") or {}
        rs = (pi.get("retraction_status") or src.get("publication_status") or "").lower()
        if "retract" in rs:
            badges.append('<span class="tag open">retracted</span>')
        elif "supersed" in rs:
            badges.append('<span class="tag part">superseded</span>')
        cs = (pi.get("correction_status") or "").lower()
        if "corrected" in cs:
            badges.append('<span class="tag part">corrected</span>')
    return " ".join(badges)


def _source_identity_badges(src: dict) -> str:
    pi = src.get("publication_identity") if isinstance(src.get("publication_identity"), dict) else {}
    flags = src.get("flags") if isinstance(src.get("flags"), dict) else {}
    status = (pi.get("status") or "UNRESOLVED").upper()
    badges = []
    if flags.get("retracted") or status == "RETRACTED" or (pi.get("retraction_status") or "").lower() == "retracted":
        badges.append('<span class="tag open">retracted</span>')
    elif flags.get("superseded") or status == "SUPERSEDED":
        badges.append('<span class="tag part">superseded</span>')
    elif flags.get("corrected") or status == "CORRECTED" or (pi.get("correction_status") or "").lower() == "corrected":
        badges.append('<span class="tag part">corrected</span>')
    elif flags.get("duplicate_version") or status == "DUPLICATE_VERSION":
        badges.append('<span class="tag part">duplicate version</span>')
    elif status in {"UNRESOLVED", "METADATA_PARTIAL"}:
        badges.append(f'<span class="tag kind">{e(status)}</span>')
    elif status:
        badges.append(f'<span class="tag done">{e(status)}</span>')
    return " ".join(badges)


def _source_class_badges(src: dict) -> str:
    """Badge a source's provenance class and an abstract-only access status.
    Rendered only when the fields are present, so pre-Phase-3 reports (which omit
    them) stay unchanged. ``run_log`` and ``abstract_only`` get an amber tone to
    signal weaker standing; the other classes are neutral."""
    badges = []
    klass = (src.get("source_class") or "").strip().lower()
    if klass in _SOURCE_CLASS_LABELS:
        tone = "part" if klass == "run_log" else "kind"
        badges.append(f'<span class="tag {tone}">{e(_SOURCE_CLASS_LABELS[klass])}</span>')
    if (src.get("full_text_status") or "").strip().lower() == "abstract_only":
        badges.append('<span class="tag part">abstract-only</span>')
    return " ".join(badges)


def _verdicts_by_evidence(verdicts) -> dict:
    by_evidence: dict = {}
    if not isinstance(verdicts, list):
        return by_evidence
    for v in verdicts:
        if not isinstance(v, dict):
            continue
        eid = v.get("evidence_id")
        if eid:
            by_evidence.setdefault(eid, []).append(v)
    return by_evidence


def _verdict_badge_html(v: dict) -> str:
    verdict = str(v.get("verdict") or "").lower()
    scope = str(v.get("scope_preserved") or "").lower()
    if verdict == "does_not_entail" or scope == "overclaimed":
        cls = "verdict-bad"
    elif verdict in {"partial", "uncertain"} or scope in {"narrowed", "uncertain"}:
        cls = "verdict-warn"
    else:
        cls = "verdict-ok"
    claim = v.get("claim_id")
    rationale = v.get("rationale") or ""
    judged = v.get("judged_claim") or ""
    review = " · review" if v.get("human_review_required") else ""
    return (
        '<div class="verdict-row">%s'
        '<span class="tag %s">%s</span>'
        '<span class="tag kind">scope: %s%s</span></div>%s'
        % (
            refs([claim]) if claim else "",
            cls,
            e(_label_for(EVIDENCE_VERDICT_LABELS, verdict) if verdict else "—"),
            e(scope or "—"),
            review,
            (
                (f'<span class="verdict-rationale">Judged: {text_refs(judged)}</span>' if judged else "")
                + (f'<span class="verdict-rationale">{text_refs(rationale)}</span>' if rationale else "")
                + _evidence_appraisal_html(v.get("evidence_appraisal"))
            ),
        )
    )


def _evidence_appraisal_html(appraisal) -> str:
    """08.3: small secondary badge row for source/study quality ratings. Purely
    advisory in the schema, so absence renders nothing (never a placeholder)."""
    if not isinstance(appraisal, dict):
        return ""
    chips = []
    for field, mapping in (
        ("methodological_risk", METHODOLOGICAL_RISK_LABELS),
        ("inference_type", INFERENCE_TYPE_LABELS),
        ("independent_replication", REPLICATION_LABELS),
        ("currency", CURRENCY_LABELS),
    ):
        val = appraisal.get(field)
        if val:
            chips.append(f'<span class="tag kind">{e(_label_for(mapping, val))}</span>')
    if not chips:
        return ""
    rationale = appraisal.get("rationale") or ""
    return (
        '<div class="appraisal-row">' + "".join(chips)
        + (f'<span class="verdict-rationale">{text_refs(rationale)}</span>' if rationale else "")
        + '</div>'
    )


def _evidence_verdicts_html(eid: str, verdicts_by_eid: dict) -> str:
    verdicts = verdicts_by_eid.get(eid) or []
    if not verdicts:
        return "—"
    return '<div class="verdict-list">' + "".join(_verdict_badge_html(v) for v in verdicts) + "</div>"
