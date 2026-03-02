"""
Ghost Reviewer Detector — Timing Analyzer (Tool 1 of 4)
=======================================================
Detects review burst periods: windows where the volume of reviews is
significantly higher than the historical baseline.

Why it matters:
    Fake review campaigns are often deployed in coordinated bursts — a business
    pays for a batch of reviews that all arrive within 24–72 hours. This tool
    surfaces those anomalies as scored time windows.

Algorithm (see also ROADMAP.md Milestone 2):
    1. Sort reviews by date ascending
    2. Compute a baseline weekly review rate over the full time span
    3. Slide a 7-day window across all review dates
    4. Flag any window where count > baseline_rate × 2.0
    5. Deduplicate overlapping windows (keep the highest-count per window)
"""

from dataclasses import dataclass
from datetime import date, timedelta

from utils.validators import Review


# ── Data Model ────────────────────────────────────────────────────────────────

@dataclass
class BurstPeriod:
    """
    A time window where review volume significantly exceeds the baseline rate.

    Attributes:
        start_date:    First date of the detected burst window.
        end_date:      Last date of the detected burst window.
        review_count:  Number of reviews in this window.
        expected_max:  The maximum expected count given the baseline rate.
        review_ids:    IDs of the reviews that fall in this window.
        severity:      "HIGH" if count > 4× baseline, "MEDIUM" if 2–4×.
    """
    start_date: date
    end_date: date
    review_count: int
    expected_max: float
    review_ids: list[str]
    severity: str  # "HIGH" | "MEDIUM"


# ── Public API ────────────────────────────────────────────────────────────────

def check_timing_patterns(reviews: list[Review]) -> list[BurstPeriod]:
    """
    Analyze a list of reviews for timing burst anomalies.

    Args:
        reviews: List of validated Review objects (any order).

    Returns:
        A list of BurstPeriod objects for each anomalous window found.
        Returns [] if no bursts are detected or data spans fewer than 2 weeks.

    Notes:
        - Reviews spanning fewer than 14 days are treated as a special case:
          all reviews on a single day when total span < 2 weeks = automatic flag.
        - This function is intentionally deterministic and has no API calls.
          It should be fully testable with synthetic data.

    TODO: Implement this function.
        See the algorithm sketch above and ROADMAP.md Milestone 2.
        Starter steps:
            1. reviews_sorted = sorted(reviews, key=lambda r: r.date)
            2. first_date, last_date = reviews_sorted[0].date, reviews_sorted[-1].date
            3. total_days = (last_date - first_date).days or 1
            4. baseline_rate = len(reviews) / (total_days / 7)
            5. Slide window and collect burst periods
            6. Assign severity: "HIGH" if count > 4 * baseline_rate else "MEDIUM"
    """
    raise NotImplementedError(
        "Implement check_timing_patterns() in tools/timing_analyzer.py. "
        "See ROADMAP.md Milestone 2 for the algorithm and edge cases."
    )
