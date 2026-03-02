"""
Ghost Reviewer Detector — Tests: Content Scorer
================================================
Unit tests for src/tools/content_scorer.py.

Run with:  pytest tests/test_content.py -v
"""

import pytest
from datetime import date

from tools.content_scorer import score_content_quality, ContentScore, SUPERLATIVES
from utils.validators import Review, ReviewerProfile


# ── Test Fixtures ──────────────────────────────────────────────────────────────

def _make_review(review_id: str, text: str, rating: int = 5) -> Review:
    """Helper to create a Review with custom text for content scoring tests."""
    return Review(
        review_id=review_id,
        reviewer_id=f"user_{review_id}",
        rating=rating,
        date=date.fromisoformat("2025-11-14"),
        text=text,
    )


# ── Tests ─────────────────────────────────────────────────────────────────────

class TestScoreContentQuality:

    def test_specific_review_scores_well(self):
        """
        A review mentioning a staff name and a specific dish should score >= 2.
        """
        review = _make_review(
            "r_specific",
            "Our server Marco was incredible. The cacio e pepe was silky and perfectly salted. "
            "The tiramisu was the best I've had outside of Rome."
        )
        result = score_content_quality([review])
        assert len(result) == 1
        assert result[0].specificity_score >= 2
        assert not result[0].is_flagged

    def test_generic_superlative_review_flagged(self):
        """
        A review composed almost entirely of superlatives with no concrete details
        should have a negative score and be flagged.
        """
        review = _make_review(
            "r_generic",
            "Amazing place! Great service! Fantastic food! Awesome atmosphere! Best ever! 10/10!"
        )
        result = score_content_quality([review])
        assert len(result) == 1
        assert result[0].specificity_score <= -1
        assert result[0].is_flagged

    def test_name_mention_adds_points(self):
        """
        Mentioning a staff member by name should add +2 to the score.
        """
        review_without_name = _make_review("r_no_name", "The food was okay and service was fine.")
        review_with_name = _make_review("r_with_name", "Ask for Sofia — she made the whole experience. Food was fine.")

        results = score_content_quality([review_without_name, review_with_name])

        no_name_score = next(r.specificity_score for r in results if r.review_id == "r_no_name")
        with_name_score = next(r.specificity_score for r in results if r.review_id == "r_with_name")

        assert with_name_score > no_name_score, \
            "Review mentioning a staff name should score higher"

    def test_flagged_reviews_have_flag_descriptions(self):
        """
        A flagged review should have at least one human-readable flag description.
        """
        review = _make_review(
            "r_flagged",
            "Amazing! Fantastic! Best ever! Perfect service! Outstanding!"
        )
        result = score_content_quality([review])
        assert result[0].is_flagged
        assert len(result[0].flags) >= 1, "Flagged reviews must include flag descriptions"

    def test_all_reviews_returned(self):
        """
        score_content_quality should return one ContentScore per input review,
        in the same order.
        """
        reviews = [
            _make_review("r1", "Amazing!"),
            _make_review("r2", "Our waiter James was excellent. The pasta was homemade."),
            _make_review("r3", "Great! Fantastic! Perfect! Best!"),
        ]
        results = score_content_quality(reviews)
        assert len(results) == 3
        assert [r.review_id for r in results] == ["r1", "r2", "r3"]

    def test_empty_input_returns_empty(self):
        """Edge case: empty review list."""
        result = score_content_quality([])
        assert result == []

    def test_superlatives_constant_is_populated(self):
        """
        The SUPERLATIVES constant should contain at least the core expected words.
        """
        expected = {"amazing", "fantastic", "awesome", "perfect", "great", "best"}
        assert expected.issubset(SUPERLATIVES), \
            f"SUPERLATIVES missing expected words: {expected - SUPERLATIVES}"

    def test_detailed_negative_review_not_flagged(self):
        """
        A detailed critical review should not be penalized just for being negative.
        """
        review = _make_review(
            "r_detailed_neg",
            "The chicken piccata was dry and over-seasoned. Our reservation was 45 minutes late. "
            "The manager (I didn't catch his name) apologized but offered nothing. "
            "Given the price point, this was a disappointment.",
            rating=2,
        )
        result = score_content_quality([review])
        assert not result[0].is_flagged, "Detailed negative review should not be flagged"
