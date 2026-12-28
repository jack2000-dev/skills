---
name: write-sql
description: "Write clean, readable analytical SQL (aggregations, joins, window functions, CTEs, cohort retention, period-over-period comparisons, and pandas-to-SQL conversions) with explicit grain, dialect, and timezone assumptions. Use when the user asks to write SQL, query a table, convert pandas logic to SQL, or build a CTE/window function. Do NOT use for profiling raw dataset files (use profile-data), turning numbers into executive insights (use draft-insight), or full end-to-end analysis planning (use data-analysis-frameworks)."
license: GPL-3.0-only
metadata:
  author: jack2000-dev
  version: 0.1.0
  category: data
  tags: "sql, cte, window-functions, analytics, cohort-retention"
---

# Write SQL

Produce clean, maintainable analytical SQL that is easy to review, debug, and run on the target warehouse or database.

## Why This Skill Exists

Ad-hoc analytical queries rot fast when they rely on deeply nested subqueries, unclear table grain, or implicit dialect assumptions. Structuring queries with named CTEs, consistent formatting, and stated assumptions keeps metrics auditable by both humans and agents.

## When to Use

**Use when:**
- User asks: "write SQL for…", "query this table", "convert this pandas code to SQL", "write a CTE", "write a window function"
- User describes an analytical metric, cohort retention, funnel, deduplication, or period-over-period goal needing SQL

**Do NOT use when:**
- User wants to inspect or profile a CSV/Parquet/DataFrame (use `profile-data`)
- User already has query output and wants Key Insights written (use `draft-insight`)
- User asks for a general conceptual explanation of how SQL engines work (answer directly or use `super-explainer`)

## Critical

**CRITICAL: Before presenting a query, check:**
- **Dialect clarity:** identify the SQL dialect (PostgreSQL, DuckDB, Snowflake, BigQuery, SQL Server, etc.). If unspecified, default to standard ANSI/PostgreSQL syntax and state the assumption explicitly.
- **Grain & duplicates:** state the assumed output grain (e.g., one row per `user_id` per `month`) and watch for fan-out joins.
- **No invented schema:** if table or column names are unknown, use clearly marked placeholders (e.g., `schema.orders`) and list them under Assumptions.
- **CTEs over nested subqueries:** break multi-step logic into meaningfully named CTEs.

## Instructions

### Step 1: Clarify Intent, Stage, and Layout

- Determine the query stage:
  - **Exploratory** — ad-hoc inspection or row checks
  - **Transformation** — cleaning, deduplicating, casting, reshaping
  - **Final** — metric, dashboard source, or report-feeding query
- **Optional repository layout:** If the current workspace already uses `queries/{exploratory,transformations,final}/` (such as DAF-style projects), recommend placing the file in the matching subfolder named `NNN_action_object.sql` (e.g., `001_explore_users.sql`, `010_transform_events_clean.sql`, `100_final_churn_by_segment.sql`). Otherwise return the SQL inline or match the project's existing layout.

### Step 2: Apply SQL Style Conventions

- One CTE per logical step, named by what it produces (e.g., `active_orders`, not `step1`).
- Consistent keyword casing (default: `UPPERCASE`).
- One column per line in `SELECT` lists with 3 or more columns.
- One short comment line above each CTE describing what it produces; avoid noisy inline comments.
- Short, meaningful table aliases (`u` for `users`, `o` for `orders`).
- Include a two-line header comment stating purpose and output grain.

### Step 3: Select Common Patterns When Appropriate

- **Cohort retention:** compute `cohort_month` per user via `DATE_TRUNC('month', MIN(event_date))`, join back to events, and aggregate `COUNT(DISTINCT user_id)` by `(cohort_month, active_month)`.
- **Deduplication / ranking:** use `ROW_NUMBER() OVER (PARTITION BY entity_id ORDER BY updated_at DESC)`.
- **Period-over-period delta:** use `LAG(metric_value) OVER (ORDER BY metric_date)` and guard divisions with `NULLIF(prev_value, 0)`.

