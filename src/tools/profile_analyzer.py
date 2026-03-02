"""
Ghost Reviewer Detector — Profile Analyzer (Tool 2 of 4)
========================================================
Scores each reviewer's profile metadata for red-flag signals indicating
a newly created, low-activity, or suspicious account.

Why it matters:
    Fake review services often create throwaway accounts specifically for
    review campaigns. These accounts share common characteristics:
    created recently, only 1–2 reviews total, no social graph (no friends,
    no photo). This tool quantifies those signals per reviewer.

Scoring (per SKILL.md and ROADMAP.md Milestone 3):
    +1  total_reviews == 1 (single-review account)
    +1  account was created within 30 days of the review date
    +1  reviewer posted 5+ reviews across different businesses on the same day
        (detected by grouping the dataset by reviewer_id + date)

Only reviewers with red_flag_score >= 2 are returned as suspicious.
Reviewers with score 1 are not surfaced — a single-review account is not
automatically fake; they just haven't reviewed much.
"""

from dataclasses import dataclass, field
from datetime import date

from utils.validators import Review


# ── Data Model ────────────────────────────────────────────────────────────────

@dataclass
class SuspiciousReviewer:
    """
    A reviewer whose profile metadata shows 2 or more red flag signals.

    Attributes:
        reviewer_id:            Anonymized reviewer ID (never a name).
        red_flag_score:         Sum of triggered signals (0–3).
        flags:                  Human-readable descriptions of each triggered flag.
        associated_review_ids:  IDs of reviews this reviewer posted in the dataset.
    """
    reviewer_id: str
    red_flag_score: int
    flags: list[str]
    associated_review_ids: list[str] = field(default_factory=list)


# ── Public API ────────────────────────────────────────────────────────────────

def analyze_reviewer_profiles(reviews: list[Review]) -> list[SuspiciousReviewer]:
    """
    Score each reviewer's profile for red-flag signals.

    Args:
        reviews: List of validated Review objects.

    Returns:
        A list of SuspiciousReviewer objects for accounts with score >= 2.
        Returns [] if no suspicious profiles are found.

    Notes:
        - If reviewer_profile is None or fields are None, those signals are skipped
          (treated as "unknown", not suspicious).
        - The "5+ reviews in a day" signal requires multiple reviews from the same
          reviewer_id in the dataset — this is a within-dataset calculation.

    TODO: Implement this function.
        Starter steps:
            1. Build a dict: reviewer_id → list[Review] (group reviews by reviewer)
            2. For each reviewer group, extract profile from any review's .reviewer_profile
            3. Compute red_flag_score using the three scoring rules above
            4. Build human-readable flags list for each triggered rule
            5. Return SuspiciousReviewer only if red_flag_score >= 2
        See ROADMAP.md Milestone 3 for detailed guidance.
    """
    raise NotImplementedError(
        "Implement analyze_reviewer_profiles() in tools/profile_analyzer.py. "
        "See ROADMAP.md Milestone 3 for scoring rules and edge cases."
    )
