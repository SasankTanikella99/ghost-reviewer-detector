"""
Ghost Reviewer Detector — Report Generator
==========================================
Combines the outputs of all analysis tools into the final structured
JSON verdict that is both machine-readable and human-understandable.

This is the last step in the pipeline (STEP 7 in SKILL.md).

Output contract (from SKILL.md):
    {
        "verdict":                "LIKELY MANIPULATED" | "MIXED SIGNALS" | "LOOKS AUTHENTIC",
        "confidence":             0–95  (never 100 — findings are probabilistic),
        "red_flags":              [...],  list of strings describing anomalies
        "suspicious_review_ids":  [...],  reviews flagged by 2+ tools
        "timeline_anomalies":     [...],  burst periods with date ranges and counts
        "summary":                "...",  plain English explanation
        "analysis_note":          "This analysis is probabilistic. Results indicate patterns,
                                   not proof of fraud.",
        "stats": {
            "total_reviews_analyzed": N,
            "reviews_flagged":        M,
            "flagged_percentage":     "X%"
        }
    }

Confidence scoring:
    Start at 0.
    +20 for each signal category that produced at least one result:
        burst_periods, suspicious_reviewers, style_clusters, flagged_content
    +5 for each review appearing in 3 or more signal categories (max +25 total)
    Cap at 95.

Verdict thresholds:
    >= 70  → LIKELY MANIPULATED
    40–69  → MIXED SIGNALS
    < 40   → LOOKS AUTHENTIC
"""

from dataclasses import dataclass, asdict

from utils.validators import Review
from tools.timing_analyzer import BurstPeriod
from tools.profile_analyzer import SuspiciousReviewer
from tools.style_clusterer import StyleCluster
from tools.content_scorer import ContentScore


# ── Public API ────────────────────────────────────────────────────────────────

def generate_report(
    reviews: list[Review],
    burst_periods: list[BurstPeriod],
    suspicious_reviewers: list[SuspiciousReviewer],
    style_clusters: list[StyleCluster],
    content_scores: list[ContentScore],
    synthesis: dict,
) -> dict:
    """
    Build the final structured JSON verdict from all analysis tool outputs.

    Args:
        reviews:              All reviews analyzed.
        burst_periods:        Output of timing_analyzer.check_timing_patterns().
        suspicious_reviewers: Output of profile_analyzer.analyze_reviewer_profiles().
        style_clusters:       Output of style_clusterer.cluster_writing_styles().
        content_scores:       Output of content_scorer.score_content_quality().
        synthesis:            Claude's reasoning dict, with keys:
                                  "confidence_reasoning": str
                                  "key_overlaps": list[str]
                                  "recommended_confidence": int

    Returns:
        A dict conforming to the output contract in SKILL.md.

    Notes:
        - `synthesis["recommended_confidence"]` can override the rule-based
          confidence score if Claude's reasoning is more nuanced.
        - Always include `analysis_note` in the output.

    TODO: Implement this function.
        Starter steps:
            1. Build a set of review_ids from each tool's output
            2. Find reviews in 2+ sets → suspicious_review_ids
            3. Find reviews in 3+ sets → apply per-review bonus (+5 each)
            4. Calculate rule_based_confidence using the scoring above
            5. Use max(rule_based_confidence, synthesis["recommended_confidence"])
               or average them — document your choice
            6. Determine verdict from confidence threshold
            7. Build red_flags list from all tool outputs' human-readable flags
            8. Build timeline_anomalies from burst_periods
            9. Use synthesis["confidence_reasoning"] as the summary
            10. Return the full dict per the output contract
        See ROADMAP.md Milestone 6 for full implementation guidance.
    """
    raise NotImplementedError(
        "Implement generate_report() in tools/report_generator.py. "
        "See ROADMAP.md Milestone 6 for the confidence scoring formula and output contract."
    )


# ── Private Helpers ────────────────────────────────────────────────────────────

def _get_review_ids_from_burst_periods(burst_periods: list[BurstPeriod]) -> set[str]:
    """Flatten all review IDs from burst period results."""
    ids = set()
    for bp in burst_periods:
        ids.update(bp.review_ids)
    return ids


def _get_review_ids_from_suspicious_reviewers(
    suspicious_reviewers: list[SuspiciousReviewer],
) -> set[str]:
    """Flatten all review IDs from suspicious reviewer results."""
    ids = set()
    for sr in suspicious_reviewers:
        ids.update(sr.associated_review_ids)
    return ids


def _get_review_ids_from_style_clusters(style_clusters: list[StyleCluster]) -> set[str]:
    """Flatten all review IDs from style cluster results."""
    ids = set()
    for sc in style_clusters:
        ids.update(sc.review_ids)
    return ids


def _get_flagged_content_ids(content_scores: list[ContentScore]) -> set[str]:
    """Return review IDs from content scores where is_flagged is True."""
    return {cs.review_id for cs in content_scores if cs.is_flagged}
