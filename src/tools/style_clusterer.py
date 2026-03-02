"""
Ghost Reviewer Detector — Writing Style Clusterer (Tool 3 of 4)
===============================================================
Uses a Claude sub-agent call to group reviews by writing style similarity,
identifying clusters that may have originated from the same source.

Why it matters:
    Fake review farms often use templates or the same writer for multiple
    "different" accounts. Sentence structure, vocabulary, and phrasing
    patterns reveal this even when the exact words differ slightly.

Approach:
    - Builds a prompt from prompts/style_cluster_prompt.md
    - Injects all review texts (with anonymized IDs)
    - Calls Claude, which returns a structured JSON cluster assignment
    - Parses and validates the response
    - Returns only clusters of size >= 2 with suspicion_level HIGH or MEDIUM

Important:
    - Review texts are sent without reviewer names or IDs visible to preserve
      anonymity in the prompt — only internal review_id labels are used.
    - If there are more than 50 reviews, batch them and merge overlapping clusters.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

import anthropic

from utils.validators import Review


# ── Data Model ────────────────────────────────────────────────────────────────

@dataclass
class StyleCluster:
    """
    A group of reviews that share statistically similar writing patterns.

    Attributes:
        cluster_id:       Auto-generated identifier (e.g. "cluster_1").
        review_ids:       IDs of the reviews Claude grouped together.
        shared_patterns:  Descriptions of the shared features Claude detected.
                          e.g. ["uses superlatives only", "no specific details",
                                "templated sentence structure"]
        suspicion_level:  "HIGH" | "MEDIUM" | "LOW"
                          Only HIGH and MEDIUM clusters are returned.
    """
    cluster_id: str
    review_ids: list[str]
    shared_patterns: list[str]
    suspicion_level: str  # "HIGH" | "MEDIUM" | "LOW"


# ── Prompt Path ───────────────────────────────────────────────────────────────

_PROMPT_PATH = Path(__file__).parent.parent.parent / "prompts" / "style_cluster_prompt.md"


# ── Public API ────────────────────────────────────────────────────────────────

def cluster_writing_styles(
    reviews: list[Review],
    client: anthropic.Anthropic,
    model: str = "claude-3-5-sonnet-20241022",
    max_tokens: int = 2048,
) -> list[StyleCluster]:
    """
    Use Claude to cluster reviews by writing style similarity.

    Args:
        reviews:    List of validated Review objects.
        client:     An initialized anthropic.Anthropic client.
        model:      Anthropic model to use. A smaller/faster model is fine here.
        max_tokens: Max tokens for Claude's response.

    Returns:
        A list of StyleCluster objects for clusters with suspicion_level HIGH or MEDIUM.
        Returns [] if Claude finds no suspicious clusters.

    Raises:
        ValueError: If Claude's response cannot be parsed as valid JSON.
        anthropic.APIError: If the API call fails.

    Notes:
        - The prompt template at prompts/style_cluster_prompt.md controls
          exactly what Claude analyzes and what JSON structure it returns.
        - If reviews > 50, this function batches them automatically.

    TODO: Implement this function.
        Starter steps:
            1. Load the prompt template: _PROMPT_PATH.read_text()
            2. Build a review block: for each review, format as:
                   [r001] "Amazing place! Great service! 10/10..."
               (use review_id as the label, not reviewer_id)
            3. Inject the review block into the template
            4. Call client.messages.create(model=model, max_tokens=max_tokens,
                   messages=[{"role": "user", "content": full_prompt}])
            5. Extract the text from response.content[0].text
            6. Parse JSON: json.loads(extracted_text)
            7. Convert each cluster dict to a StyleCluster dataclass
            8. Filter to suspicion_level in ("HIGH", "MEDIUM") and len >= 2
        See ROADMAP.md Milestone 4 for the full implementation guide.
    """
    raise NotImplementedError(
        "Implement cluster_writing_styles() in tools/style_clusterer.py. "
        "See ROADMAP.md Milestone 4 and prompts/style_cluster_prompt.md."
    )
