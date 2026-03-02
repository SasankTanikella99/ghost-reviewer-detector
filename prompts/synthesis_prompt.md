# Ghost Reviewer Detector — Synthesis Prompt
# This template is loaded by src/agent.py in the _synthesize_with_claude() function.
# Placeholders are replaced at runtime with serialized tool outputs.
#
# Placeholders:
#   {{BURST_PERIODS_JSON}}        — JSON array of BurstPeriod results
#   {{SUSPICIOUS_REVIEWERS_JSON}} — JSON array of SuspiciousReviewer results
#   {{STYLE_CLUSTERS_JSON}}       — JSON array of StyleCluster results
#   {{CONTENT_SCORES_JSON}}       — JSON array of flagged ContentScore results
#   {{TOTAL_REVIEWS}}             — integer, total reviews in dataset
#
# How to use in code:
#   template = Path("prompts/synthesis_prompt.md").read_text()
#   full_prompt = (
#       template
#       .replace("{{BURST_PERIODS_JSON}}", json.dumps(burst_periods_serialized))
#       .replace("{{SUSPICIOUS_REVIEWERS_JSON}}", json.dumps(suspicious_reviewers_serialized))
#       ... etc.
#   )

You are analyzing the results of a multi-tool review authenticity check.
Four specialized tools have already run. Your job is to:

1. Reason about how the signals interact and overlap.
2. Determine how many reviews appear in multiple signal categories (this is the strongest
   indicator of manipulation).
3. Produce a recommended confidence score (0–95) and a plain-English summary.

## Tool Results

**Total reviews analyzed:** {{TOTAL_REVIEWS}}

**Timing Analysis (burst periods detected):**
{{BURST_PERIODS_JSON}}

**Profile Analysis (suspicious reviewer accounts):**
{{SUSPICIOUS_REVIEWERS_JSON}}

**Writing Style Clusters (suspicious style clusters):**
{{STYLE_CLUSTERS_JSON}}

**Content Quality (flagged low-specificity reviews):**
{{CONTENT_SCORES_JSON}}

## Your Task

Analyze these results and return a JSON object with the following structure:

```json
{
  "confidence_reasoning": "Plain English paragraph explaining the key signals, how they overlap, and what they suggest about the review set's authenticity.",
  "key_overlaps": [
    "r001 appears in burst period AND style cluster 1 AND content score — highest suspicion",
    "r002, r003, r004 form a timing + style overlap cluster"
  ],
  "recommended_confidence": 75,
  "verdict_reasoning": "The combination of a 6-review burst on a single day, all from new accounts, all in the same style cluster, drives high confidence of manipulation."
}
```

## Confidence Score Guidelines

Use the full range. Do not default to round numbers.
- 0–25:   Very little evidence. Could easily be coincidental.
- 26–45:  Some signals but weak or isolated. Worth watching.
- 46–69:  Multiple signals, some overlap. Suspicious but not conclusive.
- 70–85:  Strong pattern across multiple signal types with review overlap.
- 86–95:  Overwhelming convergence of signals. Only use for very clear cases.
- Never exceed 95. These findings are probabilistic, not forensic proof.

## Rules

- Return ONLY valid JSON. No markdown, no explanation text outside the JSON.
- The `confidence_reasoning` field must be a complete, readable paragraph (2–4 sentences).
- The `key_overlaps` field should list specific review IDs where signals converge.
- If no strong overlaps exist, explain why confidence is lower than the sum of parts.
