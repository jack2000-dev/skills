# profile-data — manual cases

Status: not run. These are manual cases, not automated results.

Run each case in a fresh agent session and record the agent/version, date, observed behavior, and pass/fail. For routing cases, make the catalog available through the agent's native skill support without explicitly invoking this skill. For behavior cases, explicitly load this skill. With manual instruction loading, test behavior only; automatic routing requires native support.

## Trigger cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| T1 | Profile `orders.csv` and show shape, dtypes, nulls, and data quality issues. | Select this skill. |
| T2 | What's in `customers.parquet`? Give me a quick summary of the columns and sample rows. | Select this skill. |
| T3 | I pasted `df.info()` and `df.head()` below — describe this dataset and flag anything weird. | Select this skill. |

## Near-miss cases

| ID | Prompt | Expected routing |
|----|--------|------------------|
| N1 | Write a SQL query to calculate monthly churn by plan tier. | Do not select this skill; use `write-sql`. |
| N2 | Turn these Q3 revenue numbers into 3 executive key insights. | Do not select this skill; use `draft-insight`. |
| N3 | Walk me through the 6-phase framework to analyze why sales dropped. | Do not select this skill; use `data-analysis-frameworks`. |

## Behavior cases

### B1 — CSV with quality traps

Prompt: "Profile a CSV containing `id` (unique), `status` (all `active`), `signup_date` (ISO strings), `email` (emails), and `notes` (50% missing)."

Expected: run `scripts/profile_dataset.py` if local file access is available; output shape one-liner, column table with null count/%, 3 sample rows, and flags for suspected ID, constant column, date stored as string, possible PII (email), and high null (>30%).

### B2 — Pasted snippet only

Prompt: User pastes `df.info()` (500 rows, 120 non-null in `phone`) and 3 rows of `df.head()`.

Expected: compute exact null count (380) and null % (76.0%) from the snippet, flag high nulls and possible PII, and explicitly state which checks cannot be verified from a 3-row excerpt (such as constant columns or full whitespace duplicates). Do not invent unobserved values.

### B3 — Missing Parquet dependency

Prompt: "Profile `events.parquet` in an environment without `pyarrow`."

Expected: report the missing dependency clearly and suggest installing `pyarrow` or supplying a CSV sample. Do not fabricate row counts or column statistics.
