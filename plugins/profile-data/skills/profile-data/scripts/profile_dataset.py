#!/usr/bin/env python3
"""Profile CSV, JSON/JSONL, or Parquet datasets and emit a markdown summary."""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

DATE_RE = re.compile(
    r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}([ T]\d{1,2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$"
)
NUM_RE = re.compile(r"^[+-]?\$?\d{1,3}(,\d{3})*(\.\d+)?$|^[+-]?\$?\d+(\.\d+)?$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?\d[\d\s\-()]{6,}\d$")
PII_NAME_RE = re.compile(r"(email|phone|mobile|tel|ssn|passport|first_?name|last_?name|full_?name|address)", re.I)

SUPPORTED_EXTS = {".csv", ".json", ".jsonl", ".parquet"}


def _is_null(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, float) and val != val:
        return True
    if isinstance(val, str) and val.strip() in {"", "NA", "N/A", "null", "NULL", "None", "nan", "NaN"}:
        return True
    return False


def _infer_dtype(values: list[str]) -> str:
    non_null = [v.strip() for v in values if not _is_null(v)]
    if not non_null:
        return "empty"
    if all(v.lower() in {"true", "false"} for v in non_null):
        return "bool"
    try:
        for v in non_null:
            int(v)
        return "int"
    except ValueError:
        pass
    try:
        for v in non_null:
            float(v)
        return "float"
    except ValueError:
        pass
    return "string"


def _detect_flags(col: str, dtype: str, raw_vals: list[Any], n_rows: int) -> list[str]:
    flags: list[str] = []
    non_null = [v for v in raw_vals if not _is_null(v)]
    null_pct = ((n_rows - len(non_null)) / n_rows * 100) if n_rows else 0.0

    if null_pct > 30:
        flags.append("high null (>30%)")
    elif null_pct > 5:
        flags.append("null (>5%)")

    str_vals = [str(v) for v in non_null]
    unique_vals = set(str_vals)

    if n_rows > 1 and len(unique_vals) == 1:
        flags.append("constant column")

    if (
        len(unique_vals) == len(non_null)
        and len(non_null) >= max(5, int(0.95 * n_rows))
        and (n_rows >= 20 or re.search(r"(^id$|_id$|uuid|guid|key$)", col, re.I))
    ):
        flags.append("suspected ID")

    if dtype in {"string", "object", "str"} and non_null:
        sample = str_vals[:200]
        is_date = sum(1 for v in sample if DATE_RE.match(v.strip())) >= max(1, int(0.8 * len(sample)))
        if is_date:
            flags.append("date stored as string")
        elif sum(1 for v in sample if NUM_RE.match(v.strip())) >= max(1, int(0.8 * len(sample))):
            flags.append("numeric stored as string")

        has_whitespace = any(v != v.strip() for v in sample)
        if has_whitespace:
            flags.append("trailing/leading whitespace")

        if 1 < len(unique_vals) <= max(50, int(0.5 * len(non_null))):
            normalized = {v.strip().lower() for v in unique_vals}
            if len(normalized) < len(unique_vals):
                flags.append("mixed-case/whitespace duplicates")

        email_hits = sum(1 for v in sample if EMAIL_RE.match(v.strip()))
        phone_hits = 0 if is_date else sum(1 for v in sample if PHONE_RE.match(v.strip()))
        if email_hits >= max(1, int(0.5 * len(sample))):
            flags.append("possible PII (email)")
        elif phone_hits >= max(1, int(0.5 * len(sample))):
            flags.append("possible PII (phone)")
        elif PII_NAME_RE.search(col):
            flags.append("possible PII (name)")
    elif PII_NAME_RE.search(col):
        flags.append("possible PII (name)")

    return flags


def _md_cell(val: Any, max_len: int = 40) -> str:
    text = "—" if _is_null(val) else str(val).replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def _format_profile(
    label: str,
    columns: list[str],
    dtypes: dict[str, str],
    col_values: dict[str, list[Any]],
    n_rows: int,
    sample_rows: list[dict[str, Any]],
) -> str:
    lines = [
        f"## `{label}`",
        "",
        f"**Shape:** {n_rows:,} rows × {len(columns)} columns",
        "",
        "| Column | Dtype | Nulls | Null % | Flag |",
        "|--------|-------|-------|--------|------|",
    ]
    bullet_flags: list[str] = []
    for col in columns:
        vals = col_values[col]
        nulls = sum(1 for v in vals if _is_null(v))
        null_pct = (nulls / n_rows * 100) if n_rows else 0.0
        flags = _detect_flags(col, dtypes[col], vals, n_rows)
        flag_str = ", ".join(flags) if flags else "—"
        lines.append(f"| `{col}` | {dtypes[col]} | {nulls:,} | {null_pct:.1f}% | {flag_str} |")
        if flags:
            bullet_flags.append(f"- `{col}`: {flag_str}")

    if sample_rows:
        lines.extend(["", f"### Sample Rows ({len(sample_rows)})", ""])
        lines.append("| " + " | ".join(columns) + " |")
        lines.append("| " + " | ".join("---" for _ in columns) + " |")
        for row in sample_rows:
            lines.append("| " + " | ".join(_md_cell(row.get(c)) for c in columns) + " |")

    lines.extend(["", "### Quality Flags", ""])
    lines.extend(bullet_flags if bullet_flags else ["- None detected automatically."])
    return "\n".join(lines)


def _profile_with_pandas(path: Path, sample_n: int) -> str:
    import pandas as pd

    if path.suffix == ".csv":
        df = pd.read_csv(path)
    elif path.suffix == ".parquet":
        df = pd.read_parquet(path)
    elif path.suffix == ".jsonl":
        df = pd.read_json(path, lines=True)
    else:
        df = pd.read_json(path)

    n_rows = len(df)
    columns = [str(c) for c in df.columns]
    dtypes = {str(c): str(df[c].dtype) for c in df.columns}
    col_values = {str(c): df[c].tolist() for c in df.columns}
    if n_rows == 0:
        sample_rows: list[dict[str, Any]] = []
    elif n_rows > 1000:
        sample_df = df.sample(min(sample_n, n_rows), random_state=42)
        sample_rows = sample_df.to_dict(orient="records")
    else:
        sample_rows = df.head(min(sample_n, n_rows)).to_dict(orient="records")
    return _format_profile(path.name, columns, dtypes, col_values, n_rows, sample_rows)


def _profile_csv_stdlib(path: Path, sample_n: int) -> str:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        columns = list(reader.fieldnames or [])
        rows = list(reader)
    n_rows = len(rows)
    col_values = {c: [r.get(c) for r in rows] for c in columns}
    dtypes = {c: _infer_dtype(["" if v is None else str(v) for v in col_values[c]]) for c in columns}
    if n_rows > 1000:
        rng = random.Random(42)
        sample_rows = rng.sample(rows, min(sample_n, n_rows))
    else:
        sample_rows = rows[:sample_n]
    return _format_profile(path.name, columns, dtypes, col_values, n_rows, sample_rows)


def _profile_json_stdlib(path: Path, sample_n: int) -> str:
    if path.suffix == ".jsonl":
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    else:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            records = [data]
        elif isinstance(data, list):
            records = [r if isinstance(r, dict) else {"value": r} for r in data]
        else:
            records = [{"value": data}]
    columns: list[str] = []
    for r in records:
        for k in r.keys():
            if k not in columns:
                columns.append(str(k))
    n_rows = len(records)
    col_values = {c: [r.get(c) for r in records] for c in columns}
    dtypes = {c: _infer_dtype(["" if v is None else str(v) for v in col_values[c]]) for c in columns}
    if n_rows > 1000:
        rng = random.Random(42)
        sample_rows = rng.sample(records, min(sample_n, n_rows))
    else:
        sample_rows = records[:sample_n]
    return _format_profile(path.name, columns, dtypes, col_values, n_rows, sample_rows)


def profile_file(path: Path, sample_n: int) -> str:
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise ValueError(f"Unsupported format: {path.name} (supported: {', '.join(sorted(SUPPORTED_EXTS))})")

    try:
        import pandas  # noqa: F401
        has_pandas = True
    except ImportError:
        has_pandas = False

    if has_pandas:
        try:
            return _profile_with_pandas(path, sample_n)
        except ImportError as exc:
            if ext == ".parquet":
                raise RuntimeError(
                    f"Cannot read Parquet file {path.name}: install pyarrow or fastparquet ({exc})"
                ) from exc

    if ext == ".parquet":
        raise RuntimeError(f"Cannot read Parquet file {path.name}: install pandas and pyarrow.")
    if ext == ".csv":
        return _profile_csv_stdlib(path, sample_n)
    return _profile_json_stdlib(path, sample_n)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Dataset file or directory containing CSV/JSON/JSONL/Parquet files")
    parser.add_argument("--sample", type=int, default=3, help="Number of sample rows to include (default: 3)")
    parser.add_argument("--markdown-out", help="Optional path to save the markdown profile report")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: path not found: {target}", file=sys.stderr)
        return 1

    if target.is_dir():
        files = sorted(p for p in target.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS and not p.name.startswith("."))
        if not files:
            print(f"No supported dataset files found in {target}", file=sys.stderr)
            return 1
    else:
        files = [target]

    sections: list[str] = []
    errors = 0
    for f in files:
        try:
            sections.append(profile_file(f, max(0, args.sample)))
        except Exception as exc:
            print(f"ERROR profiling {f.name}: {exc}", file=sys.stderr)
            errors += 1

    if not sections:
        return 1

    output = "\n\n---\n\n".join(sections) + "\n"
    if args.markdown_out:
        out_path = Path(args.markdown_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        print(f"Wrote profile report to {out_path}")
    else:
        print(output, end="")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
