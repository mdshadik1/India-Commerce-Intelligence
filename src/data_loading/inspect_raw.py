"""Inspect raw dataset files in data/raw/ and generate an inspection summary."""

import json
from pathlib import Path
import pandas as pd

from src.config import RAW_DATA_DIR, REPORTS_DIR
from src.logger import get_logger

logger = get_logger(__name__)


def inspect_dataframe(df: pd.DataFrame, file_name: str) -> dict:
    """Collect structural, missing-value, duplicate, date, and key-column metrics."""
    info = {
        "file_name": file_name,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_values": {col: int(cnt) for col, cnt in df.isna().sum().items()},
        "missing_pct": {
            col: round(float(cnt / len(df) * 100), 4) if len(df) > 0 else 0.0
            for col, cnt in df.isna().sum().items()
        },
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "memory_mb": round(float(df.memory_usage(deep=True).sum() / (1024 * 1024)), 2),
    }

    # Detect potential ID columns
    id_cols = [c for c in df.columns if "id" in c.lower()]
    info["id_column_cardinality"] = {
        col: int(df[col].nunique(dropna=True)) for col in id_cols
    }

    # Detect potential date columns
    date_cols = [c for c in df.columns if "date" in c.lower() or "time" in c.lower()]
    date_coverage = {}
    for col in date_cols:
        parsed = pd.to_datetime(df[col], errors="coerce")
        valid_count = int(parsed.notna().sum())
        date_coverage[col] = {
            "valid_parsed": valid_count,
            "invalid_or_null": int(len(df) - valid_count),
            "min_date": str(parsed.min()) if valid_count > 0 else None,
            "max_date": str(parsed.max()) if valid_count > 0 else None,
        }
    info["date_coverage"] = date_coverage

    # Sample values (first 3 unique non-null values for quick inspection)
    info["sample_values"] = {
        col: [str(v) for v in df[col].dropna().unique()[:5]] for col in df.columns
    }

    return info


def inspect_all_raw_files(raw_dir: Path = RAW_DATA_DIR) -> dict:
    """Inspect all CSV and Excel files in data/raw/."""
    files = sorted(
        [
            p
            for p in raw_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in {".csv", ".xlsx", ".xls"}
        ]
    )
    if not files:
        raise FileNotFoundError(f"No CSV or Excel files found in {raw_dir}")

    report = {"files": []}
    for file_path in files:
        logger.info("Inspecting raw file: %s", file_path)
        if file_path.suffix.lower() == ".csv":
            df = pd.read_csv(file_path, low_memory=False)
            report["files"].append(inspect_dataframe(df, file_path.name))
        else:
            excel_file = pd.ExcelFile(file_path)
            for sheet in excel_file.sheet_names:
                df = excel_file.parse(sheet)
                report["files"].append(
                    inspect_dataframe(df, f"{file_path.name}::{sheet}")
                )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_json = REPORTS_DIR / "raw_inspection_summary.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("Saved raw inspection summary to %s", out_json)
    return report


if __name__ == "__main__":
    summary = inspect_all_raw_files()
    print(json.dumps(summary, indent=2))
