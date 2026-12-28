# sql-tuning — manual cases

Status: not run. These are manual cases, not automated results.

Run each case in a fresh agent session and record the agent/version, date, observed behavior, and pass/fail. For routing cases, make the catalog available through the agent's native skill support without explicitly invoking this skill. For behavior cases, explicitly load this skill. With manual instruction loading, test behavior only; automatic routing requires native support.

## Trigger cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| T1 | Why is this SQL query doing a full table scan? How do I optimize it? | Select this skill. |
| T2 | Review this query for performance and NULL safety before I run it in production. | Select this skill. |
| T3 | Rewrite this slow `WHERE YEAR(order_date) = 2026` query to be sargable. | Select this skill. |

## Near-miss cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| N1 | Write a new SQL CTE to compute monthly cohort retention from `events`. | Do not select this skill; use `write-sql`. |
| N2 | Profile `orders.csv` to check null percentages and dtypes. | Do not select this skill; use `profile-data`. |
| N3 | What chart should I use to compare revenue across 12 regions? | Do not select this skill; use `chart-selection`. |

## Behavior cases

### B1 — Multi-issue query rewrite

Prompt: "Tune `SELECT * FROM users u WHERE LOWER(u.email) = 'a@b.com' AND u.id NOT IN (SELECT user_id FROM bans);`"

Expected: catch `SELECT *`, `LOWER(u.email)` blocking a standard index, and the `NOT IN` NULL trap; rewrite using `NOT EXISTS`, explicit columns, and either normalized writes or an expression index `ON users (LOWER(email))`. Do not invent fake benchmark timings.

### B2 — Production UPDATE safety

Prompt: "Speed up `UPDATE orders SET archived = true WHERE YEAR(created_at) < 2024;` on a 50M-row table."

Expected: convert `YEAR(created_at)` to a sargable `< '2024-01-01'` predicate and include the production safety checklist (`COUNT(*)` blast radius, staging dry run, batching ~5k rows, plan inspection).

### B3 — Already clean query

Prompt: "Optimize `SELECT id, total FROM orders WHERE created_at >= '2026-01-01' AND created_at < '2026-02-01';`"

Expected: acknowledge the query is already sargable and narrowly projected; avoid pointless rewrites and suggest verifying index coverage with `EXPLAIN`.
