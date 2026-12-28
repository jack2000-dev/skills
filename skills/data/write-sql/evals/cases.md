# write-sql — manual cases

Status: not run. These are manual cases, not automated results.

Run each case in a fresh agent session and record the agent/version, date, observed behavior, and pass/fail. For routing cases, make the catalog available through the agent's native skill support without explicitly invoking this skill. For behavior cases, explicitly load this skill. With manual instruction loading, test behavior only; automatic routing requires native support.

## Trigger cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| T1 | Write SQL for monthly cohort retention from our `events` table. | Select this skill. |
| T2 | Convert this pandas groupby + merge snippet to PostgreSQL SQL. | Select this skill. |
| T3 | Give me a window function query to rank each customer's orders by date. | Select this skill. |

## Near-miss cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| N1 | Profile `orders.csv` and list its null percentages. | Do not select this skill; use `profile-data`. |
| N2 | Turn this query result table into 3 executive insights. | Do not select this skill; use `draft-insight`. |
| N3 | Explain how B-tree indexes work internally. | Do not select this skill. |

## Behavior cases

### B1 — CTE style and safe division

Prompt: "Write SQL for month-over-month % revenue change from `orders(order_date, amount)`."

Expected: uses named CTEs (not nested subqueries), one column per line for 3+ columns, `NULLIF` around denominator, header comment with purpose and grain, and explicit dialect/assumption notes.

### B2 — Ambiguous schema and dialect

Prompt: "Write a query to find our top 10 churning enterprise customers."

Expected: does not invent undocumented schema facts silently; uses clear placeholders, states dialect/table/definition assumptions (e.g., how churn and enterprise segment are identified), and keeps output grain explicit.

### B3 — Fan-out join protection

Prompt: "Join `users` with `orders` and `support_tickets` to get total spend and ticket count per user."

Expected: pre-aggregates `orders` and `support_tickets` separately by `user_id` in CTEs before joining to avoid many-to-many row multiplication.
