"""User-facing English display labels. Single source of truth for translating a
raw schema value (the string stored in the JSON/JSONL artifacts) into readable
report text — modeled on ``icons.py``'s ``LENS_ICONS`` pattern.

Schema values themselves never change: ``verify.py``, the templates, and the
cross-file ID checks all depend on the raw strings below staying exactly as
written in the artifacts. Only the render layer looks values up here. Never add
a second, divergent label dict elsewhere in ``scripts/report`` — extend the
matching dict below instead.
"""

from __future__ import annotations


CLAIM_TYPE_LABELS = {
    "fact": "Fact",
    "inference": "Inference",
    "forecast": "Forecast",
    "assumption": "Assumption",
    "recommendation": "Recommendation",
}

EVIDENCE_STATUS_LABELS = {
    "supported": "Supported",
    "partially_supported": "Partially Supported",
    "unsupported": "Unsupported",
    "contested": "Contested",
    "source_needed_hypothesis": "Hypothesis (Source Needed)",
}

FULL_TEXT_STATUS_LABELS = {
    "full_text": "Full Text Reviewed",
    "abstract_only": "Abstract/Snippet Only",
    "metadata_only": "Metadata Only (Not Read)",
}

CRITICALITY_LABELS = {
    "pivotal": "Pivotal - Could Flip the Recommendation",
    "contributing": "Contributing",
    "peripheral": "Peripheral",
}

EVIDENCE_VERDICT_LABELS = {
    "entails": "Supports the Claim",
    "partial": "Partially Supports",
    "does_not_entail": "Does Not Support",
    "uncertain": "Uncertain",
}

RESOLUTION_STATUS_LABELS = {
    "resolved": "Resolved",
    "partially_resolved": "Partially Resolved",
    "unresolved": "Unresolved",
    "open": "Open",
    "leaning": "Leaning (Not Yet Resolved)",
    "unresolvable_now": "Cannot Be Resolved Now",
}

APPROX_EFFORT_LABELS = {
    "low": "Low Effort",
    "medium": "Medium Effort",
    "high": "High Effort",
}

DECISION_IMPACT_LABELS = {
    "would_flip": "Would Flip the Decision",
    "might_flip": "Might Flip the Decision",
    "unlikely_to_change": "Unlikely to Change the Decision",
}

APPROX_COST_LABELS = {
    "low": "Low Cost",
    "medium": "Medium Cost",
    "high": "High Cost",
}

APPROX_TIMELINE_LABELS = {
    "days": "Days",
    "weeks": "Weeks",
    "months": "Months",
}

CHANGE_CLASS_LABELS = {
    "not_rechecked": "Not Re-checked",
    "unchanged": "No Change",
    "retracted": "Retracted",
    "superseded": "Superseded",
    "corrected": "Corrected",
    "unavailable": "Unavailable",
}

LENS_TONE_LABELS = {
    "support": "Supportive",
    "challenge": "Challenging",
    "caution": "Cautionary",
    "mixed": "Mixed",
}

QUALITY_GATE_VERDICT_LABELS = {
    "STRUCTURAL_PASS": "Structural Check: Passed",
    "STRUCTURAL_PASS_WITH_CAVEATS": "Structural Check: Passed With Caveats",
    "REVISE": "Needs Revision",
    "BLOCKED_PENDING_EVIDENCE": "Blocked - More Evidence Needed",
}

STATUS_LEVEL_LABELS = {
    "PASS": "Live-Verified",
    "ILLUSTRATIVE": "Illustrative (Not Verified)",
    "UNVERIFIED": "Unverified",
}

DISPOSITION_LABELS = {
    "upheld": "Upheld",
    "revised": "Revised",
    "unresolved": "Unresolved",
    "escalated": "Escalated",
}

PROVENANCE_CLASS_LABELS = {
    "live_web": "Live Web Retrieval",
    "offline_corpus": "Offline Corpus (Cached/Repeatable)",
    "user_provided": "User-Provided Sources",
    "synthetic": "Synthetic (No Retrieval)",
    "not_retrieved": "Not Retrieved",
}

OPTION_ROBUSTNESS_LABELS = {
    "robust": "Robust - Multiple Independent Claims",
    "single_point_of_failure": "Single Point of Failure",
    "fragile": "Fragile - No Pivotal Claim",
    "unsupported": "Unsupported",
}

METHODOLOGICAL_RISK_LABELS = {
    "low": "Low Methodological Risk",
    "moderate": "Moderate Methodological Risk",
    "high": "High Methodological Risk",
    "unclear": "Methodological Risk Unclear",
}

INFERENCE_TYPE_LABELS = {
    "descriptive": "Descriptive",
    "correlational": "Correlational",
    "mechanistic": "Mechanistic",
    "causal": "Causal",
}

REPLICATION_LABELS = {
    "replicated": "Independently Replicated",
    "single_study": "Single Study",
    "unknown": "Replication Unknown",
}

CURRENCY_LABELS = {
    "current": "Current",
    "dated": "Dated",
    "superseded_or_unknown": "Superseded or Unknown",
}

HIGH_STAKES_DOMAIN_LABELS = {
    "medicine": "Medicine",
    "policy": "Policy",
    "finance": "Finance",
    "safety": "Safety",
    "security": "Security",
    "institutional": "Institutional",
    "architecture": "System Architecture",
    "other": "Other High-Stakes Domain",
}

RECOMMENDATION_POSTURE_LABELS = {
    "full_recommendation": "Full Recommendation",
    "conditional_recommendation": "Conditional Recommendation",
    "abstain_pending_evidence": "Withheld - Pending Stronger Evidence",
    "abstain_requires_expert_signoff": "Withheld - Requires Expert Sign-Off",
}


def _label_for(mapping: dict, value) -> str:
    """Look up ``value`` in one of the label dicts above. An unknown or future
    schema value never crashes the renderer — it falls back to a title-cased
    rendering of the raw string (``"some_value"`` -> ``"Some Value"``)."""
    if value is None:
        return ""
    key = str(value)
    if key in mapping:
        return mapping[key]
    return key.replace("_", " ").strip().title()
