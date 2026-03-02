"""
Ghost Reviewer Detector — Main Orchestrator Agent
=================================================
Entry point for the detection pipeline.

Usage:
    python src/agent.py --input data/sample_reviews.json
    python src/agent.py --input data/sample_reviews.json --verbose
    python src/agent.py --input data/sample_reviews.json --output output/my_report.json

Flow:
    1. Parse CLI arguments
    2. Load SKILL.md as the system prompt (via skill_loader)
    3. Load and validate the review JSON (via validators)
    4. Run all analysis tools in sequence:
         - timing_analyzer   → burst_periods
         - profile_analyzer  → suspicious_reviewers
         - style_clusterer   → style_clusters  (calls Claude sub-agent)
         - content_scorer    → content_scores
    5. Call Claude (with SKILL.md as system prompt) to synthesize all tool results
         - Claude reasons about which signals overlap and how significant they are
         - Claude returns a confidence score and verdict reasoning
    6. Call report_generator to build the final structured JSON report
    7. Print report to stdout, save to output/
"""

import os
import json
import datetime
from pathlib import Path

import click
import anthropic
from dotenv import load_dotenv

# Local imports — implement each of these modules per the ROADMAP
from skill_loader import load_skill
from utils.validators import load_reviews
from tools.timing_analyzer import check_timing_patterns
from tools.profile_analyzer import analyze_reviewer_profiles
from tools.style_clusterer import cluster_writing_styles
from tools.content_scorer import score_content_quality
from tools.report_generator import generate_report


# ── Environment Setup ──────────────────────────────────────────────────────────

load_dotenv()


# ── CLI ────────────────────────────────────────────────────────────────────────

@click.command()
@click.option(
    "--input", "-i",
    required=True,
    type=click.Path(exists=True, file_okay=True, dir_okay=False),
    help="Path to the review JSON file. Must conform to data/schema.json.",
)
@click.option(
    "--output", "-o",
    default=None,
    type=click.Path(),
    help="Path to write the report JSON. Defaults to output/report_<timestamp>.json.",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    default=False,
    help="Print step-by-step reasoning and intermediate tool outputs.",
)
def main(input: str, output: str | None, verbose: bool) -> None:
    """
    Ghost Reviewer Detector — analyze a set of reviews for manipulation signals.

    Provide a JSON file of reviews (see data/schema.json) and receive a verdict
    with confidence score and plain-English summary.
    """

    # ── Step 0: Validate API key ───────────────────────────────────────────────
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise click.ClickException(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )

    client = anthropic.Anthropic(api_key=api_key)
    model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")

    # ── Step 1: Load SKILL.md as system prompt ─────────────────────────────────
    # The skill file defines the agent's specialized behavior and output contract.
    skill_system_prompt = load_skill()
    if verbose:
        click.echo("[SKILL] Loaded SKILL.md as system prompt.")

    # ── Step 2: Load and validate reviews ─────────────────────────────────────
    reviews = load_reviews(input)
    if verbose:
        click.echo(f"[INPUT] Loaded {len(reviews)} reviews from {input}.")

    if len(reviews) < 10:
        click.echo(
            json.dumps({
                "verdict": "INSUFFICIENT_DATA",
                "message": f"Only {len(reviews)} reviews found. At least 10 are needed for meaningful analysis.",
            }, indent=2)
        )
        return

    # ── Step 3: Run analysis tools ─────────────────────────────────────────────

    if verbose:
        click.echo("[STEP 2] Running timing pattern analysis...")
    burst_periods = check_timing_patterns(reviews)

    if verbose:
        click.echo(f"         → {len(burst_periods)} burst period(s) detected.")
        click.echo("[STEP 3] Running reviewer profile analysis...")

    suspicious_reviewers = analyze_reviewer_profiles(reviews)

    if verbose:
        click.echo(f"         → {len(suspicious_reviewers)} suspicious reviewer(s) found.")
        click.echo("[STEP 4] Running writing style clustering (Claude sub-agent)...")

    style_model = os.getenv("ANTHROPIC_STYLE_MODEL", model)
    style_clusters = cluster_writing_styles(reviews, client, model=style_model)

    if verbose:
        click.echo(f"         → {len(style_clusters)} suspicious style cluster(s) found.")
        click.echo("[STEP 5] Scoring content quality...")

    content_scores = score_content_quality(reviews)
    flagged_content = [s for s in content_scores if s.is_flagged]

    if verbose:
        click.echo(f"         → {len(flagged_content)} review(s) flagged for low content quality.")

    # ── Step 4: Claude synthesizes all signals ─────────────────────────────────
    # Claude receives all tool outputs and reasons about their combined significance.
    # This is where the skill's intelligence goes beyond rule-based scoring.
    #
    # Implementation note:
    #   - Build a user message that serializes all tool results to JSON
    #   - Use skill_system_prompt as the `system` parameter
    #   - Ask Claude to return a JSON object with:
    #       { "confidence_reasoning": str, "key_overlaps": list[str], "recommended_confidence": int }
    #   - Parse the response and feed it into generate_report()
    #
    # TODO: Implement synthesis call (see prompts/synthesis_prompt.md for the prompt template)

    synthesis_result = _synthesize_with_claude(
        client=client,
        model=model,
        system_prompt=skill_system_prompt,
        burst_periods=burst_periods,
        suspicious_reviewers=suspicious_reviewers,
        style_clusters=style_clusters,
        content_scores=content_scores,
        verbose=verbose,
    )

    # ── Step 5: Generate final report ─────────────────────────────────────────
    report = generate_report(
        reviews=reviews,
        burst_periods=burst_periods,
        suspicious_reviewers=suspicious_reviewers,
        style_clusters=style_clusters,
        content_scores=content_scores,
        synthesis=synthesis_result,
    )

    # ── Step 6: Output ─────────────────────────────────────────────────────────
    report_json = json.dumps(report, indent=2)
    click.echo(report_json)

    output_path = output or _default_output_path()
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(report_json)

    if verbose:
        click.echo(f"\n[OUTPUT] Report saved to {output_path}")


# ── Private Helpers ────────────────────────────────────────────────────────────

def _synthesize_with_claude(
    client: anthropic.Anthropic,
    model: str,
    system_prompt: str,
    burst_periods,
    suspicious_reviewers,
    style_clusters,
    content_scores,
    verbose: bool = False,
) -> dict:
    """
    Ask Claude to reason about the combined tool outputs and recommend a confidence score.

    Returns a dict with keys:
        - confidence_reasoning: str   (plain English explanation of Claude's reasoning)
        - key_overlaps: list[str]     (review IDs that appear in multiple signal categories)
        - recommended_confidence: int (0–95)

    See prompts/synthesis_prompt.md for the full prompt template.

    TODO: Implement this function.
    """
    # Placeholder — replace with actual Claude API call
    # using the template in prompts/synthesis_prompt.md
    raise NotImplementedError(
        "Implement _synthesize_with_claude() in agent.py. "
        "See prompts/synthesis_prompt.md for the prompt template and "
        "ROADMAP.md Milestone 7 for detailed instructions."
    )


def _default_output_path() -> str:
    """Generate a timestamped output filename."""
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"output/report_{ts}.json"


# ── Entrypoint ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()
