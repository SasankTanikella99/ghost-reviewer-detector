# Ghost Reviewer Detector — Implementation Roadmap

This roadmap breaks the project into self-contained milestones. Each milestone is
independently testable. Complete them in order — later milestones depend on earlier ones.

---

## Milestone 0 — Setup (30 min)

**Goal:** Get the project running with zero logic, just verify the scaffolding works.

### Steps
1. Create a Python virtual environment and activate it
   ```bash
   python -m venv .venv && source .venv/bin/activate
   ```
2. Install dependencies from `requirements.txt`
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env`, add your Anthropic API key
4. Run `python src/agent.py --input data/sample_reviews.json`
   - Expected output: validation error or "Not enough data" if <10 reviews
5. Verify your API key works by running a minimal `anthropic.Anthropic().messages.create()`
   in a Python shell

### Done When
- [ ] `python src/agent.py --help` runs without import errors
- [ ] API key is validated at startup

---

## Milestone 1 — Input Layer (1–2 hrs)

**Goal:** Accept a JSON file, validate it against the schema, and return a clean
list of `Review` objects. No analysis yet.

### Files to Implement
- `src/utils/validators.py` — validate the JSON structure
- `data/schema.json` — define what a valid review looks like
- `data/sample_reviews.json` — build realistic test data

### What to Build
1. `load_reviews(path: str) -> list[Review]`
   - Opens the JSON file
   - Validates against `data/schema.json` using `jsonschema`
   - Returns a list of typed `Review` dataclass instances
   - Raises `ValueError` with clear message if validation fails

2. Build `sample_reviews.json` with at least 20 reviews, including:
   - A burst of 6 reviews posted on the same day (fake cluster)
   - 3 reviews from accounts with `total_reviews == 1`
   - 2 reviews with nearly identical phrasing ("Amazing place! Great service!")
   - Some legitimate-looking reviews with specific details

### Done When
- [ ] `validators.py` raises on malformed input
- [ ] `load_reviews("data/sample_reviews.json")` returns 20+ `Review` objects
- [ ] Each required field is present and correctly typed

---

## Milestone 2 — Timing Analyzer (1–2 hrs)

**Goal:** Detect review burst periods from the loaded review list.

### File to Implement
- `src/tools/timing_analyzer.py`

### What to Build
1. `check_timing_patterns(reviews: list[Review]) -> list[BurstPeriod]`
   - Group reviews by 7-day rolling windows
   - Calculate the baseline average weekly review rate
   - Flag any window where count > 2× the average
   - Return a list of `BurstPeriod(start_date, end_date, review_count, expected_max)`

2. Edge cases to handle:
   - Fewer than 4 weeks of data → adjust baseline logic, note in output
   - All reviews on the same day → flag entire dataset as anomalous
   - Reviews spanning multiple years → normalize by time period

### Algorithm Sketch
```
1. Sort reviews by date ascending
2. Compute total_weeks = (last_date - first_date).days / 7
3. baseline_rate = len(reviews) / total_weeks
4. Slide a 7-day window across all dates
5. If window_count > baseline_rate * 2.0: append to burst_periods
6. Deduplicate overlapping windows (keep the highest-count window)
```

### Done When
- [ ] Correctly identifies the burst cluster in `sample_reviews.json`
- [ ] Returns `[]` for an evenly distributed review set
- [ ] Unit test in `tests/test_timing.py` passes

---

## Milestone 3 — Profile Analyzer (1–2 hrs)

**Goal:** Score each reviewer for red-flag signals based on their profile metadata.

### File to Implement
- `src/tools/profile_analyzer.py`

### What to Build
1. `analyze_reviewer_profiles(reviews: list[Review]) -> list[SuspiciousReviewer]`
   - For each reviewer, compute a `red_flag_score` (0–3):
     - `+1` if `total_reviews == 1`
     - `+1` if account was created within 30 days of the review date
     - `+1` if reviewer posted reviews on 5+ different businesses in a single day
       (detected by grouping by `reviewer_id` and `date` across the dataset)
   - Return only reviewers with `red_flag_score >= 2`

2. `SuspiciousReviewer` dataclass:
   ```python
   @dataclass
   class SuspiciousReviewer:
       reviewer_id: str
       red_flag_score: int       # 0-3
       flags: list[str]          # human-readable flag descriptions
       associated_review_ids: list[str]
   ```

### Edge Cases
- A reviewer with 1 review is not automatically fake — only flag if combined with
  other signals
- Account age cannot always be determined — treat as unknown, not as a flag

### Done When
- [ ] Correctly flags the single-review + new-account reviewers in sample data
- [ ] Returns typed `SuspiciousReviewer` objects, not raw dicts
- [ ] Unit test in `tests/test_profile.py` passes

---

## Milestone 4 — Writing Style Clusterer (2–3 hrs)

**Goal:** Use a Claude sub-agent call to group reviews by writing style similarity
and identify clusters that look like they came from the same source.

### File to Implement
- `src/tools/style_clusterer.py`
- `prompts/style_cluster_prompt.md`

### What to Build
1. `cluster_writing_styles(reviews: list[Review], client: anthropic.Anthropic) -> list[StyleCluster]`
   - Build a prompt from `prompts/style_cluster_prompt.md`, injecting all review texts
   - Call `client.messages.create()` with the prompt
   - Parse Claude's structured JSON response into `StyleCluster` objects
   - Return clusters of size >= 2 (single-review clusters are not interesting)

2. `StyleCluster` dataclass:
   ```python
   @dataclass
   class StyleCluster:
       cluster_id: str
       review_ids: list[str]
       shared_patterns: list[str]   # e.g. ["uses superlatives", "no specific details"]
       suspicion_level: str         # "HIGH" | "MEDIUM" | "LOW"
   ```

3. Build `prompts/style_cluster_prompt.md`:
   - Instruct Claude to analyze sentence structure, vocabulary, and phrasing
   - Ask for JSON output with cluster assignments
   - Include few-shot examples of what a suspicious cluster looks like

### Key Considerations
- Keep the prompt short enough to fit all reviews within context
- If there are >100 reviews, batch them (50 at a time) and merge clusters
- Always ask Claude to return structured JSON, validate the response schema

### Done When
- [ ] Returns at least one cluster containing the two "Amazing place!" reviews
- [ ] Claude's response is parsed into typed `StyleCluster` objects
- [ ] If Claude returns malformed JSON, the tool catches it gracefully

---

## Milestone 5 — Content Scorer (1 hr)

**Goal:** Score each review for specificity and content quality. Low scores are a
signal of generic/templated reviews.

### File to Implement
- `src/tools/content_scorer.py`

### What to Build
1. `score_content_quality(reviews: list[Review]) -> list[ContentScore]`
   - For each review, compute a `specificity_score`:
     - `+2` if text mentions a person's name (regex: capitalized word after "great", "ask for", "thank")
     - `+2` if text mentions a specific product, dish, or service name
     - `-2` if text consists of 80%+ superlatives with no concrete nouns
       (check against a list: "amazing", "fantastic", "awesome", "perfect", "great", "best")
     - `-1` if the business name appears 2+ times in the review text
   - Flag reviews with `specificity_score <= -1`

2. `ContentScore` dataclass:
   ```python
   @dataclass
   class ContentScore:
       review_id: str
       specificity_score: int
       flags: list[str]
       is_flagged: bool
   ```

### Done When
- [ ] Generic reviews score <= 0, detailed reviews score >= 2
- [ ] Unit test in `tests/test_content.py` passes

---

## Milestone 6 — Report Generator (1 hr)

**Goal:** Combine all signals into the final structured JSON verdict.

### File to Implement
- `src/tools/report_generator.py`
- `prompts/synthesis_prompt.md`

### What to Build
1. `generate_report(burst_periods, suspicious_reviewers, style_clusters, content_scores) -> dict`
   - Count how many reviews appear in at least 2 signal categories
   - Calculate confidence:
     - Each signal category that fires: +20 points
     - Each review appearing in 3+ categories: +5 points (max +25)
     - Cap at 95 (never claim 100% certainty)
   - Determine verdict:
     - `confidence >= 70` → "LIKELY MANIPULATED"
     - `40 <= confidence < 70` → "MIXED SIGNALS"
     - `confidence < 40` → "LOOKS AUTHENTIC"
   - Build `suspicious_review_ids` (reviews flagged by 2+ tools)
   - Build `timeline_anomalies` from burst periods
   - Write plain-English `summary` via a Claude call using `synthesis_prompt.md`

2. Always include in the output:
   ```
   "Note: This analysis is probabilistic. Results indicate patterns, not proof of fraud."
   ```

### Done When
- [ ] Report JSON validates against the schema defined in `SKILL.md`
- [ ] Summary is coherent plain English
- [ ] Confidence does not exceed 95

---

## Milestone 7 — Orchestrator Agent (2–3 hrs)

**Goal:** Wire everything together into a single agent loop driven by Claude.

### File to Implement
- `src/agent.py`
- `src/skill_loader.py`
- `prompts/system_prompt.md`

### What to Build
1. `skill_loader.py`
   - `load_skill(path: str = "SKILL.md") -> str`
   - Reads the SKILL.md file and returns its contents as a string
   - This string is injected as the `system` parameter in Claude API calls

2. `agent.py` — main orchestration loop:
   ```
   1. Parse --input argument (path to review JSON)
   2. Load SKILL.md via skill_loader
   3. Load and validate reviews via validators
   4. Call tools in order:
        timing_results    = check_timing_patterns(reviews)
        profile_results   = analyze_reviewer_profiles(reviews)
        style_results     = cluster_writing_styles(reviews, client)
        content_results   = score_content_quality(reviews)
   5. Ask Claude (with SKILL.md as system prompt) to synthesize:
        - Pass all tool results as a combined context message
        - Ask Claude to reason about which signals are most significant
        - Claude returns the final confidence score and verdict reasoning
   6. Call generate_report() with all results + Claude's reasoning
   7. Print JSON report to stdout
   8. Save report to output/report_{timestamp}.json
   ```

3. Claude's role in step 5 is not just to fill in a template — it should reason about
   signal interactions (e.g., "the burst period and style cluster overlap on the same 3
   reviews — this is more significant than either signal alone").

### Done When
- [ ] `python src/agent.py --input data/sample_reviews.json` produces a full JSON report
- [ ] Claude's synthesis adds reasoning beyond what the tools returned
- [ ] Report is saved to `output/` with a timestamp in the filename

---

## Milestone 8 — Polish and Edge Cases (1–2 hrs)

### Tasks
- [ ] Handle fewer than 10 reviews gracefully (return early with message)
- [ ] Add `--verbose` flag to print step-by-step reasoning
- [ ] Add `--output` flag to specify the output file path
- [ ] Write a `CONTRIBUTING.md` note on how to add new signal tools
- [ ] Test with an "all-clean" dataset and verify verdict is "LOOKS AUTHENTIC"
- [ ] Confirm no reviewer names appear in any output

---

## Total Estimated Effort

| Milestone | Effort |
|---|---|
| 0 — Setup | 30 min |
| 1 — Input Layer | 1–2 hrs |
| 2 — Timing Analyzer | 1–2 hrs |
| 3 — Profile Analyzer | 1–2 hrs |
| 4 — Style Clusterer | 2–3 hrs |
| 5 — Content Scorer | 1 hr |
| 6 — Report Generator | 1 hr |
| 7 — Orchestrator Agent | 2–3 hrs |
| 8 — Polish | 1–2 hrs |
| **Total** | **~11–18 hours** |

---

## Extension Ideas (Post-MVP)

- Add a real scraping adapter behind an interface (swap in when ToS permits)
- Export report as PDF using `reportlab`
- Build a minimal Streamlit UI for non-technical users
- Add a "business owner response analysis" signal (canned responses = warning sign)
- Compare review language against known AI-generated text patterns
