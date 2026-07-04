"""Council deliberation log, move effects, run manifest, cross-examination detail."""

from __future__ import annotations


from report.components.badges import _DISPOSITION_TAG, _MOVE_TAG
from report.components.base import _field_details, _fmt_datetime_html, e, refs, text_refs
from report.components.labels import (
    APPROX_COST_LABELS, APPROX_EFFORT_LABELS, APPROX_TIMELINE_LABELS,
    DECISION_IMPACT_LABELS, DISPOSITION_LABELS, RESOLUTION_STATUS_LABELS, _label_for,
)


def _round_label(r) -> str:
    """Normalise a round identifier to its bare ordinal ('round_1'/'R1' -> '1')."""
    s = str(r).strip()
    low = s.lower()
    if low.startswith("round_"):
        low = low[6:]
    elif low.startswith("round"):
        low = low[5:]
    elif low[:1] == "r" and low[1:2].isdigit():
        low = low[1:]
    return low.replace("_", " ").strip() or s


def _move_effect_html(effect) -> str:
    """Render a deliberation move's consequence: what a challenge changed."""
    if not isinstance(effect, dict):
        return ""
    ct = str(effect.get("change_type") or "").lower()
    if ct in ("", "none"):
        return ""
    field = effect.get("field") or "confidence"
    before, after = effect.get("before"), effect.get("after")
    if ct == "withdrawn":
        desc = "claim withdrawn"
    elif ct == "scope_narrowed":
        desc = f"{e(field)} scope narrowed" + (
            f": {text_refs(after)}" if after not in (None, "") else "")
    elif ct in ("confidence_delta", "status_change") or (before not in (None, "") or after not in (None, "")):
        arrow = f'{e(str(before))} &rarr; {e(str(after))}' if before not in (None, "") else e(str(after))
        desc = f"{e(field)} {arrow}"
    else:
        desc = e(ct.replace("_", " "))
    resolves = effect.get("resolves") or []
    res_html = f' · resolves {refs(resolves).strip()}' if resolves else ""
    return f'<div class="mv-effect"><span class="mv-effect-label">Effect</span> {desc}{res_html}</div>'


def _claim_effects_from_deliberation(moves) -> dict:
    """Map claim_id -> its last confidence/status effect, for the claims ledger.

    Lets the ledger show a before&rarr;after delta ('0.73 &rarr; 0.61 after R1
    challenge') driven by cross-examination moves."""
    out: dict = {}
    if not isinstance(moves, list):
        return out
    for m in moves:
        if not isinstance(m, dict):
            continue
        eff = m.get("effect")
        if not isinstance(eff, dict):
            continue
        ct = str(eff.get("change_type") or "").lower()
        if ct in ("", "none"):
            continue
        target = m.get("target_id") or m.get("target_claim_id")
        if not target or not str(target).startswith("C-"):
            continue
        out[target] = {
            "change_type": ct,
            "field": eff.get("field") or "confidence",
            "before": eff.get("before"),
            "after": eff.get("after"),
            "round": m.get("round"),
            "move_type": m.get("move") or m.get("move_type"),
        }
    return out


def _run_manifest_html(m) -> str:
    """Render the minimal run manifest (dispatch mode, models/lenses, retrieval
    tools, timestamp, schema/version) in the appendix. Attests the *claim* of
    independent dispatch — not proof of it; the copy says so."""
    if not isinstance(m, dict) or not m:
        return ""
    rows = ""

    def _row(label, val_html):
        return f'<tr><th scope="row">{e(label)}</th><td>{val_html}</td></tr>'

    if m.get("generated_at"):
        rows += _row("Generated", _fmt_datetime_html(str(m["generated_at"])))
    if m.get("dispatch_mode"):
        rows += _row("Dispatch mode", e(str(m["dispatch_mode"]).replace("_", " ")))
    if m.get("independent_contexts") is not None:
        rows += _row("Independent contexts", "yes" if m["independent_contexts"] else "no")
    if m.get("reviewer_independent_context") is not None:
        rows += _row("Reviewer independent context",
                     "yes" if m["reviewer_independent_context"] else "no")
    mpl = m.get("models_per_lens")
    if isinstance(mpl, dict) and mpl:
        items = "".join(
            f'<li><b style="text-transform:capitalize">{e(str(k))}</b>: {e(str(v))}</li>'
            for k, v in mpl.items())
        rows += _row("Models per lens", f'<ul class="clean">{items}</ul>')
    tools = m.get("retrieval_tools_used")
    if isinstance(tools, list) and tools:
        chips = "".join(f'<span class="tag kind">{e(str(t))}</span> ' for t in tools)
        rows += _row("Retrieval tools used", chips)
    elif isinstance(tools, list):
        rows += _row("Retrieval tools used", '<span class="tag open">none — claims are unsupported</span>')
    if m.get("schema_version"):
        rows += _row("Schema version", e(str(m["schema_version"])))
    if m.get("generator_version"):
        rows += _row("Generator version", e(str(m["generator_version"])))
    if not rows:
        return ""
    note = ('<p class="lead">This manifest records how the run was dispatched. It attests the '
            '<b>claim</b> of independent lens contexts and the tools invoked — it is not itself '
            'proof that the lenses reasoned independently.</p>')
    return f'{note}<table class="manifest-table"><tbody>{rows}</tbody></table>'


