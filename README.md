# Ghost Reviewer Detector

A skill-driven AI agent that analyzes business reviews and detects likely fake or
manipulated review patterns using timing analysis, reviewer profiling, writing style
clustering, and content quality scoring — powered by Claude as the orchestrator.

---

## What This Is

This project is a **blueprint and working scaffold** for a Ghost Reviewer Detector agent.
It is designed around the **Agent Skill** pattern: the `SKILL.md` file defines the agent's
specialized behavior, and Claude uses it as a system-level instruction set to reason through
the detection workflow.

It is **not** a web scraper. Review data is provided manually as a JSON file following the
schema in `data/schema.json`. This keeps the project focused on the intelligence layer —
which is where the interesting work is.

---

## Architecture Overview

```
User provides reviews (JSON)
        │
        ▼
┌──────────────────────────────────┐
│         src/agent.py             │  ◄── Claude (claude-3-5-sonnet) as orchestrator
│  Loads SKILL.md as system prompt │
│  Calls tools in sequence         │
└────────────┬─────────────────────┘
             │
   ┌─────────▼──────────┐
   │  Tool 1: Timing    │  check_timing_patterns()   → burst_periods[]
   │  Tool 2: Profiles  │  analyze_reviewer_profiles() → suspicious_reviewers[]
   │  Tool 3: Style     │  cluster_writing_styles()  → style_clusters[]   (Claude sub-call)
   │  Tool 4: Content   │  score_content_quality()   → low_quality_reviews[]
   │  Tool 5: Report    │  generate_report()         → final JSON verdict
   └─────────────────────┘
```

Claude acts as both the **orchestrator** (deciding which tool to call next, reasoning
about combined signals) and the **writing style analyzer** (a sub-agent call that clusters
review texts by linguistic similarity).

---

## Project Structure

```
Ghost Reviewer Detector/
│
├── SKILL.md                    # Core skill definition — the agent's "brain"
├── README.md                   # This file
├── ROADMAP.md                  # Step-by-step implementation guide
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
│
├── data/
│   ├── schema.json             # JSON schema for review input data
│   └── sample_reviews.json     # Sample dataset (mix of real-looking and fake-looking reviews)
│
├── src/
│   ├── __init__.py
│   ├── agent.py                # Main Claude orchestrator — entry point
│   ├── skill_loader.py         # Reads SKILL.md and injects it into the system prompt
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── timing_analyzer.py  # STEP 2: Detect review burst periods
│   │   ├── profile_analyzer.py # STEP 3: Score reviewer profile red flags
│   │   ├── style_clusterer.py  # STEP 4: Claude sub-agent for writing style clustering
│   │   ├── content_scorer.py   # STEP 5: Score review specificity and quality
│   │   └── report_generator.py # STEP 7: Build final structured JSON report
│   │
│   └── utils/
│       ├── __init__.py
│       └── validators.py       # Input validation and schema checking
│
├── prompts/
│   ├── system_prompt.md        # Full system prompt injected at agent startup
│   ├── style_cluster_prompt.md # Prompt template for writing style sub-agent
│   └── synthesis_prompt.md     # Prompt for final synthesis step
│
└── tests/
    ├── __init__.py
    ├── test_timing.py          # Unit tests for timing_analyzer
    ├── test_profile.py         # Unit tests for profile_analyzer
    └── test_content.py         # Unit tests for content_scorer
```

---

## How to Run (Once Implemented)

```bash
# 1. Clone / open the project
cd "Ghost Reviewer Detector"

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your Anthropic API key
cp .env.example .env
# Edit .env and paste your ANTHROPIC_API_KEY

# 5. Prepare your review data
# Edit data/sample_reviews.json or point to your own file

# 6. Run the agent
python src/agent.py --input data/sample_reviews.json

# 7. See the output
# A JSON report is printed to stdout and saved to output/report.json
```

---

## Input Format

Reviews must be provided as a JSON file. See `data/schema.json` for the full schema.
Minimum required fields per review:

```json
{
  "reviewer_id": "unique string",
  "rating": 1-5,
  "date": "YYYY-MM-DD",
  "text": "review text",
  "reviewer_profile": {
    "total_reviews": 1,
    "account_created": "YYYY-MM-DD",
    "has_photo": false,
    "friend_count": 0
  }
}
```

---

## Output Format

```json
{
  "verdict": "LIKELY MANIPULATED | MIXED SIGNALS | LOOKS AUTHENTIC",
  "confidence": 0,
  "red_flags": [],
  "suspicious_review_ids": [],
  "timeline_anomalies": [],
  "summary": "Plain English explanation of findings"
}
```

---

## Key Design Decisions

| Decision | Rationale |
|---|---|
| Claude as orchestrator | Claude can reason across tool outputs and decide when a signal is significant |
| SKILL.md as system prompt | Keeps the agent's behavior documented and version-controllable |
| No web scraping | ToS compliance; focus on the intelligence layer |
| Claude sub-call for style clustering | NLP clustering without deploying a dedicated ML model |
| Tool-per-step structure | Each analysis step is independently testable and replaceable |

---

## Ethical Notes

- This tool flags **patterns**, never accuses specific individuals
- All outputs include a caveat that findings are probabilistic, not definitive
- Reviewer names are never surfaced in public output
- Intended for business owners and consumer protection researchers, not harassment

---

## License

MIT — use freely, attribute kindly.
