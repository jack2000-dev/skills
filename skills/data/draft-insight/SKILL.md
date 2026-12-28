---
name: draft-insight
description: "Convert raw findings, query results, or metrics into crisp, impact-ordered Key Insights (bold claim headline, concrete magnitude, interpretation, and optional next step), plus optional stakeholder summaries, recommendations, and limitations. Use when the user asks to draft insights, write key findings, summarize what numbers mean, or prepare report finding bullets. Do NOT use for profiling raw datasets (use profile-data), writing SQL queries (use write-sql), or running full end-to-end analysis (use data-analysis-frameworks)."
license: GPL-3.0-only
metadata:
  author: jack2000-dev
  version: 0.1.0
  category: data
  tags: "insights, storytelling, reporting, analytics, executive-summary"
---

# Draft Insight

Turn raw observations and numbers into decision-ready Key Insights with claims, concrete magnitudes, and clear next steps — without hedge soup.

## Why This Skill Exists

Most draft findings stop at passive observations ("churn went up in Q3") or bury the takeaway in hedging ("there may be a possible correlation"). Stakeholders want to know **what actually happened, how big it is, why it matters, and what to do next**. This skill enforces a sharp four-part structure and honest handling of incomplete data.

## When to Use

**Use when:**
- User pastes numbers, query outputs, chart takeaways, or rough notes and asks what they mean
- User says: "draft insights", "write key findings", "turn this into findings", "summarize this for stakeholders", "write recommendations from these insights"
- User asks to draft a Findings, Key Insights, Recommendations, or Limitations section of an analysis report (such as Section 9/10/11 in a structured report)

**Do NOT use when:**
- User wants to inspect an unknown CSV/Parquet/DataFrame (use `profile-data`)
- User wants SQL written to fetch or transform the numbers (use `write-sql`)
- User needs a full multi-phase data analysis plan from scratch (use `data-analysis-frameworks`)

## Critical

**CRITICAL: Before writing insights, enforce these rules:**
- **Claim, not observation.** State the finding as a direct takeaway, not a neutral description.
- **Numbers anchor every claim.** Never invent, round dishonestly, or extrapolate missing magnitudes. If a required number is absent, mark it `[missing: need X]` instead of guessing.
- **No hedge soup.** Drop "may", "might", "could suggest", and "seems to". State causal vs. correlational scope honestly — put data uncertainty in a separate **Limitations** line.
- **3–5 insights max.** More than 5 is noise. Order by business impact, not chronology.
- **One insight, one idea.** Do not cram two unrelated metrics into one bullet.

## Instructions

### Step 1: Extract Distinct Claims

Read the user's raw findings, query outputs, or notes. Separate facts (numbers observed) from interpretations (business meaning) and gaps (what is missing or unproven).

### Step 2: Build Each Insight Using the 4-Part Anatomy

1. **Headline** (bold, one short clause) — the claim
2. **Magnitude** — exact supporting numbers, ratios, or deltas
3. **Interpretation** — what it means for the decision or problem (1 sentence)
4. **Next step** (optional) — specific investigation or action

### Step 3: Order and Prune

Rank insights from highest to lowest decision impact. Keep 3–5 bullets (fewer if the input only supports 1–2 genuine claims).

### Step 4: Add Optional Companions When Requested

- **Stakeholder summary:** 2 plain-language sentences (no jargon, headline + implication).
- **Recommendation:** pair an insight with `Action`, `Priority` (`High` / `Med` / `Low`), and `Suggested owner` (only if given or clearly implied; otherwise `[TBD]`).
- **Limitations:** list specific data gaps, biases, or unverified causality separately from the insights.

## Output Format

```markdown
**1. [Claim, not observation]** — [Concrete magnitude]. [One-sentence interpretation]. Next: [optional action or investigation].

**2. [Claim, not observation]** — [Concrete magnitude]. [One-sentence interpretation]. Next: [optional action or investigation].
```

When data gaps affect confidence, append:

```markdown
**Limitations**
- [Specific gap, caveat, or unproven causal link]
```

## Examples

### Example 1 — Common case (query results)

**Input:** "After our June price increase, legacy plan churn went from 2% to 6% within 30 days. New plans stayed flat at 1.8%. Legacy accounts drove 60% of total churn in Q3."

**Actions:**
1. Turn the strongest relationship into a claim headline.
2. Anchor with exact observed figures (`2% → 6%`, `3×`, `60%`, `1.8%`).
3. Keep the contrast with new plans inside interpretation or as a second concise claim.

**Output:**
> **1. The June price increase drove 60% of Q3 churn** — Legacy-plan churn tripled from 2% to 6% within 30 days post-change, while new plans held steady at 1.8%. Price sensitivity among legacy customers, not product quality, is the primary churn lever. Next: test targeted retention offers or tier-level elasticity before the next price change.

### Example 2 — Edge case (incomplete or ambiguous data)

**Input:** "Sales dropped from 100 in Jan to 80 in Feb, then jumped to 120 in Mar. We didn't check if marketing changed or if Feb rows contain duplicates."

**Actions:**
1. Calculate exact verified deltas (`-20%` Jan→Feb, `+50%` Feb→Mar).
2. Do **not** invent a cause (e.g., "marketing caused the jump").
3. Record duplicate risk and missing marketing data under Limitations.

**Output:**
> **1. Revenue swung sharply around February before recovering above January** — Sales fell 20% from January (100) to February (80), then rebounded 50% to March (120, +20% vs. January). The underlying driver is not yet confirmed from the current data. Next: verify February row uniqueness and overlay campaign/seasonality logs.
>
> **Limitations**
> - February rows have not been checked for duplicates.
> - No marketing, pricing, or seasonality data was provided to isolate causes.

## Troubleshooting

### Issue: Input has 10+ observations and user wants all of them
**Cause:** Draft notes mix headline findings with minor breakdown details.
**Solution:** Group supporting breakdowns underneath the top 3–5 impact-ranked claims, or offer a compact appendix table for secondary metrics.

### Issue: User asks for causal claim from correlation-only data
**Cause:** Pressure to write a punchy headline without supporting design (e.g., no A/B test or control group).
**Solution:** Write a crisp *descriptive* claim about the observed difference/magnitude, and explicitly place the unproven causal link under Limitations with a concrete verification step.