### Step 4: Present Output and Assumptions

Lead with the one-sentence goal, optional file path (only when saving or using a staged `queries/` layout), the SQL block, and explicit assumptions (dialect, table grain, date/timezone handling, NULL behavior).

## Output Format

```markdown
**Goal:** [One-sentence description of what the query returns]
**File (optional):** `queries/<stage>/<NNN_action_object.sql>`

```sql
-- Purpose: [one line]
-- Output grain: [e.g., one row per cohort_month, active_month]

WITH base AS (
    -- [what this CTE produces]
    SELECT
        col_a,
        col_b,
        col_c
    FROM schema.table
    WHERE ...
)

SELECT *
FROM base;
```

**Assumptions:**
- Dialect: [e.g., PostgreSQL / DuckDB]
- Grain: [assumed PK / join cardinality]
- Timezone / NULLs: [how timestamps and missing values are treated]
```

## Examples

### Example 1 — Common case (period-over-period revenue)

**Input:** "Write SQL for monthly revenue and month-over-month % change from `orders`."

**Actions:**
1. Filter valid/completed orders in a `monthly_revenue` CTE.
2. Add `LAG()` in a second CTE (`with_prior`) to compute MoM delta and safe division with `NULLIF`.
3. State PostgreSQL/DuckDB assumption for `DATE_TRUNC` and note status/refund exclusion.

**Output:**
```sql
-- Purpose: Monthly revenue and month-over-month % change
-- Output grain: one row per order_month

WITH monthly_revenue AS (
    -- Aggregate completed order revenue by month
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS order_month,
        SUM(order_total) AS revenue
    FROM orders
    WHERE status = 'completed'
    GROUP BY 1
),

with_prior AS (
    -- Attach previous month's revenue
    SELECT
        order_month,
        revenue,
        LAG(revenue) OVER (ORDER BY order_month) AS prev_revenue
    FROM monthly_revenue
)

SELECT
    order_month,
    revenue,
    prev_revenue,
    revenue - prev_revenue AS mom_delta,
    ROUND((revenue - prev_revenue) / NULLIF(prev_revenue, 0) * 100, 2) AS mom_pct
FROM with_prior
ORDER BY order_month;
```

### Example 2 — Edge case (pandas → SQL translation)

**Input:** "Convert `df.sort_values('updated_at').drop_duplicates('user_id', keep='last')` to BigQuery SQL."

**Actions:**
1. Match requested dialect (BigQuery supports `QUALIFY`, or standard `ROW_NUMBER()` CTE).
2. Add explicit tie-breaker note if `updated_at` can collide.

**Output:** CTE with `ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY updated_at DESC)` filtered to `rn = 1`, noting dialect and potential timestamp ties.

## Troubleshooting

### Issue: Divide-by-zero error in ratio/percentage columns
**Cause:** Denominator (`prev_value`, `cohort_size`, etc.) can be `0`.
**Solution:** Wrap denominators in `NULLIF(denominator, 0)` (and consider `CAST(... AS DOUBLE)` / `100.0` to avoid integer division in PostgreSQL/SQL Server).

### Issue: Totals inflate unexpectedly after a JOIN
**Cause:** One-to-many join creates duplicate rows before `SUM()` or `COUNT(*)`.
**Solution:** Pre-aggregate the "many" side in its own CTE to match the join key grain before joining, and check row counts before vs. after the join.

### Issue: Dialect mismatch for date truncation
**Cause:** `DATE_TRUNC` syntax differs across BigQuery (`DATE_TRUNC(date, MONTH)`), SQL Server (`DATETRUNC(month, date)`), and SQLite (`strftime('%Y-%m-01', date)`).
**Solution:** Adapt date functions explicitly when a dialect is named, and state the exact function assumption when omitted.