def _deliberation_html(moves) -> str:
    if not isinstance(moves, list) or not moves:
        return ""
    by_round: dict = {}
    order: list = []
    for m in moves:
        if not isinstance(m, dict):
            continue
        r = m.get("round", "")
        if r not in by_round:
            by_round[r] = []
            order.append(r)
        by_round[r].append(m)
    if not order:
        return ""
    out = ""
    for r in order:
        label = str(r).replace("round_", "").replace("_", " ").strip() or e(r)
        out += f'<p class="round-h">Round {e(label)}</p><div class="moves">'
        for m in by_round[r]:
            mt = str(m.get("move_type") or m.get("move") or "").lower().replace("_", "-")
            mcls, mlbl = _MOVE_TAG.get(mt, ("kind", mt.replace("-", " ") or "move"))
            lens = str(m.get("perspective") or m.get("lens") or "").replace("_", " ")
            tparts = []
            for key in ("target_claim_id", "conflict_id", "target_id"):
                if m.get(key):
                    tparts.append(refs([m[key]]).strip())
            target = " ".join(p for p in tparts if p)
            text = m.get("text") or m.get("statement") or ""
            mid = m.get("move_id")
            mid_html = f'<span class="mv-id mono">{e(mid)}</span>' if mid else ""
            effect_html = _move_effect_html(m.get("effect"))
            disposition = m.get("disposition")
            dcls, dlbl = _DISPOSITION_TAG.get(
                str(disposition).lower(), (None, None)) if disposition else (None, None)
            disposition_html = (
                f'<span class="tag {dcls}">{e(_label_for(DISPOSITION_LABELS, disposition))}</span>'
                if dcls else "")
            responds_to = m.get("responds_to")
            responds_html = (
                f'<p class="mv-responds">&#8618; responds to {refs([responds_to]).strip()}</p>'
                if responds_to else "")
            meta = _field_details((
                ("round", m.get("round")),
                ("move", m.get("move") or m.get("move_type")),
                ("move_id", mid),
                ("responds_to", responds_to),
                ("disputed_evidence", m.get("disputed_evidence")),
                ("disposition", disposition),
                ("effect", m.get("effect")),
                ("created_at", m.get("created_at")),
            ), "Move metadata")
            out += ('<div class="move"><div class="mv-side">'
                    f'{mid_html}'
                    f'<span class="mv-lens">{e(lens)}</span>'
                    f'<span class="tag {mcls}">{e(mlbl)}</span>'
                    f'{disposition_html}'
                    f'<span class="mv-target">{target}</span></div>'
                    f'<div class="mv-text">{responds_html}{text_refs(text)}{effect_html}{meta}</div></div>')
        out += "</div>"
    return out


