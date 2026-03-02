"""
Ghost Reviewer Detector — Content Quality Scorer (Tool 4 of 4)
==============================================================
Scores each review for specificity and content quality.
Generic, vague, or template-style reviews score lower than
reviews that mention specific staff, dishes, or experiences.

Why it matters:
    Authentic reviews contain lived detail. Fake reviews — especially those
    written at scale — tend to be generic: heavy on superlatives, light on
    anything that couldn't be written without visiting the business.

Scoring rubric (per SKILL.md and ROADMAP.md Milestone 5):
    +2  Mentions a person's name (staff recognition)
    +2  Mentions a specific product, dish, or service name
    -2  80%+ of meaningful words are generic superlatives
        (amazing, fantastic, awesome, perfect, great, best, wonderful, excellent)
    -1  Business name appears 2 or more times in the review text
        (a SEO stuffing signal)

Threshold: reviews with specificity_score <= -1 are flagged.
"""

import re
from dataclasses import dataclass, field

from utils.validators import Review


# ── Constants ─────────────────────────────────────────────────────────────────

# Words considered generic superlatives with no informational value
SUPERLATIVES: frozenset[str] = frozenset({
    "amazing", "fantastic", "awesome", "perfect", "great", "best",
    "wonderful", "excellent", "outstanding", "phenomenal", "incredible",
    "superb", "exceptional", "brilliant", "terrific", "marvelous",
    "unbeatable", "top-notch", "first-class", "top", "world-class",
})

# Regex pattern for detecting a person's name mention
# Looks for capitalized words following "ask for", "thank", "server was", etc.
NAME_MENTION_PATTERN = re.compile(
    r"\b(?:ask for|asked for|our server|our waiter|our waitress|"
    r"thanks? to|shoutout to|props to)\s+([A-Z][a-z]+)",
    re.IGNORECASE,
)


# ── Data Model ────────────────────────────────────────────────────────────────

@dataclass
class ContentScore:
    """
    The content quality score for a single review.

    Attributes:
        review_id:          ID of the reviewed review.
        specificity_score:  Integer score (can be negative). Higher = more specific.
        flags:              Descriptions of which scoring rules fired.
        is_flagged:         True if specificity_score <= -1.
    """
    review_id: str
    specificity_score: int
    flags: list[str] = field(default_factory=list)
    is_flagged: bool = False


# ── Public API ────────────────────────────────────────────────────────────────

def score_content_quality(reviews: list[Review]) -> list[ContentScore]:
    """
    Score all reviews for content quality and specificity.

    Args:
        reviews: List of validated Review objects.

    Returns:
        A list of ContentScore objects — one per review, in the same order
        as the input list.

    Notes:
        - This function uses only regex and word-frequency analysis — no API calls.
        - The `business_name` field (for the -1 business name rule) must be extracted
          from the dataset. Use the most common non-superlative proper noun, or pass it
          explicitly if available in the input JSON's `business.name`.

    TODO: Implement this function.
        Starter steps for each review:
            score = 0
            1. Check for name mention: if NAME_MENTION_PATTERN.search(review.text): score += 2
            2. Check for specific product mention:
               - Tokenize text, look for non-superlative proper nouns or food vocabulary
               - Simple heuristic: any word not in SUPERLATIVES that is capitalized mid-sentence
                 and not a pronoun → +2
            3. Check superlative ratio:
               - words = text.lower().split()
               - superlative_count = sum(1 for w in words if w.strip(".,!?") in SUPERLATIVES)
               - if superlative_count / max(len(words), 1) >= 0.8: score -= 2
            4. Check business name frequency:
               - Not implemented until business name is available from context
               - Placeholder: implement when business.name is accessible
            5. is_flagged = (score <= -1)
        See ROADMAP.md Milestone 5 for full details.
    """
    raise NotImplementedError(
        "Implement score_content_quality() in tools/content_scorer.py. "
        "See ROADMAP.md Milestone 5 for the scoring rubric and implementation steps."
    )
