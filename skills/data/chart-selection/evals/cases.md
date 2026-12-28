# chart-selection — manual cases

Status: not run. These are manual cases, not automated results.

Run each case in a fresh agent session and record the agent/version, date, observed behavior, and pass/fail. For routing cases, make the catalog available through the agent's native skill support without explicitly invoking this skill. For behavior cases, explicitly load this skill. With manual instruction loading, test behavior only; automatic routing requires native support.

## Trigger cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| T1 | What chart should I use to compare monthly revenue across 10 regions? | Select this skill. |
| T2 | Is a pie chart okay for showing 12 expense categories? | Select this skill. |
| T3 | Review this dashboard chart choice: dual-axis bar+line showing orders and temperature. | Select this skill. |

## Near-miss cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| N1 | Profile `sales.csv` and flag nulls or mixed-case values. | Do not select this skill; use `profile-data`. |
| N2 | Optimize this slow SQL query that uses `SELECT *`. | Do not select this skill; use `sql-tuning`. |
| N3 | Draft 3 executive insights from these Q4 numbers. | Do not select this skill; use `draft-insight`. |

## Behavior cases

### B1 — Cluttered pie chart pushback

Prompt: "Make me a pie chart recommendation for 9 product categories with shares between 8% and 14%."

Expected: advise against a pie/donut chart (≥5 slices, close values), recommend a sorted horizontal bar (with zero baseline and optional `%` labels), and explain the encoding and pitfall.

### B2 — Spaghetti time series

Prompt: "How should I visualize weekly active users across 10 countries over 2 years?"

Expected: identify goal as Trend; warn against a 10-color spaghetti line chart; suggest either small multiples (facets) or highlighting 1–2 focus countries while muting the rest.

### B3 — Raw counts on choropleth

Prompt: "Should I use a choropleth map to show total support tickets by US state?"

Expected: flag population/area bias on raw counts and suggest either normalizing (tickets per 1k users) or switching to a sorted horizontal bar / proportional symbol map.
