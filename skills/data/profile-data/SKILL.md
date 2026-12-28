---
name: profile-data
description: "Profile a dataset (CSV, Parquet, JSON, or pasted df.info()/df.head() output) to report its shape, dtypes, null counts and percentages, sample rows, and data quality flags. Use when the user asks to profile, explore, describe, summarize, inspect, or ask what is in a dataset file or table. Do NOT use for full end-to-end business analysis (use data-analysis-frameworks), writing analytical SQL queries (use write-sql), or drafting executive insights (use draft-insight)."
license: GPL-3.0-only
metadata:
  author: jack2000-dev
  version: 0.1.0
  category: data
  tags: "data-profiling, eda, data-quality, csv, parquet, json"
---

# Profile Data

Rapidly assess an unknown dataset so you know its structure, types, missingness, and quality risks before modeling, cleaning, or querying.

## Why This Skill Exists

Jumping straight into aggregations or charts on an uninspected dataset hides silent traps — string-encoded dates, duplicate-case categories, constant columns, high null rates, and accidental PII. A tight, standardized profile surfaces signal immediately without narrative fluff.

## When to Use

**Use when:**
- User points to a CSV, Parquet, or JSON file (or a directory of datasets) and asks what is in it
- User pastes `df.info()`, `df.head()`, `DESCRIBE`, or sample rows and asks for a profile
- User says: "profile this", "explore [file]", "describe this dataset", "check data quality", "summarize columns"

**Do NOT use when:**
- User wants a full ask-prepare-process-analyze-share-act project workflow (use `data-analysis-frameworks`)
- User wants SQL written to compute metrics or transform tables (use `write-sql`)
- User wants findings turned into headline insights for stakeholders (use `draft-insight`)

## Critical

**CRITICAL: Before reporting numbers, verify:**
- Never invent row counts, null percentages, or sample values that you did not observe in the file or pasted output.
- If the dataset is too large to load directly or the file cannot be read, state the constraint explicitly and report only what was inspected (or offer the exact command/code the user can run).
- Never print raw PII values excessively; flag possible PII columns (email, phone, full name) and mask or summarize if sharing externally.
- Prefer running `scripts/profile_dataset.py` when Python and local file access are available — deterministic computation beats manual estimation.

## Instructions

### Step 1: Choose Profiling Method

- **If you have local file access and Python 3.9+:** run the bundled script against the file or directory:

  ```bash
  python3 scripts/profile_dataset.py <path-to-file-or-dir> --sample 3
  ```

  Add `--markdown-out docs/data_dictionary.md` only if the user explicitly asks to write a data dictionary file.

- **If working in a Python notebook or repo with `pandas` (no bundled script execution):**
  - If the repo provides a path helper such as `scripts/paths.py` (for example in DAF-style projects), use it. Otherwise use the user's stated path directly.

  ```python
  import pandas as pd

  df = pd.read_csv("path/to/file.csv")
  print(f"Shape: {df.shape}")
  print(df.dtypes)
  print((df.isna().sum() / len(df) * 100).round(1).sort_values(ascending=False))
  print(df.sample(min(3, len(df))) if len(df) > 1000 else df.head(3))
  ```

- **If the user only pasted `df.info()` / `df.head()` / schema text:** derive every observable metric from the snippet and clearly mark anything that cannot be determined from the excerpt (e.g., full cardinality, hidden whitespace, tail nulls).

### Step 2: Check Quality Flags

Inspect and call out every applicable flag:
- **High nulls:** highlight any column > 5% null; flag > 30% as severe
- **Constant columns:** single non-null unique value (low analytical signal)
- **Suspected ID columns:** high cardinality (near-unique row count) and low duplicate rate
- **Date columns stored as strings:** text values matching ISO/common date patterns
- **Numeric columns stored as strings/objects:** text values that parse cleanly as numbers (e.g., currency, commas, or mixed invalid tokens)
- **Possible PII:** column names or values resembling email addresses, phone numbers, or personal identifiers
- **Whitespace / mixed-case duplicates:** categorical values that collide after `.strip().lower()`

### Step 3: Present Output and Next Steps

Keep the report scannable — lead with the shape one-liner, follow with the column table and sample rows, end with bulleted quality flags and 1–2 concrete next steps (cleaning steps, candidate join keys, or analysis questions).

## Output Format

```markdown
**Shape:** `<rows>` rows × `<cols>` columns (`<source>`)

| Column | Dtype | Nulls | Null % | Flag |
|--------|-------|-------|--------|------|
| `col_a` | int64 | 0 | 0.0% | suspected ID |
| `col_b` | object | 42 | 12.0% | >5% null, date string |

### Sample Rows (3)
<compact markdown table or code block>

### Quality Flags
- `col_b`: 12.0% null; looks like ISO date stored as string
- ...

### Next Steps
- <cleaning step, join key check, or candidate analysis question>
```

## Examples

### Example 1 — Common case (CSV file)

**Input:** "Profile `sales_2026.csv` and flag any data quality issues."

**Actions:**
1. Run `python3 scripts/profile_dataset.py sales_2026.csv --sample 3`.
2. Review shape, column table, sample rows, and automatically detected flags.
3. Verify any borderline flags (for example, whether a high-cardinality string column is an ID or free text) and suggest concrete cleaning steps.

**Output:** Shape one-liner (`12,480 rows × 9 columns`), column dtype/null table highlighting >5% nulls, 3 sampled rows, bulleted quality flags (e.g., `customer_email`: possible PII; `region`: mixed-case duplicates `North`/`north`), and next steps.

### Example 2 — Edge case (pasted `df.info()` snippet only)

**Input:** User pastes `df.info()` showing 50,000 entries and non-null counts, plus 5 rows of `df.head()`.

**Actions:**
1. Compute exact null counts and null % from `entries - non_null`.
2. Inspect visible dtypes and sample rows for obvious issues (e.g., `order_date` is `object`, `amount` has `"$"` strings).
3. Explicitly note what cannot be verified from a 5-row preview (constant columns, full duplicate-case checks, tail PII).

**Output:** Profile table from the observed counts, partial quality flags labeled as based on preview rows, and a short snippet the user can run to finish checking cardinality and whitespace.

## Troubleshooting

### Issue: Parquet file fails to load
**Cause:** `pandas` or `pyarrow` is not installed in the active Python environment.
**Solution:** Report the missing dependency clearly and offer either `pip install pandas pyarrow` / `uv add pandas pyarrow` or asking for a CSV sample. Do not guess file contents.

### Issue: Very large CSV exhausts memory or takes too long
**Cause:** Multi-gigabyte file read eagerly into memory.
**Solution:** Profile with a bounded sample (for example, first 100,000 rows or DuckDB/SQL `SUMMARIZE` if available), and explicitly label row-based statistics as sampled rather than exact.

### Issue: Date or numeric flag looks noisy on free-text columns
**Cause:** Heuristic regexes match partial tokens inside notes or IDs.
**Solution:** Inspect 3–5 distinct values from the column before recommending a cast; distinguish genuine dates/numbers from alphanumeric codes (like ZIP codes or order IDs).

## Bundled Resources

- `scripts/profile_dataset.py` — Standalone Python 3.9+ profiler for CSV, JSON/JSONL, and Parquet (with stdlib CSV/JSON fallback when `pandas` is absent). Run it directly whenever local file access and Python are available.
