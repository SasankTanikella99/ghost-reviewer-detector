# Ghost Reviewer Detector — Agent Skill

## Purpose
Analyze a Yelp or Google Maps URL and detect likely fake/manipulated reviews 
using pattern analysis, writing style clustering, and reviewer history signals.

## Signals to Analyze

### 1. Timing Patterns
- Review bursts (5+ reviews in 48hrs)
- Seasonal clustering with no business reason
- Gap analysis (suspiciously quiet then sudden spike)

### 2. Reviewer Profile Red Flags
- Account created same day as review
- Only 1 total review ever written
- Reviewer has reviewed 10+ businesses in one day
- No profile photo, no friends

### 3. Writing Style Clustering
- Repeated phrases across different "users"
- Overly generic praise ("Amazing place! Great service! 10/10!")
- All 5-stars use superlatives, no specific details
- Suspiciously similar sentence structure across reviewers

### 4. Content Analysis
- No mention of specific staff, dishes, or experiences
- Reviews that read like marketing copy
- Excessive use of business name (SEO stuffing)
- Emotional tone inconsistent with rating

### 5. Rating Distribution
- Bimodal distribution (only 1s and 5s = review war)
- Sudden rating jump over short period

## Output Format
Return a structured JSON report:
{
  "verdict": "LIKELY MANIPULATED | MIXED SIGNALS | LOOKS AUTHENTIC",
  "confidence": 0-100,
  "red_flags": [...],
  "suspicious_review_ids": [...],
  "timeline_anomalies": [...],
  "summary": "plain English explanation"
}

## Constraints
- Never accuse a specific reviewer by name in public output
- Flag patterns, not individuals
- Always caveat that this is probabilistic, not definitive
```

---

## 🔄 Workflow Instructions
```
WORKFLOW: Ghost Review Detection

INPUT: A Yelp or Google Maps business URL

STEP 1 — SCRAPE
  → call scrape_reviews(url)
  → extract: reviewer_id, rating, date, text, reviewer_profile_url
  → if <10 reviews: return "Not enough data to analyze"

STEP 2 — TIMING ANALYSIS
  → call check_timing_patterns(reviews)
  → group reviews by week/month
  → flag any window where reviews > 2x the average weekly rate
  → store: burst_periods[]

STEP 3 — PROFILE ANALYSIS  
  → for each reviewer: call lookup_reviewer_profile(reviewer_id)
  → score each reviewer 0-3 red flags:
      +1 if review_count == 1
      +1 if account_age < 30 days at time of review
      +1 if reviews_per_day > 5 on any day
  → store: suspicious_reviewers[]

STEP 4 — WRITING STYLE CLUSTERING
  → call Claude sub-agent with all review texts
  → prompt: "Group these reviews by writing style similarity. 
     Flag clusters that share sentence structure, vocabulary, 
     or phrasing. Return cluster IDs."
  → store: style_clusters[]

STEP 5 — CONTENT QUALITY SCORING
  → for each review, score specificity:
      - mentions staff name? +2
      - mentions specific item/product? +2  
      - generic superlatives only? -2
      - contains business name 2+ times? -1
  → flag reviews scoring below threshold

STEP 6 — SYNTHESIZE
  → combine signals:
      burst_periods + suspicious_reviewers + style_clusters + low_specificity
  → calculate overall manipulation confidence score
  → identify which reviews are likely fake vs likely real

STEP 7 — REPORT
  → call generate_report(all_signals)
  → return structured verdict + plain English summary
  → include: "X of Y reviews show manipulation signals"