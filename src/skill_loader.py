"""
Ghost Reviewer Detector — Skill Loader
=======================================
Reads SKILL.md from the project root and returns its contents as a string,
ready to be injected as the `system` parameter in an Anthropic API call.

Why this exists:
    The SKILL.md file is the single source of truth for the agent's behavior.
    By loading it at runtime, any edits to SKILL.md are immediately reflected
    in the agent's behavior without changing any Python code.

Usage:
    from skill_loader import load_skill
    system_prompt = load_skill()
    # → full contents of SKILL.md as a string
"""

from pathlib import Path


def load_skill(path: str | None = None) -> str:
    """
    Load the SKILL.md file and return its contents as a string.

    Args:
        path: Optional explicit path to the SKILL.md file. If not provided,
              searches upward from this file's location to find the project root.

    Returns:
        The full text of SKILL.md, ready to use as a system prompt.

    Raises:
        FileNotFoundError: If SKILL.md cannot be found at the given or inferred path.
    """
    if path is not None:
        skill_path = Path(path)
    else:
        # Walk upward from src/ to find the project root containing SKILL.md
        candidate = Path(__file__).parent
        while candidate != candidate.parent:
            skill_path = candidate / "SKILL.md"
            if skill_path.exists():
                break
            candidate = candidate.parent
        else:
            raise FileNotFoundError(
                "Could not locate SKILL.md. Make sure it exists in the project root."
            )

    if not skill_path.exists():
        raise FileNotFoundError(f"SKILL.md not found at: {skill_path}")

    return skill_path.read_text(encoding="utf-8")
