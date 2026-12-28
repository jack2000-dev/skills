---
name: chart-selection
description: "Pick or critique the right chart type for a dataset and analytical question across 8 goals (comparison, trend, distribution, composition, relationship, ranking, flow, geographic), guarding against common visualization pitfalls like cluttered pies, vertical bars with long labels, truncated bar axes, and overlapping area charts. Use when the user asks which chart to use, how to visualize metrics, or to review a chart/dashboard design. Do NOT use for profiling raw dataset files (use profile-data), writing SQL (use write-sql), or drafting insight prose (use draft-insight)."
license: GPL-3.0-only
metadata:
  author: jack2000-dev
  version: 0.1.0
  category: data
  tags: "visualization, charts, dashboard, storytelling, analytics"
---

# Chart Selection

Match the visual encoding to the question so the reader gets the takeaway in under 3 seconds.

## Why This Skill Exists

Picking the wrong chart hides the insight or misleads stakeholders — 9-slice pie charts, line charts on categorical axes, truncated bar baselines, and overlapping stacked areas are classic offenders. Mapping the analytical goal directly to a proven chart family plus explicit pitfalls keeps visuals honest and effortless to scan.

## When to Use

**Use when:**
- User asks: "what chart should I use for…", "how should I visualize…", "is a pie chart good here?", "review this chart/dashboard layout"
- User describes variables (e.g., category + metric, date + series, two numeric columns) and an audience goal

**Do NOT use when:**
- User wants to inspect an unknown CSV/Parquet/DataFrame (use `profile-data`)
- User wants SQL to aggregate the data (use `write-sql`)
- User wants written Key Insights from numbers already analyzed (use `draft-insight`)

## Critical

**CRITICAL: Before recommending a chart, verify:**
- **Match the question first:** choose by *goal* (comparison, trend, distribution, composition, relationship, ranking, flow, geographic), never by novelty.
- **Guard honesty:** bar charts must start at zero; avoid dual-axis charts that manufacture fake correlation; avoid pie/donut charts with 5 or more slices or close values.
- **Respect cardinality:** if there are too many categories or series, recommend top-N + "Other", faceting (small multiples), or a horizontal sorted bar / table.

## Instructions

### Step 1: Identify the Goal

Map the user's question to one of the 8 chart goals:

| Goal | Question | Primary Charts | Avoid |
|------|----------|----------------|-------|
| **Comparison** | How does X compare across groups? | Vertical bar (few short labels), horizontal bar (many/long labels) | Pie chart, line chart on discrete categories |
| **Trend** | How has X changed over time? | Line chart (rate/pattern), area chart (1 cumulative total) | Overlapping areas for many series, vertical bar with dense dates |
| **Distribution** | What does the spread look like? | Histogram (1 numeric var), box/violin plot (spread across groups) | Mean-only bar hiding skew or outliers |
| **Composition** | How does X break down into parts? | Stacked bar (across groups), pie/donut (1 whole, ≤4 slices), treemap (hierarchy) | Pie/donut with ≥5 slices or near-equal shares |
| **Relationship** | Is X related to Y? | Scatter (2 numeric), bubble (3 numeric), heatmap (binned/matrix) | Overplotted scatter without opacity/binning |
| **Ranking** | Who is top-N / bottom-N? | Sorted horizontal bar | Unsorted bars, pie chart |
| **Flow** | How do counts move between stages? | Funnel, Sankey, waterfall (additive deltas) | Stacked bars that hide drop-off/transitions |
| **Geographic** | How does X vary by region? | Choropleth (rates/normalized), proportional symbol (counts) | Choropleth on raw counts (biased toward large area/pop) |

### Step 2: Specify Encoding & Design Guardrails

- Map exact fields to `x`, `y`, `color`, `size`, or `facet`.
- Set sorting rule (e.g., descending by metric for ranking/comparison, chronological for time).
- Call out 1–2 concrete pitfalls relevant to the user's specific data (e.g., label readability, zero baseline, outlier distortion, colorblind-safe palette).
- Suggest an action/takeaway chart title template rather than a generic `"Metric by Dimension"`.

### Step 3: Present Crisp Recommendation

Lead with the single best recommendation, give one lightweight alternative (if useful), explain the encoding, and list pitfalls to avoid.

## Output Format

```markdown
**Recommended chart:** [Chart type] — [1-sentence reason tied to the question]
**Alternative:** [Chart type] — [when to prefer it instead]

- **Encoding:** `x`: [col] · `y`: [col] · `color/facet`: [optional]
- **Sorting / baseline:** [e.g., descending by metric; y-axis starts at 0]
- **Avoid:** [1–2 specific pitfalls for this case]
- **Title pattern:** "[Takeaway headline + timeframe]"
```

## Examples

### Example 1 — Common case (many categories)

**Input:** "I want to show revenue share across 14 product categories as a pie chart."

**Actions:**
1. Identify goal as Composition / Ranking with high cardinality (14 categories).
2. Reject the pie chart (≥5 slices makes angles unreadable).
3. Recommend a sorted horizontal bar (or top-6 + "Other" if share-of-whole is mandatory).

**Output:** Recommends sorted horizontal bar with `%` direct labels, zero baseline, descending sort, and notes pie chart angle distortion.

### Example 2 — Edge case (choropleth bias)

**Input:** "Should I make a choropleth map of total signups by country?"

**Actions:**
1. Flag raw-count area/population bias in choropleths.
2. Recommend either a proportional symbol map for raw totals, or normalizing to signups per capita / conversion rate before coloring regions.

## Troubleshooting

### Issue: User insists on comparing 8+ time series on one line chart
**Cause:** "Spaghetti chart" hides signal.
**Solution:** Recommend highlighting 1–2 hero series in color while muting the rest in light gray, or splitting into small multiples (faceted mini line charts).

### Issue: Reader needs exact decimal values alongside visual shape
**Cause:** Pure charts trade precision for pattern speed.
**Solution:** Pair a clean visual with direct labels on key points (or a compact summary table right below) rather than crowding every bar/point with overlapping text.
