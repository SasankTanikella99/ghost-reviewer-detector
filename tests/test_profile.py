"""
Ghost Reviewer Detector — Tests: Profile Analyzer
==================================================
Unit tests for src/tools/profile_analyzer.py.

Run with:  pytest tests/test_profile.py -v
"""

import pytest
from datetime import date

from tools.profile_analyzer import analyze_reviewer_profiles, SuspiciousReviewer
from utils.validators import Review, ReviewerProfile


# ── Test Fixtures ──────────────────────────────────────────────────────────────

def _make_review(
    review_id: str,
    reviewer_id: str,
    review_date: str,
    total_reviews: int | None = None,
    account_created: str | None = None,
    has_photo: bool | None = None,
    friend_count: int | None = None,
) -> Review:
    """Helper to create a Review with a ReviewerProfile for testing."""
    profile = ReviewerProfile(
        total_reviews=total_reviews,
        account_created=date.fromisoformat(account_created) if account_created else None,
        has_profile_photo=has_photo,
        friend_count=friend_count,
    )
    return Review(
        review_id=review_id,
        reviewer_id=reviewer_id,
        rating=5,
        date=date.fromisoformat(review_date),
        text="Test review text.",
        reviewer_profile=profile,
    )


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestAnalyzeReviewerProfiles:

    def test_single_review_new_account_flagged(self):
        """
        A reviewer with total_reviews=1 and account created 5 days before the review
        should score 2 red flags and be returned as suspicious.
        """
        review = _make_review(
            review_id="r001",
            reviewer_id="u001",
            review_date="2025-11-14",
            total_reviews=1,
            account_created="2025-11-09",  # 5 days before review
        )
        result = analyze_reviewer_profiles([review])

        assert len(result) == 1
        assert result[0].reviewer_id == "u001"
        assert result[0].red_flag_score >= 2

    def test_established_reviewer_not_flagged(self):
        """
        A reviewer with 50 reviews and an account from 3 years ago should not be flagged.
        """
        review = _make_review(
            review_id="r002",
            reviewer_id="u002",
            review_date="2025-11-14",
            total_reviews=50,
            account_created="2022-03-01",
        )
        result = analyze_reviewer_profiles([review])
        assert result == []

    def test_single_red_flag_not_returned(self):
        """
        A reviewer with only 1 red flag (e.g., total_reviews=1 but old account)
        should NOT be returned — threshold is >= 2.
        """
        review = _make_review(
            review_id="r003",
            reviewer_id="u003",
            review_date="2025-11-14",
            total_reviews=1,
            account_created="2023-01-01",  # Old account, 1 review
        )
        result = analyze_reviewer_profiles([review])
        assert result == [], "Should not flag reviewers with only 1 red flag"

    def test_multiple_reviews_same_day_flagged(self):
        """
        A reviewer who posted reviews for 5 different businesses on the same day
        should get the +1 'reviews per day' flag.
        Combined with total_reviews=1 equivalent signals, score should reach >= 2.

        Note: This test requires multiple reviews from the same reviewer_id.
        """
        reviewer_id = "spammer_01"
        reviews = [
            _make_review(
                review_id=f"r{i:03d}",
                reviewer_id=reviewer_id,
                review_date="2025-11-14",
                total_reviews=5,
                account_created="2025-11-10",  # New account = +1 flag
            )
            for i in range(5)  # 5 reviews on the same day = +1 flag
        ]

        result = analyze_reviewer_profiles(reviews)

        assert len(result) == 1
        assert result[0].reviewer_id == reviewer_id
        assert result[0].red_flag_score >= 2

    def test_returns_associated_review_ids(self):
        """
        The returned SuspiciousReviewer should include the review IDs associated
        with that reviewer.
        """
        review = _make_review(
            review_id="r_test",
            reviewer_id="u_test",
            review_date="2025-11-14",
            total_reviews=1,
            account_created="2025-11-12",
        )
        result = analyze_reviewer_profiles([review])
        assert len(result) == 1
        assert "r_test" in result[0].associated_review_ids

    def test_empty_input_returns_empty(self):
        """Edge case: empty review list."""
        result = analyze_reviewer_profiles([])
        assert result == []

    def test_none_profile_fields_not_counted_as_flags(self):
        """
        If reviewer_profile fields are None (unknown), they should be skipped,
        not counted as red flags.
        """
        review = _make_review(
            review_id="r_unknown",
            reviewer_id="u_unknown",
            review_date="2025-11-14",
            # All profile fields left as None
        )
        result = analyze_reviewer_profiles([review])
        assert result == [], "Unknown profile data should not trigger flags"
