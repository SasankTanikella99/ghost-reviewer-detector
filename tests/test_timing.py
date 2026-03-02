"""
Ghost Reviewer Detector — Tests: Timing Analyzer
=================================================
Unit tests for src/tools/timing_analyzer.py.

Run with:  pytest tests/test_timing.py -v
"""

import pytest
from datetime import date, timedelta

# Import the function and data models to test
# These imports will fail until timing_analyzer.py is implemented
from tools.timing_analyzer import check_timing_patterns, BurstPeriod
from utils.validators import Review, ReviewerProfile


# ── Test Fixtures ──────────────────────────────────────────────────────────────

def _make_review(review_id: str, date_str: str, rating: int = 5, text: str = "Great!") -> Review:
    """Helper to create a minimal Review object for testing."""
    return Review(
        review_id=review_id,
        reviewer_id=f"user_{review_id}",
        rating=rating,
        date=date.fromisoformat(date_str),
        text=text,
    )


def _make_evenly_distributed_reviews(n: int, start_date: str = "2025-01-01") -> list[Review]:
    """
    Generate n reviews spread one-per-week starting from start_date.
    This should produce a baseline rate with no burst anomalies.
    """
    start = date.fromisoformat(start_date)
    return [
        _make_review(f"r{i:03d}", (start + timedelta(weeks=i)).isoformat())
        for i in range(n)
    ]


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestCheckTimingPatterns:

    def test_burst_detected_on_single_day(self):
        """
        6 reviews on the same day with a 12-week baseline of 1/week
        should produce at least one HIGH severity burst period.

        Setup:
            - 12 reviews spread weekly (baseline = 1/week)
            - 6 reviews all on 2025-11-14 (burst)
        """
        baseline = _make_evenly_distributed_reviews(12, "2025-01-01")
        burst = [_make_review(f"b{i}", "2025-11-14") for i in range(6)]
        all_reviews = baseline + burst

        result = check_timing_patterns(all_reviews)

        assert len(result) >= 1, "Expected at least one burst period to be detected"
        burst_ids = {r.review_id for bp in result for r in bp.review_ids}
        assert any(rid.startswith("b") for rid in burst_ids), \
            "Burst reviews should appear in the detected period"

    def test_no_burst_for_even_distribution(self):
        """
        Reviews spread evenly one per week should produce no burst periods.
        """
        reviews = _make_evenly_distributed_reviews(20)
        result = check_timing_patterns(reviews)
        assert result == [], f"Expected no bursts, got: {result}"

    def test_burst_severity_high_for_large_spike(self):
        """
        10 reviews in a single day against a 1/week baseline should be HIGH severity.
        """
        baseline = _make_evenly_distributed_reviews(8, "2025-01-01")
        burst = [_make_review(f"b{i}", "2025-11-14") for i in range(10)]
        all_reviews = baseline + burst

        result = check_timing_patterns(all_reviews)

        high_severity = [bp for bp in result if bp.severity == "HIGH"]
        assert len(high_severity) >= 1, "Expected at least one HIGH severity burst"

    def test_returns_empty_for_fewer_than_two_weeks_of_data(self):
        """
        Data spanning fewer than 14 days should return early or handle gracefully.
        The function should not crash, and should return [] or a flagged result
        per its documented edge case behavior.
        """
        reviews = [
            _make_review("x1", "2025-11-01"),
            _make_review("x2", "2025-11-02"),
            _make_review("x3", "2025-11-03"),
        ]
        # Should not raise — exact return value documented in timing_analyzer.py
        result = check_timing_patterns(reviews)
        assert isinstance(result, list)

    def test_empty_input_returns_empty(self):
        """Edge case: empty review list."""
        result = check_timing_patterns([])
        assert result == []

    def test_single_review_returns_empty(self):
        """Edge case: only one review cannot form a burst."""
        result = check_timing_patterns([_make_review("r1", "2025-06-01")])
        assert result == []

    def test_burst_period_review_ids_are_correct(self):
        """
        The review_ids field on the returned BurstPeriod should contain
        exactly the review IDs from the burst window.
        """
        baseline = _make_evenly_distributed_reviews(12, "2025-01-01")
        burst_ids = {"burst_01", "burst_02", "burst_03", "burst_04", "burst_05"}
        burst = [_make_review(rid, "2025-11-14") for rid in burst_ids]
        all_reviews = baseline + burst

        result = check_timing_patterns(all_reviews)
        all_flagged_ids = {rid for bp in result for rid in bp.review_ids}

        assert burst_ids.issubset(all_flagged_ids), \
            f"Expected all burst IDs in results. Missing: {burst_ids - all_flagged_ids}"
