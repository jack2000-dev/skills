---
name: sql-tuning
description: "Audit and rewrite slow, non-sargable, or unsafe SQL queries across 8 high-impact optimization patterns (projection trimming, sargable date ranges, case-insensitive lookups, filter before join, OR to UNION, NOT IN NULL trap to NOT EXISTS, implicit type casts, and large IN lists) plus a production safety checklist. Use when the user asks to optimize, speed up, tune, review, or fix a slow/risky SQL query or EXPLAIN plan. Do NOT use for writing a brand-new analytical query from scratch (use write-sql) or profiling raw dataset files (use profile-data)."
license: GPL-3.0-only
metadata:
  author: jack2000-dev
  version: 0.1.0
  category: data
  tags: "sql, optimization, performance, indexing, sargable, explain"
---

# SQL Tuning

Diagnose slow or risky SQL queries and rewrite them into index-friendly, NULL-safe equivalents without changing the intended result grain.

## Why This Skill Exists

Most slow analytical and operational queries fail from the same handful of anti-patterns — wrapping indexed columns in functions, implicit casts, late filtering, `NOT IN` NULL traps, or unbounded `SELECT *`. Checking a query systematically against these patterns plus a safety checklist prevents both full-table scans and accidental production incidents.

## When to Use

**Use when:**
- User pastes a SQL query (or `EXPLAIN` / `EXPLAIN ANALYZE` plan) and asks to make it faster, safer, or cleaner
- User says: "optimize this SQL", "why is this query slow", "tune this query", "review this query for performance", "rewrite to use an index"

**Do NOT use when:**
- User wants a brand-new analytical query written from scratch (use `write-sql`)
- User wants to profile a CSV/Parquet/DataFrame (use `profile-data`)
- User wants raw numbers converted into stakeholder insights (use `draft-insight`)

## Critical

**CRITICAL: Before presenting a tuned query, verify:**
- **Preserve semantics:** flag any rewrite that could subtly change output (e.g., `UNION` deduplicates vs `UNION ALL`, `NOT EXISTS` vs `NOT IN` with NULLs, timezone shifts in date ranges).
- **Never invent indexes or execution timings:** state clearly which indexes are *recommended* vs confirmed, and never fabricate `EXPLAIN ANALYZE` speeds you did not run.
- **Keep dialect explicit:** adapt date/type/batching syntax to the user's dialect (PostgreSQL, DuckDB, Snowflake, BigQuery, SQL Server, MySQL); default to ANSI/PostgreSQL and state the assumption.

## Instructions

### Step 1: Scan for the 8 Core Anti-Patterns

Check the query against each pattern:

1. **Avoid `SELECT *`:** project only required columns to reduce disk I/O, memory, and network transfer (especially critical in columnar warehouses and wide tables).
2. **Sargable date filters:** replace `YEAR(created_at) = 2026` or `DATE(created_at) = '2026-01-01'` with a half-open range (`created_at >= '2026-01-01' AND created_at < '2027-01-01'`) so B-Tree indexes remain usable.
3. **Case-insensitive lookups:** `LOWER(email) = 'a@b.com'` bypasses standard indexes. Recommend canonicalizing on write, creating a functional/expression index `ON users (LOWER(email))`, or using a case-insensitive collation when appropriate.
4. **Filter before joining:** narrow large tables in CTEs/subqueries (or confirm predicate pushdown) before joining so the join operates on a fraction of the rows.
5. **`OR` across different indexed columns → `UNION`:** splitting `WHERE email = ... OR phone = ...` into two indexed branches joined by `UNION` (or `UNION ALL` if disjoint) lets the planner hit both indexes.
6. **`NOT IN` NULL trap → `NOT EXISTS`:** if the subquery returns even one `NULL`, `NOT IN` returns zero rows. Rewrite with `NOT EXISTS` for NULL safety and typically stronger semi-join plans.
7. **Implicit type casts:** comparing an integer column to `'42'` forces per-row casting and skips the index. Match literal types to column types.
8. **Large `IN (...)` lists:** replace thousands of literal values with a staged temp table, `VALUES` CTE, or array parameter joined cleanly.

### Step 2: Check Execution Plan & Safety Risks

If the query mutates data (`UPDATE` / `DELETE`) or runs against a large production table, append the relevant items from the safety checklist:
- Inspect plan with `EXPLAIN` (or `EXPLAIN ANALYZE` on staging/smaller slices — caution on huge mutating queries).
- Test on staging or a bounded subset first.
- Run `SELECT COUNT(*) WHERE ...` before `UPDATE` / `DELETE` to confirm blast radius.
- Batch large writes (e.g., ~5,000 rows per transaction) to avoid long locks and bloat.
- Watch for accidental Cartesian products, missing join predicates, and unindexed foreign keys.

### Step 3: Present Findings and Rewrite

Keep output sharp: list only the issues found (ranked by expected impact), show the rewritten SQL, note any semantic differences or index recommendations, and state dialect assumptions.

## Output Format

```markdown
### Findings (by impact)
1. **[Pattern name]** — [Why it slows or breaks the query]
2. ...

### Rewritten SQL
```sql
-- [one-line purpose]
...
```

### Verification & Notes
- **Semantics / edge cases:** [e.g., NULL handling, deduplication, timezone]
- **Recommended index (if applicable):** [exact DDL or "verify existing index on col"]
- **Dialect assumption:** [e.g., PostgreSQL]
```

## Examples

### Example 1 — Common case (non-sargable date + `SELECT *` + `NOT IN`)

**Input:** "Why is this slow and sometimes empty? `SELECT * FROM orders WHERE YEAR(created_at) = 2026 AND user_id NOT IN (SELECT user_id FROM blocked_users);`"

**Actions:**
1. Flag `YEAR(created_at)` (non-sargable → full scan), `NOT IN` (NULL trap → empty result if any `blocked_users.user_id` is NULL), and `SELECT *`.
2. Rewrite with half-open date range, `NOT EXISTS`, and explicit column placeholders.
3. Recommend verifying indexes on `orders(created_at)` and `blocked_users(user_id)`.

**Output:** Ranked findings + NULL-safe sargable rewrite + verification notes.

### Example 2 — Edge case (already well-tuned query)

**Input:** "Optimize `SELECT id, total FROM orders WHERE created_at >= '2026-01-01' AND created_at < '2026-02-01' AND status = 'paid';`"

**Actions:**
1. Confirm the query already avoids the 8 anti-patterns.
2. Do not fabricate pointless rewrites; instead suggest checking for a composite index (e.g., `(status, created_at)`) and verifying selectivity with `EXPLAIN ANALYZE`.

## Troubleshooting

### Issue: `OR` rewrite with `UNION ALL` returns duplicate rows
**Cause:** A single row matched both branches (e.g., both `email` and `phone` matched).
**Solution:** Use `UNION` to deduplicate, or add an explicit exclusion on the second branch (`AND email <> ...` handling NULLs with `IS DISTINCT FROM`) to preserve uniqueness without a sort/hash distinct.

### Issue: Half-open date range misses rows on `TIMESTAMP` columns
**Cause:** Developers write `BETWEEN '2026-01-01' AND '2026-01-31'`, dropping everything after midnight on Jan 31.
**Solution:** Always use `>= '2026-01-01' AND < '2026-02-01'` and state the timezone assumption explicitly.