def _resolution_plan_inner(plan) -> str:
    """Render a contradiction's resolution_plan body (07d): evidence type, the
    proposed experiment/source, ordinal effort + decision-impact chips, and linked
    claims/options/tripwires. Shared by the appendix detail view and the merged
    disagreement section. Returns "" when the plan is not a usable dict — so a
    record without a plan renders nothing new."""
    if not isinstance(plan, dict):
        return ""
    rows = ""
    ev = plan.get("evidence_type_needed")
    if isinstance(ev, str) and ev.strip():
        rows += f'<p class="rp-line"><span class="rp-k">Evidence needed</span> {text_refs(ev)}</p>'
    exp = plan.get("proposed_experiment_or_source")
    if isinstance(exp, str) and exp.strip():
        rows += f'<p class="rp-line"><span class="rp-k">Proposed</span> {text_refs(exp)}</p>'
    src = plan.get("data_source")
    if isinstance(src, str) and src.strip():
        rows += f'<p class="rp-line"><span class="rp-k">Data source</span> {text_refs(src)}</p>'
    chips = ""
    effort = plan.get("approx_effort")
    if isinstance(effort, str) and effort.strip():
        chips += (f'<span class="rp-chip rp-effort rp-effort-{e(effort)}">'
                  f'{e(_label_for(APPROX_EFFORT_LABELS, effort))}</span>')
    impact = plan.get("decision_impact")
    if isinstance(impact, str) and impact.strip():
        label = _label_for(DECISION_IMPACT_LABELS, impact)
        chips += f'<span class="rp-chip rp-impact rp-impact-{e(impact)}">{e(label)}</span>'
    if chips:
        rows += f'<p class="rp-chips">{chips}</p>'
    links = []
    lc = [c for c in (plan.get("linked_claims") or []) if c]
    if lc:
        links.append("Claims:" + refs(lc))
    lt = [t for t in (plan.get("linked_tripwires") or []) if t]
    if lt:
        # T-### is not yet in the linkifier's id pattern (Phase 8 extends it); until
        # then refs() degrades it to a plain monospace chip — graceful, not broken.
        links.append("Tripwires:" + refs(lt))
    lo = [o for o in (plan.get("linked_options") or []) if isinstance(o, str) and o.strip()]
    if lo:
        links.append("Options: " + ", ".join(e(o) for o in lo))
    if links:
        rows += '<p class="rp-links">' + " · ".join(links) + "</p>"
    status = plan.get("status")
    if isinstance(status, str) and status.strip():
        rows += f'<p class="rp-status">Plan status: {e(status)}</p>'
    rows += _pilot_design_inner(plan.get("pilot_design"))
    return rows


def _pilot_design_inner(pilot) -> str:
    """Render a resolution_plan's optional pilot_design sub-block (09.2): the
    proposed experiment, ordinal cost/timeline chips, stop/go criteria, and
    rationale. Returns "" when absent — a plan without a pilot_design renders
    nothing new, same discipline as _resolution_plan_inner."""
    if not isinstance(pilot, dict):
        return ""
    rows = ""
    summary = pilot.get("experiment_summary")
    if isinstance(summary, str) and summary.strip():
        rows += f'<p class="rp-line"><span class="rp-k">Pilot</span> {text_refs(summary)}</p>'
    threshold = pilot.get("success_threshold")
    if isinstance(threshold, str) and threshold.strip():
        rows += (f'<p class="rp-line"><span class="rp-k">Success threshold</span> '
                  f'{text_refs(threshold)}</p>')
    chips = ""
    cost = pilot.get("approx_cost")
    if isinstance(cost, str) and cost.strip():
        chips += (f'<span class="rp-chip rp-effort rp-effort-{e(cost)}">'
                  f'{e(_label_for(APPROX_COST_LABELS, cost))}</span>')
    timeline = pilot.get("approx_timeline")
    if isinstance(timeline, str) and timeline.strip():
        chips += f'<span class="rp-chip">{e(_label_for(APPROX_TIMELINE_LABELS, timeline))}</span>'
    if chips:
        rows += f'<p class="rp-chips">{chips}</p>'
    criteria = pilot.get("stop_go_criteria")
    if isinstance(criteria, dict):
        go_if = criteria.get("go_if")
        if isinstance(go_if, str) and go_if.strip():
            rows += f'<p class="rp-line"><span class="rp-k">Go if</span> {text_refs(go_if)}</p>'
        stop_if = criteria.get("stop_if")
        if isinstance(stop_if, str) and stop_if.strip():
            rows += f'<p class="rp-line"><span class="rp-k">Stop if</span> {text_refs(stop_if)}</p>'
    rationale = pilot.get("rationale")
    if isinstance(rationale, str) and rationale.strip():
        rows += f'<p class="rp-line"><span class="rp-k">Why</span> {text_refs(rationale)}</p>'
    return rows


