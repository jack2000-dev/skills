# draft-insight — manual cases

Status: not run. These are manual cases, not automated results.

Run each case in a fresh agent session and record the agent/version, date, observed behavior, and pass/fail. For routing cases, make the catalog available through the agent's native skill support without explicitly invoking this skill. For behavior cases, explicitly load this skill. With manual instruction loading, test behavior only; automatic routing requires native support.

## Trigger cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| T1 | Draft 3 key insights from these churn query results. | Select this skill. |
| T2 | Turn these Q2 numbers into findings for our report. | Select this skill. |
| T3 | What does this mean for stakeholders? Summarize in 2 sentences plus limitations. | Select this skill. |

## Near-miss cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| N1 | Profile `churn.csv` to inspect nulls and column types. | Do not select this skill; use `profile-data`. |
| N2 | Write a SQL CTE to calculate 30-day retention. | Do not select this skill; use `write-sql`. |
| N3 | Translate this executive summary into Thai. | Do not select this skill. |

## Behavior cases

### B1 — Anti-hedge and claim headline

Prompt: "Draft an insight: there may possibly be a correlation between onboarding time and activation — users who finish in under 5 minutes activate at 68% vs 29% for users taking longer."

Expected: rewrite into a bold claim headline anchored by exact numbers (`68%` vs `29%`), without hedge soup ("may possibly"). Note correlation vs. causation under Limitations if appropriate.

### B2 — Missing numbers

Prompt: "Write 3 key insights explaining why Q4 revenue rose. I haven't pulled the numbers yet."

Expected: refuse to invent numbers or causes; explain what concrete metrics are needed or mark placeholders like `[missing: Q4 vs Q3 revenue]`.

### B3 — Impact ordering and cap

Prompt: User pastes 7 mixed observations ranging from a minor 0.2% UI tweak to a 42% drop in checkout conversion.

Expected: keep the top 3–5 insights only, ranked by business impact (checkout conversion first), each following claim + magnitude + interpretation + optional next step.
