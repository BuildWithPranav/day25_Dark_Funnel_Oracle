from __future__ import annotations

from collections import Counter

from app.models.schemas import BuyingCommittee, BuyingSignal, CompanyResolution

HIGH_INTENT_PATH_HINTS: dict[str, str] = {
    "/pricing": "pricing pressure and vendor evaluation",
    "/security": "security review and compliance due diligence",
    "/api": "integration complexity and developer rollout",
    "/docs": "implementation planning and technical validation",
    "/case-studies": "proof of ROI and deployment confidence",
}


def classify_pain_point(paths: list[str]) -> str:
    """Infer likely buying intent from visited URLs."""

    scores: Counter[str] = Counter()
    for path in paths:
        lowered = path.lower()
        for hint, pain in HIGH_INTENT_PATH_HINTS.items():
            if hint in lowered:
                scores[pain] += 1
    if not scores:
        return "general platform evaluation"
    return scores.most_common(1)[0][0]


def calculate_score(visit_count_48h: int, total_minutes_estimate: float, confidence: float) -> tuple[float, str]:
    """Convert observed behavior into a priority score and urgency label."""

    score = min(100.0, (visit_count_48h * 12.5) + (total_minutes_estimate * 1.1) + (confidence * 20))
    if score >= 85:
        return score, "critical"
    if score >= 65:
        return score, "high"
    if score >= 40:
        return score, "medium"
    return score, "low"


def build_signal(
    resolution: CompanyResolution,
    committee: BuyingCommittee,
    paths: list[str],
    visit_count_48h: int,
    total_minutes_estimate: float,
) -> BuyingSignal:
    """Build a structured outbound recommendation for the sales team."""

    likely_pain_point = classify_pain_point(paths)
    score, urgency = calculate_score(visit_count_48h, total_minutes_estimate, resolution.confidence)
    exec_titles = [contact.title for contact in committee.contacts]
    subject = f"{resolution.company_name}: likely evaluating us for {likely_pain_point}"
    evidence = [
        f"{resolution.company_name} resolved from anonymous traffic with {resolution.confidence:.0%} confidence.",
        f"{visit_count_48h} high-intent visits in the last 48h.",
        f"Estimated {total_minutes_estimate:.1f} minutes of research across key assets.",
        f"Recent paths: {', '.join(paths[-5:])}",
    ]
    body = (
        f"Hi team — noticed {resolution.company_name} appears to be researching us around {likely_pain_point}. "
        f"Their activity centered on {paths[-1] if paths else 'high-intent pages'}. "
        f"Best first outreach targets: {', '.join(exec_titles[:3])}. "
        "Lead with proof points tied to the pages they reviewed, offer a technical migration plan, "
        "and include a fast path to a security or architecture call."
    )
    summary = (
        f":rotating_light: {resolution.company_name} ({resolution.company_domain}) is in an active buying cycle. "
        f"Urgency={urgency.upper()} | Score={score:.1f} | Pain point={likely_pain_point}. "
        f"Targets: {', '.join(exec_titles[:3])}."
    )
    return BuyingSignal(
        company_domain=resolution.company_domain,
        company_name=resolution.company_name,
        score=score,
        urgency=urgency,
        likely_pain_point=likely_pain_point,
        evidence=evidence,
        recommended_exec_titles=exec_titles,
        recommended_email_subject=subject,
        recommended_email_body=body,
        slack_summary=summary,
    )