def _cx_detail_html(detail: dict, claim_by_id: dict, show_plan: bool = True) -> str:
    """Render a contradiction's positions/detail. ``show_plan=False`` suppresses the
    inline resolution plan so it is not printed twice — the disagreement section
    renders each plan once, under "What would settle them" (A6 dedup)."""
    def pos(cid):
        cl = claim_by_id.get(cid)
        chip = refs([cid]).strip() if cid else ""
        if cl:
            who = str(cl.get("perspective", "")).replace("_", " ")
            who_html = f'<b style="text-transform:capitalize">{e(who)}</b> ' if who else ""
            return f'{who_html}{chip} — {text_refs(cl.get("claim_text", ""))}'
        return chip
    inner = ""
    meta = []
    if detail.get("topic"):
        meta.append(f"Topic: {detail.get('topic')}")
    if detail.get("relationship"):
        meta.append(f"Relationship: {detail.get('relationship')}")
    if detail.get("resolution_status"):
        meta.append(f"Resolution: {_label_for(RESOLUTION_STATUS_LABELS, detail.get('resolution_status'))}")
    resolution = detail.get("resolution") if isinstance(detail.get("resolution"), dict) else None
    if detail.get("human_review_required") is not None:
        meta.append("Human review required: " + ("yes" if detail.get("human_review_required") else "no"))
    if meta:
        inner += f'<p class="cx-meta">{e(" · ".join(meta))}</p>'
    if detail.get("contradiction_id") and detail.get("contradiction_id") != detail.get("conflict_id"):
        inner += f'<p class="cx-meta">Contradiction ID: {refs([detail.get("contradiction_id")]).strip()}</p>'
    if detail.get("claim_ids"):
        inner += f'<p class="cx-pos">Claims: {refs(detail.get("claim_ids")).strip()}</p>'
    if detail.get("scope_dimension"):
        inner += f'<p class="cx-meta">Scope dimension: {text_refs(detail.get("scope_dimension"))}</p>'
    why = detail.get("why_it_matters") or detail.get("topic")
    if why:
        inner += f'<p class="cx-why">{text_refs(why)}</p>'
    if detail.get("claim_a_id"):
        inner += f'<p class="cx-pos">{pos(detail.get("claim_a_id"))}</p>'
    if detail.get("claim_b_id"):
        inner += f'<p class="cx-pos">{pos(detail.get("claim_b_id"))}</p>'
    if detail.get("evidence_balance"):
        inner += f'<p class="cx-bal">Evidence balance: <b>{e(detail["evidence_balance"])}</b></p>'
    if detail.get("next_question"):
        inner += f'<p class="cx-nq">Next question: {text_refs(detail["next_question"])}</p>'
    if detail.get("decisive_missing_evidence"):
        inner += f'<p class="cx-nq">Decisive missing evidence: {text_refs(detail["decisive_missing_evidence"])}</p>'
    if resolution:
        basis = str(resolution.get("basis") or "none").lower()
        ev_ids = resolution.get("evidence_ids") or []
        mv_ids = resolution.get("move_ids") or []
        refs_html = ""
        if ev_ids:
            refs_html += f' · evidence {refs(ev_ids).strip()}'
        if mv_ids:
            refs_html += f' · moves {refs(mv_ids).strip()}'
        credited = basis not in ("", "none") and (ev_ids or mv_ids)
        badge_cls = "done" if credited else "open"
        badge = "credited" if credited else "uncredited"
        inner += ('<div class="cx-resolution"><p class="cx-meta">'
                  f'Resolution basis: <span class="tag kind">{e(basis)}</span> '
                  f'<span class="tag {badge_cls}">{badge}</span>{refs_html}</p>')
        if resolution.get("rationale"):
            inner += f'<p class="cx-why">{text_refs(resolution["rationale"])}</p>'
        inner += "</div>"
    plan_html = _resolution_plan_inner(detail.get("resolution_plan")) if show_plan else ""
    if plan_html:
        inner += ('<div class="cx-plan"><p class="cx-meta">How to resolve this</p>'
                  + plan_html + "</div>")
    if not inner:
        return ""
    return f'<details class="cx-detail"><summary>Positions &amp; detail</summary>{inner}</details>'
