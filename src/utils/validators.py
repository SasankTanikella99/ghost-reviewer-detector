"""
Ghost Reviewer Detector — Input Validators
==========================================
Loads a review JSON file, validates it against data/schema.json,
and converts the raw dict data into typed Review dataclass instances.

Responsibilities:
    - Schema validation (structure and required fields)
    - Type coercion (e.g., date strings to datetime.date)
    - Raising clear, actionable errors when input is malformed
"""

import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

import jsonschema
from dateutil.parser import parse as parse_date


# ── Data Models ───────────────────────────────────────────────────────────────

@dataclass
class ReviewerProfile:
    """
    Metadata about the reviewer who wrote a review.
    All fields are optional because real-world data is often incomplete.
    """
    total_reviews: Optional[int] = None
    account_created: Optional[date] = None
    has_profile_photo: Optional[bool] = None
    friend_count: Optional[int] = None
    elite_status: Optional[bool] = None


@dataclass
class Review:
    """
    A single review, parsed and validated from the input JSON.
    This is the canonical data model used throughout the pipeline.
    """
    review_id: str
    reviewer_id: str
    rating: int                         # 1–5
    date: date                          # Parsed from ISO 8601 string
    text: str
    reviewer_profile: ReviewerProfile = field(default_factory=ReviewerProfile)


# ── Schema Path ───────────────────────────────────────────────────────────────

# Path to the JSON schema file, relative to this file's parent (src/).
_SCHEMA_PATH = Path(__file__).parent.parent / "data" / "schema.json"


# ── Public API ────────────────────────────────────────────────────────────────

def load_reviews(path: str) -> list[Review]:
    """
    Load and validate a review JSON file, returning a list of Review objects.

    Args:
        path: Path to the review JSON file. Must conform to data/schema.json.

    Returns:
        A list of validated Review dataclass instances.

    Raises:
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file is not valid JSON.
        jsonschema.ValidationError: If the JSON does not conform to schema.json.
        ValueError: If required fields have unexpected types after schema validation.

    Notes:
        - Returns only reviews that pass validation. Does not silently skip bad records.
        - Call len(result) to check if you have enough reviews before running analysis.
    """
    # Load the raw JSON
    raw = _load_json(path)

    # Load and compile the schema
    schema = _load_schema()

    # Validate the full dataset against the schema
    # Raises jsonschema.ValidationError with a descriptive message if invalid
    jsonschema.validate(instance=raw, schema=schema)

    # Convert raw dicts to typed Review objects
    reviews = [_parse_review(r) for r in raw["reviews"]]
    return reviews


# ── Private Helpers ────────────────────────────────────────────────────────────

def _load_json(path: str) -> dict:
    """Read and parse a JSON file. Raises FileNotFoundError or json.JSONDecodeError."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Review file not found: {path}")
    with open(file_path, encoding="utf-8") as f:
        return json.load(f)


def _load_schema() -> dict:
    """Load the JSON schema from data/schema.json."""
    if not _SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Schema file not found at {_SCHEMA_PATH}. "
            "Make sure you are running from the project root."
        )
    with open(_SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def _parse_review(raw: dict) -> Review:
    """
    Convert a raw review dict (already schema-validated) into a typed Review.

    Args:
        raw: A single review dict from the loaded JSON.

    Returns:
        A Review dataclass instance with date fields parsed to datetime.date.

    TODO: Implement this function.
        - Use parse_date() from dateutil to parse the "date" string
        - Build a ReviewerProfile from raw.get("reviewer_profile", {})
        - Parse "account_created" in the profile the same way
        - Return Review(**parsed_fields)
    """
    raise NotImplementedError(
        "Implement _parse_review() in utils/validators.py. "
        "See ROADMAP.md Milestone 1 for details."
    )
